# The connector protocol

How a program starts the Mac connector in `connectors/mac/` and talks to it. The connector began as Timeline
Negative Scanner's Image Capture bridge, taken from that app's version 0.20.21; the copy here is now the one that
changes first, and the app takes new versions from it once it has tested them. This page is written from what the
code does. Where something was confirmed by running it, the last section says so; everything else is read from the
code.

| | |
|---|---|
| Program | `connectors/mac/build/ica_bridge`, built from `ica_bridge.m` by `build.sh` |
| Driver it drives | the scanner's Image Capture (ICA) driver, through Apple's ImageCaptureCore |
| Needs | macOS 11 or later, the maker's Image Capture driver |
| Version | 6 (see "Changes" in `README.md`) |

A Windows connector, which drives the makers' TWAIN drivers, is coming. Nothing in this repository uses TWAIN yet.

JSON Schemas for every request and reply are in `protocol/`, and `protocol/check_examples.py` checks the examples
on this page and in `protocol/examples/` against them.

## One run

Every run of the connector answers exactly one request, then the process ends.

1. Start the program with no arguments, its standard input and output as pipes.
2. Write one request: one JSON object on one line, ending in a newline. Then close standard input.
3. Read standard output line by line. Each line is one JSON object with an `event` field: any number of
   `progress` and `rows` events, then exactly one `result` or `error`, which is always the last line.
4. Wait for the process to end. The connector closes its driver session before it writes the last line.

Standard error is not part of the protocol. It can carry the system's or the driver's own messages. Keep its last
lines for a log. Read it as it comes (or send it to a file), so a full pipe never blocks the connector.

Encoding:

- Requests: UTF-8. Keep the line under 64 KB (the connector reads at most 65,535 bytes).
- Replies: read standard output as UTF-8.
- Numbers can arrive with long binary tails, for example `0.029999999999999999` for 0.03, and `/` can arrive
  escaped as `\/`. Any JSON reader handles both.
- Ignore fields you do not know, and ignore a line that is not JSON.

Exit codes:

| When | Exit code |
|---|---|
| After a `result` or an `error` event | 0 |
| Refused before starting: no request, a request that is not JSON, an unknown command, `ice: true`, an unknown `unit` | 1, after one `error` event |
| Ended by SIGTERM | 143 when `trace_path` was given, otherwise the signal |

Treat a run that ends without a `result` or `error` line as a failure, whatever its exit code.

## Starting the connector

```sh
connectors/mac/build.sh                 # once: builds connectors/mac/build/ica_bridge
connectors/mac/build/ica_bridge         # then one run per request, as above
```

It uses Apple's frameworks only. It needs the scanner's Image Capture driver, which the maker installs (for Epson,
`EPSON Scanner.app` in `/Library/Image Capture/Devices`). Quit Image Capture, Preview and the maker's own scanning
program first: a scanner takes one program at a time.

The connector stops by itself if the program that started it goes away (it checks ten times a second), cancelling
a scan first and deleting its copy (see "The copy Image Capture leaves"). It goes on without a reader for as long as
that takes.

## Requests

Every request is one object with a `command`. Fields the connector does not use are ignored, so one request
object can carry them all.

### Fields every request may carry

| Field | Type | Default | Notes |
|---|---|---|---|
| `command` | `"list"`, `"capabilities"` or `"scan"` | required | |
| `timeout` | number, seconds | 600 | not used: written to the trace only. The caller keeps its own time (see "Timeouts"). |
| `cancel_file` | string, a file path | none | checked ten times a second during the whole run (see "Cancelling") |
| `trace_path` | string, a file path | none | appends the trace (see "The trace") |

The connector also accepts `"trace_test"` and `"name_test"`, which are for its own tests: they touch no scanner.
They are not part of the protocol.

### `unit`

`capabilities` and `scan` take one more field, `unit`, which picks the part of the scanner to use:

