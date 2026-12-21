# Adding or correcting a scanner: steps for an AI agent

You are helping a person add their scanner to Scannerpedia, or correct its page. The scanner is plugged into the
computer you run on. Work in a clone of https://github.com/SpencerBaker/scannerpedia.

## The rules

- **Ask before you install anything or change any setting** on the person's computer. That includes Python
  packages, drivers and the maker's software. Every command below only reads.
- **Facts only, each with its source.** A fact you read on the computer has the source "the scanner itself, on
  a Mac" (or Windows). A fact from a web page has that page's link. Write in your own words.
- **Never copy or translate code or text from SANE or any GPL project.** A fact taken from SANE (a USB id, say)
  names SANE as its source.
- **Never a serial number, a person's name or a picture.** USB listings show serial numbers: leave them out.
  Do not write the computer's name, the user's name or home folder paths.
- **Everything you add comes in under the MIT licence**, like the rest of the repository. Tell the person this,
  and that the pull request is public under their own GitHub name, before you open it.
- Talk to the person in plain words. They may not be technical.

## 1. Find the scanner

Make sure it is plugged in and switched on. Then read, without changing anything:

**On a Mac** (Terminal):

```sh
sw_vers; uname -m                                   # macOS version; arm64 is Apple silicon
system_profiler SPUSBHostDataType                   # USB devices (on older macOS: SPUSBDataType)
ioreg -p IOUSB -l -w0 | grep -E '"USB Product Name"|"USB Vendor Name"|"idVendor"|"idProduct"'
ls "/Library/Image Capture/Devices"                 # the makers' Image Capture drivers
ls "/Library/Image Capture/TWAIN Data Sources"      # the makers' TWAIN drivers
plutil -p "/Library/Image Capture/Devices/<driver>.app/Contents/Info.plist" | grep CFBundleShortVersionString
```

Then ask the person to open **Image Capture** (in Applications) and tell you the name the scanner shows under,
and which choices it offers (such as Flatbed, Positive Transparency, Negative Transparency).

**On Windows** (PowerShell):

```powershell
Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, OSArchitecture
Get-PnpDevice -PresentOnly | Where-Object InstanceId -like 'USB\VID_*' |
    Select-Object Class, FriendlyName, Status, @{n='Ids'; e={($_.InstanceId -split '\\')[1]}}
pnputil /enum-devices /class Image /drivers        # scanners, their driver packages and problem codes
(New-Object -ComObject WIA.DeviceManager).DeviceInfos | ForEach-Object { $_.Properties.Item('Name').Value }
Get-ChildItem "$env:WINDIR\twain_32", "$env:WINDIR\twain_64" -Recurse -Filter *.ds -ErrorAction SilentlyContinue |
    Select-Object FullName, @{n='Version'; e={$_.VersionInfo.FileVersion}}
```

The second command keeps only the `VID_xxxx&PID_xxxx` part of each device id, because the rest is often the
serial number. `pnputil` prints full instance ids: copy only the `VID_` and `PID_` part from it.

Write down:

- The USB vendor and product ids, as `"vvvv:pppp"` in lowercase hex (`VID_04B8&PID_013A` is `"04b8:013a"`).
- Every name the system gives the scanner (the USB name, the Image Capture, WIA or TWAIN name).
- Which driver claims it, and the maker's software installed, with versions.
- On Windows, any problem code the device list shows.

## 2. Look for its page

Search `scanners/` for the USB id (for example `grep -ril '04b8:013a' scanners`). If a page has it, correct or
add to that page instead of starting a new one. Some makers give several models one USB id: those pages share a
`group` line, and a new model with the same id joins that group.

## 3. Ask the person

- What do they scan with today (which program), and does it work?
- Which settings work: resolution, colour or grey, the film unit, dust removal with infrared?
- What went wrong, if anything?

Only what they tell you or what you saw goes in the page. Do not guess.

## 4. Write the page

Copy `TEMPLATE.md` to `scanners/<maker>/<model>.md`, lowercase, with hyphens for spaces and other characters
(maker "Epson" and model "Perfection V600 Photo" make `scanners/epson/perfection-v600-photo.md`). Fill in what
you know and delete every line you have no fact for. Only `maker`, `model`, `usb_ids`, `kind` and `sources` are
required. `schema.json` has every field and its limits.

- Add a `tested` line for what the person tried, with `source: contributor`, the program and its version, the
  system and its version, and today's date.
- Write the three sections, **On a Mac**, **On Windows** and **Known problems**, as short numbered steps a
  person who is not technical can follow. Follow `scanners/epson/perfection-v600-photo.md`. Where you know
  nothing for one system, say so in one line.

## 5. Run the check

Running the check needs Python 3.11 or later and two packages. Ask the person before you install them. They go
into a folder inside the clone, not into the system:

```sh
python3 -m venv .venv
.venv/bin/pip install -r tools/requirements.txt
.venv/bin/python tools/check.py
```

Fix every problem it names. It also rebuilds `scanners.json` and the table in `README.md`: commit those too. If
the person does not want anything installed, skip this step: the same check runs on the pull request.

## 6. Open a pull request

Tell the person that the pull request is public under their GitHub name and comes in under the MIT licence, and
ask before you open it. Then commit only the files you changed, push to a fork and open a pull request against
`main`, saying in one or two sentences what you added and how you learned it. The automatic check runs on it,
and a maintainer reviews and merges it.
