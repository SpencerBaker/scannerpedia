---
maker: Epson
model: Perfection V600 Photo
display_name: Epson Perfection V600
key: v600
other_names: [GT-X820]
name_tokens: [V600, GT-X820]
usb_ids: ["04b8:013a"]
kind: flatbed with a film unit
film: [35 mm strips, 35 mm slides, "120"]
film_area: {width_in: 2.7, height_in: 9.54}
infrared: yes
optical_dpi: 6400
mac:
  route: maker's driver
  interface: Image Capture
  needs:
    - name: ICA Scanner Driver
      page: software/epson/ica-scanner-driver.md
      version: "5.8.23"
      link: https://epson.com/Support/Scanners/Perfection-Series/Epson-Perfection-V600-Photo/s/SPT_B11B198011
      infrared: no
    - name: Epson Scan 2
      page: software/epson/epson-scan-2.md
      version: "6.7.84"
      link: https://epson.com/Support/Scanners/Perfection-Series/Epson-Perfection-V600-Photo/s/SPT_B11B198011
      infrared: no
      note: Epson's own scanning program. It also lets the Mac reach the scanner.
  connector: drivers/connectors/mac/ica_bridge.m
  our_driver: no
  max_dpi: 6400
  infrared:
    available: yes
    through: Timeline Negative Scanner's own infrared pass
    check_first: no
  tested:
    - result: works
      what: film previews, and 16-bit film scans of 35 mm at 3,200 DPI
      through: Timeline Negative Scanner 0.16.0
      driver: ICA Scanner Driver 5.8.23
      system: macOS 26.4, Apple silicon
      date: 2026-11-25
      source: the maintainers' own scanner
    - result: works
      what: film scans with infrared dust removal
      through: Timeline Negative Scanner 0.20.1
      system: macOS 26.4, Apple silicon
      date: 2026-11-27
      source: the maintainers' own scanner
    - result: works
      what: flatbed scans at 300 DPI, 8 and 16 bits per channel
      through: Scannerpedia's Mac connector 3
      driver: ICA Scanner Driver 5.8.23
      system: macOS 27.2.1, Apple silicon
      date: 2026-12-21
      source: the maintainers' own scanner
    - result: works
      what: film scans at 300 DPI (8-bit, whole film area) and 3,200 DPI (16-bit, an area the size of one 35 mm frame), with the document mat out of the lid
      through: Scannerpedia's Mac connector 3
      driver: ICA Scanner Driver 5.8.23
      system: macOS 27.2.1, Apple silicon
      date: 2026-12-21
      source: the maintainers' own scanner
windows:
  route: maker's driver
  interface: TWAIN
  needs:
    - name: Epson Scan
      page: software/epson/epson-scan.md
      version: "3.9.3.3"
      link: https://epson.com/Support/Scanners/Perfection-Series/Epson-Perfection-V600-Photo/s/SPT_B11B198011
      infrared: yes
    - name: Epson Scan 2
      page: software/epson/epson-scan-2.md
      link: https://epson.com/Support/Scanners/Perfection-Series/Epson-Perfection-V600-Photo/s/SPT_B11B198011
      infrared: no
      note: Epson says its Epson Scan 2 driver for the V600 has no Digital ICE.
  our_driver: no
  max_dpi: 6400
  timeouts: {cancel_seconds: 180}
  infrared:
    available: yes
    through: Digital ICE in Epson Scan
    check_first: no
    confirmed_driver_versions: ["3.9"]
    max_capture_megapixels: 60
  tested:
    - result: works
      what: film previews, film scans with and without Digital ICE, and a one-time Digital ICE check
      through: Timeline Negative Scanner 0.15.0
      driver: Epson Scan 3.9.3.3
      system: Windows
      date: 2026-11-25
      source: the maintainers' own scanner
    - result: works
      what: a 3,200 DPI film scan in two parts
      through: Timeline Negative Scanner 0.20.21 (run from its source code)
      system: Windows
      date: 2026-12-11
      source: the maintainers' own scanner
sources:
  - "Epson's product page: https://epson.com/For-Home/Scanners/Photo/Epson-Perfection-V600-Photo/p/B11B198011"
  - "Epson's support page and downloads: https://epson.com/Support/Scanners/Perfection-Series/Epson-Perfection-V600-Photo/s/SPT_B11B198011"
  - "Epson's guide to Digital ICE on the V600: https://support2.epson.net/manuals/english/scanner/perfectionv600p/guide/html/projs_3.htm"
  - The model list in Epson's Image Capture driver 5.8.23 (USB id, names, film units)
  - Timeline Negative Scanner's model table
  - The maintainers' own scanner, on a Mac and on Windows
---

# Epson Perfection V600 Photo

A flatbed scanner for prints and documents, with a light in the lid for film: 35 mm strips, 35 mm slides and
120 film. It has an infrared lamp for removing dust from film. In Japan it is sold as the GT-X820.