| `unit` | What it uses |
|---|---|
| absent, or `"film"` | the film (transparency) unit: the positive unit, or the negative unit when the driver offers no positive one. This is what the connector did before the field existed, and a request without it gets exactly the same answers. |
| `"flatbed"` | the glass |

Any other value, including `null`, is refused before the scanner is touched: the `error` "Unknown unit. Ask for
"film" or "flatbed", or leave unit out for film." and exit code 1. `list` ignores the field. The document feeder,
and the negative unit on a scanner that has a positive one, cannot be chosen.

### `list`

Lists the scanners Image Capture knows. No other field is needed.

<!-- schema: request.list.schema.json -->
```json
{"command": "list", "timeout": 30}
```

### `capabilities`

Opens one scanner and reports what the chosen unit offers.

| Field | Type | Default | Notes |
|---|---|---|---|
| `device_id` | string | required | an `id` from `list`: a scanner's name, or its persistent id or UUID. From version 6 also a name its driver has since changed (see below) |
| `unit` | `"film"` or `"flatbed"` | film | see above |

<!-- schema: request.capabilities.schema.json -->
```json
{"command": "capabilities", "device_id": "EPSON Perfection V600", "unit": "flatbed", "timeout": 90}
```

A maker's driver can rename a scanner when it first opens it: one listed as `GT-X970`, the name its USB gives, is
from then on `EPSON GT-X970`. From version 6 the connector still finds it under the other name. An exact match of
name, persistent id or UUID always wins. Without one, once the list of scanners is complete, it takes the one listed
scanner whose name is `device_id` with or without words in front of it, ignoring case and spaces at the ends (the
shorter name needs at least 3 characters, one of them a digit). When two or more scanners fit, or none, the answer is
`not_answering`. The reply's `source` shows the name the scanner has now.

`capabilities` changes the driver's state: it opens a session and selects the unit.

### `scan`

Scans one area of the chosen unit to a file.

| Field | Type | Allowed | Default | Notes |
|---|---|---|---|---|
| `device_id` | string | an `id` from `list` | required | as for `capabilities` |
| `unit` | string | `"film"`, `"flatbed"` | film | see above |
| `output_path` | string | a file path in a folder that exists | required | the raw picture goes to this path with its extension replaced by `.rgb8` or `.rgb16` |
| `dpi` | number | 50 to 12,800; the driver decides | required | rounded to a whole number |
| `bit_depth` | integer | 8 or 16 | 8 | 16 gives 16 bits per channel, anything else 8 |
| `region_inches` | array of 4 numbers, or absent | `[left, top, right, bottom]`, inches from the unit's top left corner, `right > left`, `bottom > top` | the whole area | absent or not an array: the unit's whole area |
| `strict_resolution` | boolean | | false | see "Resolution and area" |
| `ice` | boolean | | false | `true` is refused: "Digital ICE is not available on a Mac. Scan with ICE off." |

A print on the glass, a 1 inch square at 300 DPI and 16 bits (paths replaced):

<!-- schema: request.scan.schema.json -->
```json
{"command": "scan", "device_id": "EPSON Perfection V600", "unit": "flatbed", "dpi": 300, "bit_depth": 16,
 "region_inches": [0, 0, 1, 1], "strict_resolution": false, "timeout": 600,
 "output_path": "/tmp/scan/print.png", "cancel_file": "/tmp/scan/cancel"}
```

And a film frame as a film program makes one: no `unit`, 16 bits, strict, one area.

<!-- schema: request.scan.schema.json -->
```json
{"command": "scan", "device_id": "EPSON Perfection V600", "dpi": 3200, "bit_depth": 16,
 "region_inches": [0.12, 0.35, 1.62, 1.41], "strict_resolution": true, "timeout": 900,
 "output_path": "/tmp/scan/frame.raw"}
```

## Events

### `progress`

| Field | Type | Notes |
|---|---|---|
| `event` | `"progress"` | |
| `fraction` | number, 0 to 1 | can go back by a step when the driver reports a status |
| `message` | string | what the connector is doing, for a person |
| `detail` | string, optional | the driver's own status text |

