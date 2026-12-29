# drivers

Our code that runs scanners.

## What is here

A **connector** for the Mac: a small program that drives the scanner maker's own Image Capture (ICA) driver,
through Apple's ImageCaptureCore, so that any program can scan through it by sending one JSON line and reading
JSON lines back. It runs on macOS 11 or later, Apple silicon or Intel.

| Path | What |
|---|---|
| `connectors/mac/ica_bridge.m` | the connector, one Objective-C file |
| `connectors/mac/build.sh` | builds it into `connectors/mac/build/ica_bridge` |
| `connectors/mac/copies_test.m` | tests which file the connector deletes after a scan and which it must not (run by `tests/test_mac_connector.py`) |
| `PROTOCOL.md` | how to start the connector and talk to it: every request, reply and error, timeouts, cancelling, where the picture goes and in what format, and its limits |
| `protocol/` | a JSON Schema for every request and reply, examples captured from an Epson Perfection V600, and `check_examples.py`, which checks the examples against the schemas (Python's standard library only) |
| `examples/scan_example.py` | a program written from `PROTOCOL.md` alone (Python's standard library only) that starts the connector, lists the scanners, prints one scanner's capabilities and scans to a PNG file |

The connector began as Timeline Negative Scanner's Image Capture bridge, taken from that app's version 0.20.21.
The copy here is now the one that changes first; the app takes new versions from it once it has tested them, so
the two can differ for a while.

## What is not here yet

- **A Windows connector**, for the makers' TWAIN drivers, is coming. Nothing in this repository uses TWAIN yet.
- **Our own drivers.** The connector needs the maker's driver installed: it drives it, it does not replace it.
  Drivers of our own, which run a scanner without the maker's software, come later, one folder per scanner
  family beside a plain description of the family's protocol. They will speak the same JSON lines, so
  `PROTOCOL.md` and the example will cover them too.

A driver of our own is the third kind of shared driver, beside the makers' software and the drivers built into the
system, which have their pages under `software/`. Its folder, `drivers/<family>/`, is its page, and scanner pages
point to it with `our_driver`.

## Build and run

Needs the Xcode command line tools (`xcode-select --install`) to build, and the scanner maker's Image Capture
driver (for an Epson scanner, Epson's, which installs `EPSON Scanner.app` in `/Library/Image Capture/Devices`).

```sh
cd drivers
connectors/mac/build.sh                                   # builds connectors/mac/build/ica_bridge
echo '{"command":"list","timeout":30}' | connectors/mac/build/ica_bridge
python3 examples/scan_example.py --connector connectors/mac/build/ica_bridge --capabilities
python3 examples/scan_example.py --connector connectors/mac/build/ica_bridge --unit flatbed --region 0,0,1,1 --out print.png
python3 protocol/check_examples.py
```

Quit Image Capture, Preview and the maker's scanning program first: a scanner takes one program at a time.

Tested on 2026-12-21 with an Epson Perfection V600 under macOS 27.2.1 (Epson's Image Capture driver 5.8.23):
list, capabilities, flatbed scans and film scans work. While the white document mat is in the scanner's lid, a
film scan stops with driver error -9933 and no picture, so take the mat out first. See `PROTOCOL.md`, "Limits"
and "What has been run".

## Changes

The connector's version is in its trace (`bridge_version` on the `start` line).

- **6** (2026-12-29): finds a scanner its driver renamed on first opening (`GT-X970` to `EPSON GT-X970`), when
  exactly one listed name fits the one asked for. Requests, replies and errors are as in version 5.
- **5** (2026-12-21): deletes that copy also when the program that started it goes away while the scanner sends rows
  or status. Version 4 was ended by its next line to that program (SIGPIPE). Requests, replies and errors are as in
  version 4.
- **4** (2026-12-21): deletes the copy of each scan that Image Capture leaves in the user's temporary folder, and
  says so in a new `scan_copy` field of the `scan` reply and of an `error` after a scan was asked for. Requests and
  all other fields are as in version 3. See "The copy Image Capture leaves" in `PROTOCOL.md`.
- **3** (2026-12-21):
  - A `unit` request field for `capabilities` and `scan`: `"film"`, the default, or `"flatbed"`. A request
    without it is answered exactly as by version 2. Any other value is refused before the scanner is touched.
  - The error event gains `driver_error_code`, `driver_error_domain` and `driver_error_text` when the driver
    raised an error of its own: a scan that ended with "The scanner sent 0 of 0 rows." now says why.
  - Comments rewritten for any caller; the build comment names `build.sh` and its flags.
- **2** (2026-11-26): the trace (`trace_path`). This is the version Timeline Negative Scanner 0.20.21 ships.

## Licence

MIT, like everything in this repository: see `LICENSE` at the repository's root.
