# Scannerpedia

A free, open list of scanners, and how to run each one on a Mac and on Windows. Each scanner has one short page:
which software to install, how to scan prints and film, and what goes wrong. The same facts sit in one file,
`scanners.json`, so programs can use them too.

It starts with 47 Epson scanners and three others that users of our apps have told us about. One of them, the
Epson Perfection V600 Photo, has been tested by the maintainers, and a few others carry what users have reported.
The rest are written from the makers' own documents and are marked "Not yet tested". More scanners are added by
the people who own them.

The repository has three parts:

- `scanners/`: one page for each scanner.
- `software/`: one page for each driver or scanning program that is not ours, such as Epson Scan. Many scanners
  share one, so what is true of the software is written there once, and the scanners' pages point to it.
- `drivers/`: our own code that runs scanners.

## Scanners

<!-- scanners:start -->
| Maker | Model | Mac | Windows | Film | Infrared | Our driver | Tested |
|---|---|---|---|---|---|---|---|
| Canon | [CanoScan LiDE 400](scanners/canon/canoscan-lide-400.md) | built into the system (Image Capture) | maker's driver (TWAIN), ScanGear | no | no | no | partly, Windows |
| Canon | [PIXMA TS3355](scanners/canon/pixma-ts3355.md) | built into the system (Image Capture) | maker's driver (TWAIN), MP Drivers | no | not known | no | Not yet tested |
| Epson | [Expression 10000XL](scanners/epson/expression-10000xl.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | 35 mm strips, 35 mm slides, 120, 4x5 | no | no | Not yet tested |
| Epson | [Expression 11000XL](scanners/epson/expression-11000xl.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | 35 mm strips, 35 mm slides, 120, 4x5 | no | no | Not yet tested |
| Epson | [Expression 12000XL](scanners/epson/expression-12000xl.md) | maker's driver (Image Capture), Epson Scan 2 | maker's driver (TWAIN), Epson Scan 2 | 35 mm strips, 35 mm slides, 120, 4x5 | no | no | Not yet tested |
| Epson | [Expression 13000XL](scanners/epson/expression-13000xl.md) | maker's driver (Image Capture), Epson Scan 2 | maker's driver (TWAIN), Epson Scan 2 | 35 mm strips, 35 mm slides, 120, 4x5 | no | no | Not yet tested |
| Epson | [Expression 1600](scanners/epson/expression-1600.md) | maker's driver (Image Capture), ICA Scanner Driver | not known | 35 mm strips, 35 mm slides, 120, 4x5 | no | no | Not yet tested |
| Epson | [Expression 1640XL](scanners/epson/expression-1640xl.md) | maker's driver (Image Capture), ICA Scanner Driver | not known | 35 mm strips, 35 mm slides, 120, 4x5 | no | no | Not yet tested |
| Epson | [Expression 1680](scanners/epson/expression-1680.md) | maker's driver (Image Capture), ICA Scanner Driver | not known | 35 mm strips, 35 mm slides, 120, 4x5 | no | no | Not yet tested |
| Epson | [F-3200](scanners/epson/f-3200.md) | maker's driver (Image Capture), ICA Scanner Driver | not known | 35 mm strips, 35 mm slides, 120 | no | no | Not yet tested |
| Epson | [GT-X830](scanners/epson/gt-x830.md) | maker's driver (Image Capture), ICA Scanner Driver | not known | 35 mm strips, 35 mm slides, 120 | yes | no | Not yet tested |
| Epson | [GT-X970](scanners/epson/gt-x970.md) | maker's driver (Image Capture), ICA Scanner Driver | not known | 35 mm strips, 35 mm slides, 120, 4x5 | yes | no | Not yet tested |
| Epson | [Perfection 1200](scanners/epson/perfection-1200.md) | maker's driver (Image Capture), ICA Scanner Driver | not known | 35 mm strips, 35 mm slides | no | no | Not yet tested |
| Epson | [Perfection 1240](scanners/epson/perfection-1240.md) | maker's driver (Image Capture), ICA Scanner Driver | not known | 35 mm strips, 35 mm slides | no | no | Not yet tested |
| Epson | [Perfection 1250](scanners/epson/perfection-1250.md) | maker's driver (Image Capture), ICA Scanner Driver | not known | 35 mm strips, 35 mm slides | no | no | Not yet tested |
| Epson | [Perfection 1260](scanners/epson/perfection-1260.md) | maker's driver (Image Capture), ICA Scanner Driver | not known | 35 mm strips, 35 mm slides | no | no | Not yet tested |
| Epson | [Perfection 1640](scanners/epson/perfection-1640.md) | maker's driver (Image Capture), ICA Scanner Driver | not known | 35 mm strips, 35 mm slides | no | no | Not yet tested |
| Epson | [Perfection 1650](scanners/epson/perfection-1650.md) | maker's driver (Image Capture), ICA Scanner Driver | not known | 35 mm strips, 35 mm slides | no | no | Not yet tested |
| Epson | [Perfection 1660](scanners/epson/perfection-1660.md) | maker's driver (Image Capture), ICA Scanner Driver | not known | 35 mm strips, 35 mm slides | no | no | Not yet tested |
| Epson | [Perfection 1670](scanners/epson/perfection-1670.md) | maker's driver (Image Capture), ICA Scanner Driver | not known | 35 mm strips, 35 mm slides | no | no | Not yet tested |
| Epson | [Perfection 2400](scanners/epson/perfection-2400.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan (made for older Windows) | 35 mm strips, 35 mm slides | no | no | Not yet tested |
| Epson | [Perfection 2450](scanners/epson/perfection-2450.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan (made for older Windows) | 35 mm strips, 35 mm slides, 120, 4x5 | no | no | Not yet tested |
| Epson | [Perfection 2480](scanners/epson/perfection-2480.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan (made for older Windows) | 35 mm strips, 35 mm slides | no | no | Not yet tested |
| Epson | [Perfection 2580](scanners/epson/perfection-2580.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan (made for older Windows) | 35 mm strips, 35 mm slides | no | no | Not yet tested |
| Epson | [Perfection 3170 Photo](scanners/epson/perfection-3170-photo.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan (made for older Windows) | 35 mm strips, 35 mm slides, 120 | no | no | Not yet tested |
| Epson | [Perfection 3200](scanners/epson/perfection-3200.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan (made for older Windows) | 35 mm strips, 35 mm slides, 120, 4x5 | no | no | Not yet tested |
| Epson | [Perfection 3490](scanners/epson/perfection-3490.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | 35 mm strips, 35 mm slides | no | no | Not yet tested |
| Epson | [Perfection 3590](scanners/epson/perfection-3590.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | 35 mm strips, 35 mm slides | no | no | Not yet tested |
| Epson | [Perfection 4180](scanners/epson/perfection-4180.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan (made for older Windows) | 35 mm strips, 35 mm slides, 120 | no | no | Not yet tested |
| Epson | [Perfection 4490 Photo](scanners/epson/perfection-4490-photo.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | 35 mm strips, 35 mm slides, 120 | yes | no | fails, Windows |
| Epson | [Perfection 4870](scanners/epson/perfection-4870.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan (made for older Windows) | 35 mm strips, 35 mm slides, 120, 4x5 | yes | no | Not yet tested |
| Epson | [Perfection 4990](scanners/epson/perfection-4990.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan (made for older Windows) | 35 mm strips, 35 mm slides, 120, 4x5 | yes | no | yes, Windows |
| Epson | [Perfection V10](scanners/epson/perfection-v10.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | no | no | no | Not yet tested |
| Epson | [Perfection V100 Photo](scanners/epson/perfection-v100-photo.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | 35 mm strips, 35 mm slides | no | no | Not yet tested |
| Epson | [Perfection V200](scanners/epson/perfection-v200.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | 35 mm strips, 35 mm slides | no | no | Not yet tested |
| Epson | [Perfection V30](scanners/epson/perfection-v30.md) | maker's driver (Image Capture), ICA Scanner Driver | not known | no | no | no | Not yet tested |
| Epson | [Perfection V300](scanners/epson/perfection-v300.md) | maker's driver (Image Capture), ICA Scanner Driver | not known | 35 mm strips, 35 mm slides | no | no | Not yet tested |
| Epson | [Perfection V33](scanners/epson/perfection-v33.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | no | no | no | Not yet tested |
| Epson | [Perfection V330](scanners/epson/perfection-v330.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | 35 mm strips, 35 mm slides | no | no | Not yet tested |
| Epson | [Perfection V350 Photo](scanners/epson/perfection-v350-photo.md) | maker's driver (Image Capture), ICA Scanner Driver | not known | 35 mm strips, 35 mm slides | no | no | Not yet tested |
| Epson | [Perfection V37](scanners/epson/perfection-v37.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | no | no | no | Not yet tested |
| Epson | [Perfection V370](scanners/epson/perfection-v370.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | 35 mm strips, 35 mm slides | no | no | Not yet tested |
| Epson | [Perfection V500 Photo](scanners/epson/perfection-v500-photo.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | 35 mm strips, 35 mm slides, 120 | yes | no | yes, Windows |
| Epson | [Perfection V550 Photo](scanners/epson/perfection-v550-photo.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | 35 mm strips, 35 mm slides, 120 | yes | no | Not yet tested |
| Epson | [Perfection V600 Photo](scanners/epson/perfection-v600-photo.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | 35 mm strips, 35 mm slides, 120 | yes | no | yes, Mac and Windows |
| Epson | [Perfection V700 Photo](scanners/epson/perfection-v700-photo.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | 35 mm strips, 35 mm slides, 120, 4x5 | yes | no | Not yet tested |
| Epson | [Perfection V750 Pro](scanners/epson/perfection-v750-pro.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | 35 mm strips, 35 mm slides, 120, 4x5 | yes | no | Not yet tested |
| Epson | [Perfection V800](scanners/epson/perfection-v800.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | 35 mm strips, 35 mm slides, 120, 4x5 | yes | no | Not yet tested |
| Epson | [Perfection V850 Pro](scanners/epson/perfection-v850-pro.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | 35 mm strips, 35 mm slides, 120, 4x5 | yes | no | Not yet tested |
| HP | [LaserJet MFP M140w](scanners/hp/laserjet-mfp-m140w.md) | not known | built into the system (WIA) | no | not known | no | yes, Windows |
<!-- scanners:end -->

"Maker's driver" means the scanner runs through software from its maker, which you install from the maker's
page. "Our driver" names a driver in this repository that runs the scanner without it.

## Software

The makers' drivers and scanning programs, and the drivers built into the system, that run the scanners above.

<!-- software:start -->
| Maker | Software | Mac | Windows | Built in | Scanner pages |
|---|---|---|---|---|---|
| Apple | [AirScan](software/apple/airscan.md) | yes | no | yes | 1 |
| Canon | [IJ Scan Utility Lite](software/canon/ij-scan-utility-lite.md) | yes | no | no | 2 |
| Canon | [MP Drivers](software/canon/mp-drivers.md) | no | TWAIN | no | 1 |
| Canon | [ScanGear](software/canon/scangear.md) | no | TWAIN | no | 1 |
| Epson | [Epson Scan](software/epson/epson-scan.md) | no | TWAIN | no | 28 |
| Epson | [Epson Scan 2](software/epson/epson-scan-2.md) | Image Capture | TWAIN | no | 5 |
| Epson | [ICA Scanner Driver](software/epson/ica-scanner-driver.md) | Image Capture | no | no | 45 |
| HP | [HP Easy Scan](software/hp/hp-easy-scan.md) | yes | no | no | 1 |
| HP | [HP Smart](software/hp/hp-smart.md) | yes | yes | no | 1 |
| Microsoft | [eSCL driver](software/microsoft/escl-driver.md) | no | yes | yes | 1 |
| Microsoft | [WSD Scan Device](software/microsoft/wsd-scan-device.md) | no | yes | yes | 1 |
<!-- software:end -->

Under "Mac" and "Windows" is the way another program reaches a scanner through the software. "Yes" means the software
is for that system and its page gives no such way. "Built in" means it is part of the system and there is nothing to
install. The last column counts the scanner pages that point to it.

## Using a scanner's page

Open your scanner in the table above. The page has three parts:

- **On a Mac** and **On Windows**: numbered steps, from installing the maker's software to scanning prints and
  film.
- **Known problems**: what has gone wrong for others, and what to do about it. When a problem comes from software
  that several scanners share, the entry is short and links to the software's page, which has the rest.

The lines at the top of the page, between the two `---` lines, are the same facts written for programs. You can
skip them.

## How a scanner's page points to its software

In the header of a scanner's page, each piece of software to install is an entry under `needs`, and each driver
built into the system is an entry under `built_in`. The entry's `page` is the path of the software's own page, such
as `software/epson/epson-scan.md`, and its `name` is the name that page gives. What belongs to this scanner stays in
the entry: the version seen with it, the maker's page for this model, and `made_for` when the maker offers the
software only for, say, older Windows.

Each software page ends with the list of scanners that use it. `tools/check.py` builds that list from the pointers.

Where a fact goes:

- A problem or fact seen with one model stays on that model's page.
- It is written once, on the software's page, when it has been seen with two or more models that use that software,
  or when the software's maker states it for the software as a whole (give the link).
- Each affected scanner page then keeps one short entry under "Known problems": what happens, in one sentence; what
  is particular to this model (which versions it was seen with, whether a fix has been confirmed on this model); and
  a link to the software page's "Known problems".

## Using `scanners.json` in a program

`scanners.json` holds the facts of every scanner page and every software page in one file:

```json
{
  "format": 1,
  "scanners": [
    {"maker": "Epson", "model": "Perfection V600 Photo", "usb_ids": ["04b8:013a"], "file": "scanners/epson/perfection-v600-photo.md", "...": "..."}
  ],
  "software": [
    {"maker": "Epson", "name": "Epson Scan", "windows": {"interface": "TWAIN"}, "file": "software/epson/epson-scan.md", "...": "..."}
  ]
}
```

- `format` changes only when an existing field changes meaning. New fields can appear at any time: ignore the
  ones you do not know.
- Each entry under `scanners` is one scanner page's header, plus `file`, the page it came from. The fields are
  described in `schema.json`. Find a scanner by its USB ids (`"vvvv:pppp"`, lowercase hex); some makers
  give several models one id, and those pages share a `group`.
- Each entry under `software` is one software page's header, plus `file`. The fields are described in
  `software.schema.json`. To get from a scanner to its software, take the `page` of an entry under the scanner's
  `mac` or `windows`, in `needs` or `built_in`, and find the software entry whose `file` is the same.
- The file is built by `tools/check.py` from the pages. Do not edit it by hand.
- Treat it as data: check values before you use them, and show links only from hosts you trust.

## Add your scanner

If you use an AI agent on your computer (such as Claude Code or Codex), plug in the scanner and give the agent
this one sentence:

> Follow AGENTS.md in https://github.com/SpencerBaker/scannerpedia to add my scanner, which is plugged into this
> computer.

The agent finds the scanner's details on your computer without installing or changing anything, asks you a few
questions, writes the page and opens a pull request. The pull request is public, under your own GitHub name.

To do it by hand: copy `TEMPLATE.md` to `scanners/<maker>/<model>.md` and fill it in. Point it to its software's page
under `software/`; if there is none, copy `TEMPLATE_SOFTWARE.md` to `software/<maker>/<name>.md` and fill that in too.
Then run `python tools/check.py` and open a pull request.

The rules for every contribution:

- It comes in under the MIT licence, like the rest of the repository.
- Facts only, each with its source. Write them in your own words.
- Never copy or translate code or text from SANE or any other GPL project. A fact taken from SANE names SANE as
  its source.
- Never a serial number, a person's name or a picture.

## What "tested" means

A scanner is "tested" when someone ran it on a Mac or on Windows and wrote down what they tried, through which
program and version, on which system and when. Each of those is a `tested` line on its page, saying it
works, partly works or fails. In the table, "yes" means something worked, "partly" means nothing fully worked but
something partly did, and "fails" means every test failed. A page with no `tested` line reads "Not yet tested": its
facts come from the maker and other sources, not from a scan.

Today only the Epson Perfection V600 Photo is tested by the maintainers.

## Checking the files

```sh
python -m venv .venv
.venv/bin/pip install -r tools/requirements.txt
.venv/bin/python tools/check.py           # check the pages, then rebuild scanners.json, the tables and the lists
.venv/bin/python tools/check.py --check   # check only, change nothing
.venv/bin/python -m unittest discover -s tests
```

The same check runs on every pull request.

## Drivers

`drivers/` holds our code that runs scanners. Today that is a connector for the Mac: a small program that drives
the scanner maker's Image Capture driver, so any program can scan through it with one line of JSON. Beside it are
the protocol it speaks, with a schema and real examples for every message, and an example program that scans to a
PNG file. See [`drivers/README.md`](drivers/README.md).

A Windows connector, and drivers of our own that run a scanner without the maker's software, are coming.

## Who keeps it

Scannerpedia is maintained by the makers of [FrontBack Scanner](https://timelinescan.com/frontback-scanner/) and
[Timeline Negative Scanner](https://timelinescan.com/timeline-negative-scanner/), two free scanning apps.

## Licence

MIT, for the whole repository. See `LICENSE`.