<!-- schema: event.progress.schema.json -->
```json
{"event": "progress", "fraction": 0.05, "message": "Warming scanner and scanning film"}
```

The connector sends progress for every command: 0.01 "Looking for scanners", 0.02 "Opening the scanner", 0.03
"Waiting for the scanner's film unit" (or "flatbed") when it has to open the session again, 0.05 "Warming scanner
and scanning film", then 0.1 to 0.95 "Scanning film" as rows arrive. For the flatbed the last two read "Warming
scanner and scanning" and "Scanning".

### `rows`

For a 16-bit scan only: the first `rows` rows of the raw file are complete and can be read while the scan goes
on. Sent at most five times a second and once at the end.

| Field | Type | Notes |
|---|---|---|
| `event` | `"rows"` | |
| `path` | string | the raw `.rgb16` file |
| `width`, `height` | integer | the whole picture, in pixels |
| `rows` | integer | complete rows from the top |
| `region_inches` | array of 4 numbers | the area the driver accepted |

<!-- schema: event.rows.schema.json -->
```json
{"event": "rows", "path": "/tmp/scan/print.rgb16", "width": 300, "height": 300, "rows": 300,
 "region_inches": [0, 0, 1, 1]}
```

On the V600 the rows came in at the end of each scan, not along the way: a small flatbed scan arrived in one band,
and Timeline Negative Scanner measured a 3,200 DPI film capture under macOS 26 delivering its first rows after 88
of its 92 seconds.

### `result`

`{"event": "result", "data": ...}`, where `data` depends on the command (below).

### `error`

| Field | Type | Notes |
|---|---|---|
| `event` | `"error"` | |
| `message` | string | what went wrong, in words |
| `code` | string, optional | for a program: see the table |
| `driver_error_code` | integer, optional | the error the scanner's driver raised, as ImageCaptureCore numbers it (for example -9933) |
| `driver_error_domain` | string, optional | its error domain, for example `com.apple.ImageCaptureCore` |
| `driver_error_text` | string, optional | its own text |
| `scan_copy` | object, optional | on an error after a scan was asked for: see "The copy Image Capture leaves" |

The three `driver_error_` fields come together, on an error that ends a scan after the driver raised an error of
its own during it (the first one it raised), and on "The scanner reported an error". A scan can end with no rows
and no error from the driver's last callback while the driver raised one along the way: the `message` then says
"The scanner sent 0 of 0 rows." and only these fields say why. After a cancel they can hold the driver's own
answer to it.

The error messages and the scan's `warnings` were written for Timeline Negative Scanner's window, so some name
its buttons ("press Refresh", "choose Film type: Positive / slide"). Show your own words, keyed on `code` and the
driver fields, and keep the message for a log.

| `code` | Meaning |
|---|---|
| `scan_area` | This area cannot be scanned at this resolution as asked, and nothing has moved. Split the area into smaller scans. |
| `not_answering` | The scanner is missing, switched off or unplugged, or its session did not open within a minute. |
| `busy` | The driver session could not be opened, usually because another program has the scanner. |
| `cancelled` | The run was cancelled. |
| none | Anything else: the message says what. |

<!-- schema: event.error.schema.json -->
```json
{"event": "error", "message": "The scanner sent 0 of 0 rows.", "driver_error_code": -9933,
 "driver_error_domain": "com.apple.ImageCaptureCore", "driver_error_text": "An error occurred during scanning."}
```

## Replies

### `list`

`data` is an array, one object per scanner (empty when there is none).

| Field | Notes |
|---|---|
| `id` | the scanner's name, or its persistent id when two attached scanners share a name |
| `name` | the scanner's name |
| `manufacturer` | `"EPSON"` for an Epson (by USB vendor id or name), otherwise `""` |
| `driver_version` | the Image Capture driver's version, from its bundle |
| `driver_info` | the same as `driver_version` |
| `driver_family` | `"ica"` |
| `module_path` | the driver's bundle path |
| `usb_vendor_id`, `usb_product_id` | integers |
| `transport` | for example `"ICTransportTypeUSB"` |

