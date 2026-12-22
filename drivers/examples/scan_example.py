#!/usr/bin/env python3
"""Start the Mac connector, list scanners, print one scanner's capabilities and scan to a PNG file.

Written from ../PROTOCOL.md alone, with Python's standard library only.

    ../connectors/mac/build.sh
    python3 scan_example.py --connector ../connectors/mac/build/ica_bridge --capabilities
    python3 scan_example.py --connector ../connectors/mac/build/ica_bridge --unit flatbed \\
        --region 0,0,1,1 --out print.png

Without --unit it asks for the film unit, as a request without "unit" does. Without --region it
scans the chosen unit's whole area; without --dpi and --bits, at 300 DPI and 8 bits per channel.
Add --strict to refuse a resolution or area the driver would change. --list and --capabilities
stop early.

Run on an Epson Perfection V600 under macOS 27.2.1 (Epson's Image Capture driver 5.8.23) on
2026-12-21: list, capabilities, flatbed scans at 8 and 16 bits and film scans worked. A film scan
with the white document mat still in the scanner's lid ends with the driver error PROTOCOL.md
describes under "Limits".
"""
import argparse
import json
import os
from pathlib import Path
import queue
import struct
import subprocess
import sys
import tempfile
import threading
import time
import zlib


class ConnectorError(RuntimeError):
    def __init__(self, event):
        super().__init__(event.get('message', 'The connector reported an error.'))
        self.code = event.get('code')
        # What the scanner's driver itself said, when the connector saw it (PROTOCOL.md, "error").
        self.driver_error = {key[len('driver_error_'):]: event[key] for key in event if key.startswith('driver_error_')}


def run(connector, request, *, deadline_extra=30, cancel_grace=180, on_event=None):
    """Send one request; return the result's data, or raise ConnectorError (PROTOCOL.md, "One run").

    The connector gets a cancel_file. Past request['timeout'] + deadline_extra seconds the file is
    created (the connector's own stop), and only cancel_grace seconds later is the process ended."""
    cancel_dir = tempfile.mkdtemp(prefix='scan-example-')
    cancel_file = Path(cancel_dir) / 'cancel'
    request = {**request, 'cancel_file': str(cancel_file)}
    proc = subprocess.Popen([str(connector)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, encoding='utf-8', errors='replace')
    lines = queue.Queue()
    stderr = []

    def read_stdout():
        for line in proc.stdout:
            lines.put(line)
        lines.put(None)

    def read_stderr():
        for line in proc.stderr:
            stderr.append(line.rstrip())
            del stderr[:-20]

    threading.Thread(target=read_stdout, daemon=True).start()
    threading.Thread(target=read_stderr, daemon=True).start()
    proc.stdin.write(json.dumps(request) + '\n')
    proc.stdin.close()
    deadline = time.monotonic() + float(request.get('timeout', 600)) + deadline_extra
    cancelled_at = None
    final = None
    try:
        while True:
            if final is None and time.monotonic() > deadline and cancelled_at is None:
                cancel_file.touch()
                cancelled_at = time.monotonic()
            if cancelled_at is not None and time.monotonic() - cancelled_at > cancel_grace:
                proc.terminate()
                raise ConnectorError({'message': 'The connector did not stop after its cancel file appeared.'})
            try:
                line = lines.get(timeout=0.1)
            except queue.Empty:
                continue
            if line is None:
                break
            try:
                event = json.loads(line)
            except ValueError:
                continue                    # not a protocol line
            if on_event:
                on_event(event)
            if event.get('event') in ('result', 'error'):
                final = event
        proc.wait(timeout=30)
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=10)
        cancel_file.unlink(missing_ok=True)
        os.rmdir(cancel_dir)
    if final is None:
        raise ConnectorError({'message': f'The connector ended without an answer (exit {proc.returncode}). '
                                         + ' '.join(stderr[-3:])})
    if final['event'] == 'error':
        raise ConnectorError(final)
    return final.get('data')


def show_progress(event):
    if event.get('event') == 'progress':
        detail = f" ({event['detail']})" if event.get('detail') else ''
        print(f"  {round(100 * float(event.get('fraction', 0))):3d}%  {event.get('message', '')}{detail}", flush=True)


def png_chunk(kind, data):
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)