It always runs through Epson's own software, on a Mac and on Windows. The scanner needs files that only Epson's
software holds every time it is used, so there is no driver of ours for it.

## On a Mac

1. Go to [Epson's support page for the V600](https://epson.com/Support/Scanners/Perfection-Series/Epson-Perfection-V600-Photo/s/SPT_B11B198011)
   and choose your version of macOS.
2. Download and install the **ICA Scanner Driver**. It lets the Mac's own Image Capture app, and programs that
   use it, reach the scanner. If you also want Epson's own scanning program, install **Epson Scan 2** from the
   same page.
3. Connect the scanner with its USB cable and switch it on.
4. Check that the Mac sees it: open **Image Capture** (in your Applications folder). The scanner shows as
   **EPSON Perfection V600**. If it is not there, check the cable and the power, then install the ICA Scanner
   Driver again.
5. To scan a print: put it face down on the glass, close the lid, choose the scanner in Image Capture and press
   **Scan**. Epson Scan 2 works too, and so does [FrontBack Scanner](https://timelinescan.com/frontback-scanner/),
   a free app for prints.
6. To scan film: take the white backing (the document mat) out of the lid, put the film in Epson's film holder
   emulsion side down, set the holder on the glass and close the lid.
   Then scan with Epson Scan 2 or Image Capture, choosing the film unit, or with
   [Timeline Negative Scanner](https://timelinescan.com/timeline-negative-scanner/), a free app that finds each
   frame and turns negatives into finished photographs.
7. Dust removal with infrared: Epson says Epson Scan 2 for Mac does not include Digital ICE, and Epson's Mac
   drivers do not offer infrared to other programs. Timeline Negative Scanner does its own infrared pass on the
   V600: tick **Remove dust with infrared** before you scan. Do not use it on Kodachrome slides or on traditional
   black-and-white film.

## On Windows

1. Go to [Epson's support page for the V600](https://epson.com/Support/Scanners/Perfection-Series/Epson-Perfection-V600-Photo/s/SPT_B11B198011)
   and choose your version of Windows.
2. Download and install **Epson Scan** (version 3.9). Epson also offers Epson Scan 2 for the V600; install one
   or the other, not both. Choose Epson Scan if you want dust removal with infrared (Digital ICE): Epson says
   its Epson Scan 2 driver for the V600 does not have it.
3. Connect the scanner with its USB cable and switch it on.
4. Check that Windows sees it: open Epson Scan. If it says **Cannot communicate with the scanner**, check the
   cable and the power, then open it again.
5. To scan a print: put it face down on the glass, close the lid and scan with Epson Scan.
6. To scan film: take the white backing (the document mat) out of the lid, put the film in Epson's film holder
   emulsion side down, set the holder on the glass and close the lid. Then scan with Epson Scan, or with
   [Timeline Negative Scanner](https://timelinescan.com/timeline-negative-scanner/), which uses Epson Scan's
   driver. Close Epson Scan first: only one program can use the scanner at a time.
7. Dust removal with infrared: in Epson Scan it is **Digital ICE**, in Professional Mode
   ([Epson's guide](https://support2.epson.net/manuals/english/scanner/perfectionv600p/guide/html/projs_3.htm)).
   Timeline Negative Scanner uses the same Digital ICE through Epson Scan's driver. Do not use it on Kodachrome
   slides or on traditional black-and-white film.

## Known problems

- **Only one program at a time.** If a program says the scanner is in use, quit Image Capture, Preview, Epson
  Scan, Epson Scan 2 or any other scanning program, then try again.
- **Mac: the film unit is sometimes missing right after a scan.** Epson's Mac driver sometimes opens without its
  film unit just after a scan. Opening the scanner again brings it back; Timeline Negative Scanner does this by
  itself, which can add up to ten seconds.
- **Film scans stop with no picture while the white document mat is in the lid.** The mat covers the light in
  the lid that film scans need. On a Mac, through Image Capture, the scan then stops about 6 seconds in with no
  picture (error -9933); once it hung instead. Epson Scan 2's film preview fails too. Take the document mat out
  of the lid and scan again. Seen in 2026-12 on macOS 27.2.1 with Epson's ICA Scanner Driver 5.8.23; with the
  mat out, film scans worked on the same setup.
- **Windows: stopping a scan with Digital ICE is slow.** Early in a Digital ICE pass Epson's driver does not
  answer, so Cancel can take a minute or more. Wait for it. Forcing the scan to stop once left the scanner
  needing to be switched off and on again.
- **Windows: Digital ICE cleans less in very large scans.** Above about 60 megapixels in one scan (for example
  more than four 35 mm frames at 3,200 DPI) it was seen to leave much more dust. Scan large areas in parts.
  Timeline Negative Scanner does this by itself.