<!-- schema: reply.list.schema.json -->
```json
{"event": "result", "data": [{"id": "EPSON Perfection V600", "name": "EPSON Perfection V600",
 "manufacturer": "EPSON", "driver_version": "5.8.23", "driver_info": "5.8.23", "driver_family": "ica",
 "module_path": "/Library/Image Capture/Devices/EPSON Scanner.app", "usb_vendor_id": 1208,
 "usb_product_id": 314, "transport": "ICTransportTypeUSB"}]}
```

### `capabilities`

| Field | Type | Notes |
|---|---|---|
| `source` | object | the scanner, as in `list` |
| `units` | array of integers | the functional units the driver offers in this session: 0 flatbed, 1 positive transparency, 2 negative transparency, 3 document feeder |
| `film_supported` | boolean | film only: true when a film unit was found and the fields below describe it, false when the driver never offered one (then only `source`, `units` and the `ice_` fields are sent). Left out of a flatbed reply. |
| `ice_supported`, `ice_confirmed` | boolean | always false: Image Capture offers no Digital ICE |
| `ice_reason` | string | why |
| `unit_type` | integer | the unit every field below describes: 0 flatbed; for film 1, or 2 when the driver offers only a negative unit |
| `width`, `height` | `{"current": inches}` | the unit's whole area |
| `frame_xresolution` | `{"minimum", "maximum"[, "values"]}` | DPI, capped at the optical resolution; `values` only when the driver lists at most 64 values |
| `optical_resolution` | integer | the higher of the unit's two native resolutions |
| `preferred_resolutions` | array of integers | the driver's own menu |
| `resolution_ranges` | array of `[first, last]` | every resolution the driver accepts, uncapped |
| `bit_depths` | array of integers | bits per channel the driver offers |
| `vendor_features` | array of strings | the driver's own settings by internal name |
| `document_type`, `supported_document_types` | integer, array | ImageCaptureCore document types (72 to 78 are film sizes) |