def raw_to_png(raw_path, png_path, width, height, bits):
    """A raw RGB file (PROTOCOL.md, "Picture data": rgb8, or rgb16le) as a PNG, one row at a time."""
    row_bytes = width * 3 * (bits // 8)
    compressor = zlib.compressobj(6)
    with open(raw_path, 'rb') as raw, open(png_path, 'wb') as out:
        out.write(b'\x89PNG\r\n\x1a\n')
        out.write(png_chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, bits, 2, 0, 0, 0)))
        body = bytearray()
        for _ in range(height):
            row = raw.read(row_bytes)
            if len(row) != row_bytes:
                raise ValueError('The raw file is shorter than width x height says.')
            if bits == 16:                  # little-endian samples; PNG wants big-endian
                swapped = bytearray(row)
                swapped[0::2], swapped[1::2] = row[1::2], row[0::2]
                row = bytes(swapped)
            body += compressor.compress(b'\x00' + row)
            if len(body) > 1 << 20:
                out.write(png_chunk(b'IDAT', bytes(body)))
                body.clear()
        body += compressor.flush()
        out.write(png_chunk(b'IDAT', bytes(body)))
        out.write(png_chunk(b'IEND', b''))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--connector', required=True, help='path to the built ica_bridge')
    parser.add_argument('--device', help='the scanner id from the list (default: the first one)')
    parser.add_argument('--unit', choices=('film', 'flatbed'),
                        help='the unit to describe and scan (default: none sent, which means film)')
    parser.add_argument('--list', action='store_true', help='only list the scanners')
    parser.add_argument('--capabilities', action='store_true', help='stop after printing the capabilities')
    parser.add_argument('--dpi', type=float, default=300)
    parser.add_argument('--bits', type=int, choices=(8, 16), default=8)
    parser.add_argument('--region', help="left,top,right,bottom in inches (default: the unit's whole area)")
    parser.add_argument('--strict', action='store_true', help='refuse rather than let the driver change resolution or area')
    parser.add_argument('--timeout', type=float, default=600, help='seconds (see PROTOCOL.md, "Timeouts")')
    parser.add_argument('--trace', help="also write the connector's trace (JSON lines) to this file")
    parser.add_argument('--out', default='scan.png', help='where the picture goes: a .png, or any other name for the raw file')
    args = parser.parse_args()

    extra = {'trace_path': str(Path(args.trace).resolve())} if args.trace else {}
    unit = {'unit': args.unit} if args.unit else {}

    started = time.monotonic()
    devices = run(args.connector, {'command': 'list', 'timeout': 30, **extra})
    print(f'list: {len(devices)} scanner(s) in {time.monotonic() - started:.1f} s')
    for device in devices:
        print(f"  {device['id']!r}  name={device['name']!r}  driver={device.get('driver_version', '')}")
    if args.list:
        return 0
    if not devices:
        print('No scanner found.')
        return 1
    device_id = args.device or devices[0]['id']

    started = time.monotonic()
    caps = run(args.connector, {'command': 'capabilities', 'device_id': device_id, 'timeout': 90, **unit, **extra})
    print(f'capabilities of {device_id!r} in {time.monotonic() - started:.1f} s:')
    print(json.dumps(caps, indent=1, sort_keys=True))
    if args.capabilities:
        return 0
    if 'unit_type' not in caps:             # film asked for, and the driver offered no film unit
        print('This scanner offers no film unit through this connector.')
        return 1

    if args.region:
        region = [float(v) for v in args.region.split(',')]
    else:
        region = [0, 0, float(caps['width']['current']), float(caps['height']['current'])]
    out = Path(args.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    request = {'command': 'scan', 'device_id': device_id, **unit, 'dpi': args.dpi, 'bit_depth': args.bits,
               'region_inches': region, 'strict_resolution': args.strict, 'timeout': args.timeout,
               'output_path': str(out), **extra}
    print(f"scan: {args.unit or 'film (no unit sent)'}, {args.dpi:g} DPI, {args.bits} bits, region {region}, "
          f"strict {args.strict}")
    started = time.monotonic()
    try:
        result = run(args.connector, request, on_event=show_progress)
    except ConnectorError as exc:
        seconds = time.monotonic() - started
        for leftover in (out.with_suffix('.rgb8'), out.with_suffix('.rgb16')):
            leftover.unlink(missing_ok=True)     # a failed scan can leave an empty or partial raw file
        driver = f", driver error {exc.driver_error}" if exc.driver_error else ''
        print(f'scan failed after {seconds:.1f} s: {exc} (code {exc.code}{driver})')
        print('summary: ' + json.dumps({'ok': False, 'seconds': round(seconds, 1), 'message': str(exc),
                                         'code': exc.code, 'driver_error': exc.driver_error or None}))
        return 2
    seconds = time.monotonic() - started
    fmt = result['transfer_format']         # 'rgb16le' or 'rgb8'
    picture = Path(result['path'])
    delivered_bytes = picture.stat().st_size
    if out.suffix.lower() == '.png':
        raw_to_png(picture, out, result['width'], result['height'], 16 if fmt == 'rgb16le' else 8)
        picture.unlink()
        picture = out
    print(f"scan: {result['width']} x {result['height']} px at {result['dpi']:g} DPI, {result['bit_depth']} bits per "
          f"sample, in {seconds:.1f} s -> {picture}")
    for warning in result.get('warnings', []):
        print(f'  warning: {warning}')
    print('summary: ' + json.dumps({'ok': True, 'seconds': round(seconds, 1), 'width': result['width'],
                                     'height': result['height'], 'bit_depth': result['bit_depth'], 'dpi': result['dpi'],
                                     'region_inches': result['region_inches'], 'transfer_format': fmt,
                                     'delivered_bytes': delivered_bytes, 'file': picture.name,
                                     'file_bytes': picture.stat().st_size,
                                     'warnings': result.get('warnings', []),
                                     'transfer_info': result.get('transfer_info')}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
