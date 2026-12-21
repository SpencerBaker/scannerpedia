# Scannerpedia

A free, open list of scanners, and how to run each one on a Mac and on Windows. Each scanner has one short page:
which software to install, how to scan prints and film, and what goes wrong. The same facts sit in one file,
`scanners.json`, so programs can use them too.

It starts with the Epson Perfection V600 Photo. More scanners are added by the people who own them.

## Scanners

<!-- scanners:start -->
| Maker | Model | Mac | Windows | Film | Infrared | Our driver | Tested |
|---|---|---|---|---|---|---|---|
| Epson | [Perfection V600 Photo](scanners/epson/perfection-v600-photo.md) | maker's driver (Image Capture), ICA Scanner Driver | maker's driver (TWAIN), Epson Scan | 35 mm strips, 35 mm slides, 120 | yes | no | yes, Mac and Windows |
<!-- scanners:end -->

"Maker's driver" means the scanner runs through software from its maker, which you install from the maker's
page. "Our driver" names a driver in this repository that runs the scanner without it.

## Using a scanner's page

Open your scanner in the table above. The page has three parts:

- **On a Mac** and **On Windows**: numbered steps, from installing the maker's software to scanning prints and
  film.
- **Known problems**: what has gone wrong for others, and what to do about it.

The lines at the top of the page, between the two `---` lines, are the same facts written for programs. You can
skip them.

## Using `scanners.json` in a program

`scanners.json` holds every scanner page's facts in one file:

```json
{
  "format": 1,
  "scanners": [
    {"maker": "Epson", "model": "Perfection V600 Photo", "usb_ids": ["04b8:013a"], "file": "scanners/epson/perfection-v600-photo.md", "...": "..."}
  ]
}
```

- `format` changes only when an existing field changes meaning. New fields can appear at any time: ignore the
  ones you do not know.
- Each entry is one scanner page's header, plus `file`, the page it came from. The fields are described in
  `schema.json`. Find a scanner by its USB ids (`"vvvv:pppp"`, lowercase hex); some makers give several models
  one id, and those pages share a `group`.
- The file is built by `tools/check.py` from the pages. Do not edit it by hand.
- Treat it as data: check values before you use them, and show links only from hosts you trust.

## Add your scanner

If you use an AI agent on your computer (such as Claude Code or Codex), plug in the scanner and give the agent
this one sentence:

> Follow AGENTS.md in https://github.com/SpencerBaker/scannerpedia to add my scanner, which is plugged into this
> computer.

The agent finds the scanner's details on your computer without installing or changing anything, asks you a few
questions, writes the page and opens a pull request. The pull request is public, under your own GitHub name.

To do it by hand: copy `TEMPLATE.md` to `scanners/<maker>/<model>.md`, fill it in, run `python tools/check.py`
and open a pull request.

The rules for every contribution:

- It comes in under the MIT licence, like the rest of the repository.
- Facts only, each with its source. Write them in your own words.
- Never copy or translate code or text from SANE or any other GPL project. A fact taken from SANE names SANE as
  its source.
- Never a serial number, a person's name or a picture.

## What "tested" means

A scanner is "tested" when someone ran it on a Mac or on Windows and wrote down what they tried, through which
program and version, on which system and when. Each of those is a `tested` line on its page. A page with no
`tested` line reads "Not yet tested": its facts come from the maker and other sources, not from a scan.

Today only the Epson Perfection V600 Photo is tested by the maintainers.

## Checking the files

```sh
python -m venv .venv
.venv/bin/pip install -r tools/requirements.txt
.venv/bin/python tools/check.py           # check the pages, then rebuild scanners.json and the table above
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