Only the chosen unit is described. A flatbed that the driver does not offer is an `error` ("The scanner's driver
offers no flatbed"), not a reply.

The V600's flatbed:

<!-- schema: reply.capabilities.schema.json -->
```json
{"event": "result", "data": {"source": {"id": "EPSON Perfection V600", "name": "EPSON Perfection V600",
 "manufacturer": "EPSON", "driver_version": "5.8.23", "driver_info": "5.8.23", "driver_family": "ica",
 "module_path": "/Library/Image Capture/Devices/EPSON Scanner.app", "usb_vendor_id": 1208,
 "usb_product_id": 314, "transport": "ICTransportTypeUSB"},
 "units": [0, 1, 2], "ice_supported": false, "ice_confirmed": false,
 "ice_reason": "Epson's Mac drivers do not include Digital ICE, so scans on a Mac are made without it.",
 "unit_type": 0, "width": {"current": 8.5}, "height": {"current": 11.7},
 "frame_xresolution": {"minimum": 50, "maximum": 6400}, "optical_resolution": 6400,
 "preferred_resolutions": [50, 72, 96, 150, 200, 240, 266, 300, 350, 360, 400, 600, 720, 800, 1200, 1600,
 2400, 3200, 4800, 6400], "resolution_ranges": [[50, 12800]], "bit_depths": [1, 8, 16],
 "vendor_features": ["VF_UNSHARPMASK", "VF_DESCREEN", "VF_BACKLIGHTCORRECTION", "VF_DUSTREMOVAL",
 "VF_COLORRESTORATION"], "document_type": 3, "supported_document_types": [1, 3]}}
```

The film unit's reply has `"film_supported": true`, `"unit_type": 1`, a 2.7 x 9.54 inch area, document type 77
and document types 72 to 77; the rest is the same (`protocol/examples/mac-v600-capabilities-reply.json`).

### `scan`

| Field | Type | Notes |
|---|---|---|
| `path` | string | the raw file |
| `transfer_format` | string | `"rgb16le"` or `"rgb8"` |
| `width`, `height` | integer | pixels |
| `bit_depth` | integer | 8 or 16 |
| `dpi` | number | the resolution the driver accepted |
| `region_inches` | array of 4 numbers | the area the driver accepted |
| `warnings` | array of strings | things the person should know, for example a resolution the driver changed |
| `gamma` | null | |
| `ice_requested`, `ice_applied` | boolean | false |
| `ice_evidence` | null | |
| `output_inverted` | boolean | false |
| `positive_transparency` | boolean | true when the positive transparency unit scanned |
| `transfer_info` | object | `bridge`, `bands`, `max_rows_per_band`, `seconds`, `seconds_to_first_band`, `driver`, `unit`, `bits_per_component`, `big_endian`, `color_profile`, `features_off`, `features_not_off`, `levels_p99` |
| `scan_copy` | object | see "The copy Image Capture leaves" (version 4 and later) |

A 16-bit flatbed scan of a 1 inch square on the V600 (path replaced):

<!-- schema: reply.scan.schema.json -->
```json
{"event": "result", "data": {"path": "/tmp/scan/print.rgb16", "transfer_format": "rgb16le",
 "region_inches": [0, 0, 1, 1], "dpi": 300, "width": 300, "height": 300, "bit_depth": 16,
 "gamma": null, "warnings": [], "ice_requested": false, "ice_applied": false, "ice_evidence": null,
 "output_inverted": false, "positive_transparency": false,
 "transfer_info": {"bridge": "ica", "bands": 1, "max_rows_per_band": 300, "seconds": 8.91,
 "seconds_to_first_band": 7.89, "driver": "5.8.23", "unit": "flatbed", "bits_per_component": 16,
 "big_endian": false, "color_profile": "", "features_off": ["VF_UNSHARPMASK", "VF_DESCREEN",
 "VF_BACKLIGHTCORRECTION", "VF_DUSTREMOVAL", "VF_COLORRESTORATION"], "features_not_off": [],
 "levels_p99": [245, 248, 248]},
 "scan_copy": {"removed": 1, "removed_bytes": 540112, "left": 0}}}
```

## Picture data

The connector writes the picture to a file; it never sends pixels on standard output.

| `transfer_format` | File | Layout |
|---|---|---|
| `"rgb16le"` | `output_path` with the extension `.rgb16` | raw, no header: `height` rows from the top, each `width` pixels of red, green, blue, each sample a 16-bit unsigned little-endian number. Size: `width x height x 6` bytes. |
| `"rgb8"` | `output_path` with the extension `.rgb8` | the same with 8-bit samples. Size: `width x height x 3` bytes. |

- The connector writes rows as the driver delivers them, at their own place in the file. Use a file only after
  the `result` event, or only the rows a `rows` event names.
- On an error the raw file can be left behind, empty or part written. Delete it.
- The samples are what the driver sends. No gamma is set, and on the V600 the bands carried no colour profile
  (`transfer_info.color_profile` names one if a driver sends it).
- Film comes back as the light passes through it: a colour negative stays an orange negative, because the
  positive transparency unit is chosen. The connector never inverts (`output_inverted` is always false).
- The connector switches off the driver's retouching settings it knows by name (unsharp mask, descreening,
  backlight correction, dust removal, colour restoration); `transfer_info.features_off` and `features_not_off`
  say which it found.
- Orientation is the driver's.

## The copy Image Capture leaves

Image Capture writes every scan to a file of its own as well, even when a program asks for the picture in memory,
as this connector does. The file is a complete copy of the picture, in the user's temporary folder
(`getconf DARWIN_USER_TEMP_DIR`), named with a UUID and `.ica`: 112 bytes of header, then the pixels. The scanner's
driver writes it, under a name ImageCaptureCore makes up inside the connector. ImageCaptureCore does not delete it
afterwards, and offers no setting to prevent it and no way to ask for its name. A 35 mm frame at 3,200 DPI and 16
bits leaves 86 MB.

From version 4 the connector deletes that file once the scan has ended and the driver session is closed: after a
complete scan, a driver error, a cancel, or (dependably from version 5) when the program that started it goes
away. It deletes one file at most, and only a file it can prove is this scan's copy: a plain file of this user,
directly in that folder, that was not there before the scan, and

- the connector itself had it open while rows arrived (ImageCaptureCore reads the rows back from it), or
- when no rows arrived that way: it is the only such file that appeared during the scan, this scanner's own driver
  was seen holding it open and has closed it since, and it is empty or its header and size fit the scan.

If another program scans at the same time and there is any doubt which file is whose, the connector deletes neither.
It says what it did in `scan_copy`, in the `scan` reply and in any `error` after a scan was asked for:

| Field | Type | Notes |
|---|---|---|
| `removed` | integer | 1 when the copy was deleted, otherwise 0 |
| `removed_bytes` | integer | its size, header included |
| `left` | integer | files that appeared during the scan and may be its copy, left because the connector could not prove it. Not 0: tell the person, or note it in a log. |

An error before a scan was asked for (a refused area, a missing scanner) has no `scan_copy`.

<!-- schema: event.error.schema.json -->
```json
{"event": "error", "message": "Scan cancelled.", "code": "cancelled",
 "scan_copy": {"removed": 1, "removed_bytes": 270112, "left": 0}}
```

What remains:

- **A connector that is itself ended during a scan** deletes nothing, and the driver still finishes the scan and
  writes the whole picture. That goes for SIGTERM, SIGINT and SIGHUP, for a crash, and for SIGKILL, which no program
  can handle. So use `cancel_file` and wait for the last line, 30 seconds at least (a cancelled film scan took the
  V600 up to 15.4), and end the process only when that fails.
- **Version 4 can leave the copy when the program that started it goes away.** The first line it writes to a program
  that is gone ends it (SIGPIPE), before it has cancelled the scan. Version 5 ignores that signal.
- **Versions 1 to 3 leave a copy of every scan.** A program that uses one should move to version 5. Do not delete
  `*.ica` files by pattern: another program's scan may be among them, or be in progress.
- A driver that cannot write Apple's raw format is asked for a TIFF file instead. That was read from the framework,
  not seen: the connector does not look for such a file.

## Resolution and area

- Areas are `[left, top, right, bottom]` in inches, measured in the chosen unit's own area from its top left
  corner (for film, not the whole glass). `capabilities` gives its size (`width`, `height`).
- Before scanning, the connector sets the area and resolution, reads back what the driver accepted, and checks:
  - Over 115 megapixels at the accepted resolution: error `scan_area`, "Selected scan area exceeds 115
    megapixels. It must be split into smaller scans."
  - An empty area: error `scan_area`.
  - With `strict_resolution: true`: a resolution the driver changed by more than 0.1 DPI is an error: "This
    scanner's driver does not offer N DPI. Choose another resolution." (no code) when the driver lists
    resolutions and N is not among them, otherwise `scan_area`. An area the driver clipped is `scan_area`.
  - With `strict_resolution: false`: the driver may adjust; the change is listed in `warnings`.
- A driver may also return more than 120 megapixels or invalid dimensions; the connector refuses that.
- On the V600 the largest area the driver takes at a high resolution depends on the area. Answer `scan_area` by
  splitting the area into smaller scans.

## Timeouts

The caller enforces the overall time. Timeline Negative Scanner, for example, allows `list` 60 seconds,
`capabilities` 120 and a scan 630 to 3,630 depending on its size, then creates the cancel file or ends the process
(see "Cancelling").

Inside the connector: it waits up to 12 seconds for the scanner list; up to 60 seconds for the driver session to
open (then `not_answering`); for the unit, asks every half second for 3 seconds, then closes and opens the session
again, up to 4 sessions (a session opened right after a scan can lack the film unit); and up to 8 seconds for the
session to close at the end. There is no limit on the scan itself.

## Cancelling

Create the file named in `cancel_file`. Its contents do not matter.

- The connector looks for it ten times a second during the whole run. Before a scan starts it ends at once with
  `cancelled`. During a scan it asks the driver to cancel and ends with `cancelled` when the driver answers,
  which can take seconds (measured on the V600: 4.8 seconds in one film scan, 15.4 in another).
- Give the connector time to stop through the driver before ending the process. Ending it with its session open
  holds the scanner from other programs for a while.
- Ending the process that started the connector also cancels the scan.

## The trace

With `trace_path`, the connector appends one JSON line per step to that file, flushed as it goes, so a hang or a
crash still leaves it. Each line has `event` and `t` (seconds since the start). It holds no paths from the request
and no picture data: the scanners the system sees (name, USB ids, driver path and version, never a serial number),
the driver's functional units and everything they report, what was asked and what the driver accepted, every
driver callback and error with its domain and code, timings, and a coarse summary of the levels that arrived. It
stops growing at 4 MB. Its `start` line carries `bridge_version`. Its events: `start`, `device_added`,
`device_removed`, `enumerated`, `browse_timeout`, `devices`, `renamed` (`wanted` and `name`: `device_id` was found
under a changed name), `not_found`, `open_session`, `session_opened`,
`ready`, `select_unit`, `reopen_session`, `no_film_unit`, `no_flatbed`, `unit_selected`, `unit`, `assumption`,
`set`, `resolution_not_listed`, `scan_requested`, `status`, `band`, `scan_complete`, `device_error`,
`device_gone`, `cancel`, `fail`, `close_session`, `session_closed`, `close_session_timeout`, `waiting`,
`scan_copy`, `trace_truncated` and `end`.

## Limits

- **Two units.** The film unit (the positive one, or the negative one when the driver offers no positive one) or
  the flatbed. Not the document feeder, and not the negative unit of a scanner that has a positive one.
- **No colour modes.** RGB only. There is no grey or black-and-white mode, though drivers list other bit depths
  (`bit_depths` can include 1).
- **No Digital ICE**, through Image Capture.
- **Take the document mat out before a film scan.** On the V600, a film scan with the white document mat still
  in the lid ends about 6 seconds in with no rows and `driver_error_code` -9933 ("An error occurred during
  scanning"; ImageCaptureCore's name for the code is "unsolicited error information received from a scanner").
  Once it hung instead, so keep a timeout. When a film scan ends this way, an app can tell the person to take the
  mat out of the lid.
- **The resolution you ask for is a request.** Above the optical resolution the driver only interpolates;
  `frame_xresolution` stops at the optical resolution, but a scan request above it is not refused.
- **One scanner, one program, one request at a time.** Do not run two connectors at once for one scanner, and
  quit the maker's own program and the system's scanning apps first.

## What has been run

On 2026-12-21, on an Epson Perfection V600 attached to a Mac (Apple silicon, macOS 27.2.1, ImageCaptureCore
2118.1, Epson's Image Capture driver 5.8.23):

- Version 3, through `examples/scan_example.py --unit flatbed`: `list`, `capabilities` and scans of a 1 inch
  square at 300 DPI, at 8 and at 16 bits, came back complete (300 x 300 pixels, 270,000 and 540,000 bytes, the
  16-bit file little-endian, with one `rows` event). The examples in `protocol/examples/` named `flatbed` are
  those runs.
- With the white document mat still in the scanner's lid:
  - Version 3 and version 2 (the copy Timeline Negative Scanner 0.20.21 ships), sent the same requests without
    `unit`: `capabilities` gave identical replies, and a film scan at 300 DPI, 8 bits, over a 1 inch square gave
    identical lines, except that version 3 added the `driver_error_` fields (-9933). Their traces differed only
    in `bridge_version`.
  - Version 2: film scans at 50, 300 and 600 DPI, 8 and 16 bits, strict and not, over a 1 inch square, a strip
    and the whole film area, on the positive and the negative unit, all failed as under "Limits". Cancelling a
    film scan ended with `cancelled` 4.8 seconds after the file appeared.
- Later the same day, with the mat out of the lid, every scan below completed with no warnings:
  - Version 3, through `examples/scan_example.py --unit film`: the whole film area (2.7 x 9.54 inches) at
    300 DPI, 8 bits. 810 x 2861 pixels, 6,952,230 bytes, 4 bands, the first after 24.6 seconds, 33.4 seconds in
    all, on the positive transparency unit.
  - Version 3 and version 2, sent the same request without `unit`: a 1 inch square at 300 DPI, 8 bits. Both gave
    300 x 300 pixels, 270,000 bytes, `rgb8`, in one band. The lines were the same except for the file path and
    two times in `transfer_info` (17.50 and 17.49 seconds, first band after 14.40 and 14.39). The traces had the
    same steps in the same order, and differed in `bridge_version`, the times and the summary of picture levels.
  - Version 3: an area the size of a 35 mm frame (1.4 x 1 inch) at 3,200 DPI, 16 bits. 4480 x 3200 pixels,
    86,016,000 bytes, `rgb16le`, 42 bands, the first after 43.7 seconds, 47.7 seconds in all, with two `rows`
    events near the end.
  - Version 3, `"unit": "flatbed"`: a 1 inch square at 300 DPI, 8 bits, 300 x 300 pixels, 270,000 bytes.

  These runs check that a scan completes. They do not judge how the picture looks.
- Version 4, the same day, on the same scanner and Mac, with every `.ica` file in the temporary folder listed before
  and after. After each of these runs the folder held no copy of the scan, and a made-up `.ica` file put there before
  the first five was still there:
  - Complete scans of a 1 inch square at 300 DPI: flatbed at 8 and 16 bits, film at 8 bits. Compared with version 3,
    the 8-bit scans gave the same events, fields and trace steps, plus `scan_copy`.
  - A film scan at 3,200 DPI and 16 bits, cancelled while rows arrived.
  - Scans cancelled before any row. On the flatbed, ImageCaptureCore deleted the file itself (`removed` 0, `left`
    0). On film the driver finished the scan and left the whole picture, and the connector deleted it.
  - A flatbed scan during which another `.ica` file appeared: the scan's copy was deleted, the other file was not.
  - A failure the connector itself raised in the middle of a scan (a build changed to refuse the first rows).

  Ended with SIGTERM in the middle of a scan, versions 3 and 4 both left a complete copy. A scan that the driver
  itself ends with an error was not run with version 4 (`tests/test_mac_connector.py` covers the file it leaves, with
  made-up files).
- Version 5, the same day, on the same scanner and Mac: the program that started the connector was ended during film
  scans, with every `.ica` file in the temporary folder listed before and after.
  - At 3,200 DPI and 16 bits (1.4 x 1 inch), as the first rows arrived, twice: the connector cancelled, the rest of
    the rows came all the same, and it deleted the copy (86,016,112 bytes). Version 4, in the same test, was ended by
    its next line and left that copy.
  - At 300 DPI and 8 bits (1 inch square), before any row: the driver ended 15.4 seconds after the cancel, and the
    connector deleted the copy (270,112 bytes). Version 4 did the same here, with nothing to write in between.
- The refusals (no request, unreadable request, unknown command, `ice: true`), an unknown scanner
  (`not_answering`), a cancel file present from the start (`cancelled`), an area over 115 megapixels and an empty
  area (`scan_area`) answered as this page says.

Version 6 (2026-12-29): the matching of a changed name was tested through `name_test` only
(`tests/test_mac_connector.py`). It was not run with a scanner.

Timeline Negative Scanner scanned film through version 2 on the same scanner and Mac on 2026-12-03, under macOS
26.4 (ImageCaptureCore 2020.2.2): 300 DPI previews and 3,200 DPI 16-bit frames came back complete.

Not run: the `busy` error; a scanner other than the V600.
