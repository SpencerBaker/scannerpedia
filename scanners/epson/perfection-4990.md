---
maker: Epson
model: Perfection 4990
display_name: Epson Perfection 4990
key: "4990"
other_names: [GT-X800]
name_tokens: ["4990", GT-X800]
usb_ids: ["04b8:012a"]
kind: flatbed with a film unit
film: [35 mm strips, 35 mm slides, "120", 4x5]
infrared: yes
optical_dpi: 4800
mac:
  route: maker's driver
  interface: Image Capture
  needs:
    - name: ICA Scanner Driver
      page: software/epson/ica-scanner-driver.md
      version: "5.8.23"
      infrared: no
  our_driver: no
  max_dpi: 4800
windows:
  route: maker's driver
  interface: TWAIN
  needs:
    - name: Epson Scan
      page: software/epson/epson-scan.md
      made_for: older Windows
      infrared: yes
      note: "Epson offers none for Windows 10 or 11. Version 3.04 has been seen to run on Windows 11."
  our_driver: no
  max_dpi: 4800
  tested:
    - result: fails
      what: film previews, each stopped by the app's Digital ICE question
      through: Timeline Negative Scanner, a version before 0.20.20
      driver: Epson Scan 3.04
      system: Windows 11
      date: 2026-12
      source: a user's report
    - result: works
      what: film previews, and the one-time Digital ICE check
      through: Timeline Negative Scanner 0.20.20
      driver: Epson Scan 3.04
      system: Windows 11
      date: 2026-12
      source: a user's report
    - result: partly
      what: a plain 2,400 DPI film scan in two parts; the second part would not start
      through: Timeline Negative Scanner 0.20.20
      driver: Epson Scan 3.04
      system: Windows 11
      date: 2026-12
      source: a user's report
    - result: partly
      what: film scans with Digital ICE; the photographs came out poor, for a reason not yet known
      through: Timeline Negative Scanner 0.20.20
      driver: Epson Scan 3.04
      system: Windows 11
      date: 2026-12
      source: a user's report
sources:
  - "Epson's guide, specifications: https://support2.epson.net/manuals/english/scanner/perfection4990/ref_g/SPECS_2.HTM"
  - "Epson's guide, Digital ICE: https://support2.epson.net/manuals/english/scanner/perfection4990/ref_g/SET_1.HTM"
  - "The model list in Epson's Image Capture driver 5.8.23 (USB id, names, film units)"
  - "Epson's support pages, user guides and brochures, read on 2026-11-25 and 26 (which Epson software each model has)"
  - "Hamrick's VueScan page for this model (film and infrared)"
  - "Timeline Negative Scanner's model table"
  - "Timeline Negative Scanner's page on infrared dust removal: https://timelinescan.com/timeline-negative-scanner/digital-ice-mac/"
  - "A scanner report from a Timeline Negative Scanner user, December 2026 (Windows 11)"
---

# Epson Perfection 4990

A flatbed scanner for prints and documents, with a light in the lid for film: 35 mm strips, 35 mm slides, 120 film
and 4x5 sheets. It has an infrared lamp for removing dust from film. In Japan it is sold as the GT-X800.

## On a Mac

Nobody has reported running this scanner here yet. These steps follow Epson's documents and drivers.

1. Get the **ICA Scanner Driver** from Epson's website, and install it. It lets the Mac's own Image Capture app, and
   programs that use it, reach the scanner. Version 5.8.23 of the driver lists this scanner.
2. Connect the scanner with its USB cable and switch it on.
3. Check that the Mac sees it: open **Image Capture** (in your Applications folder) and look for the scanner in the
   list.
4. To scan a print: put it face down on the glass, close the lid, choose the scanner in Image Capture and press
   **Scan**.
5. To scan film: put the film in Epson's film holder as the user's guide shows, and take the white backing out of
   the lid if it has one. Then scan with Image Capture, choosing the film unit, or with [Timeline Negative
   Scanner](https://timelinescan.com/timeline-negative-scanner/), a free app that finds each frame and turns
   negatives into finished photographs. Quit Image Capture first: only one program can use the scanner at a time.
6. Dust removal with infrared: Epson's Mac drivers do not offer it to other programs. [Timeline Negative
   Scanner](https://timelinescan.com/timeline-negative-scanner/), a free app, has its own infrared pass that it
   tries on this model. It runs a check of about four minutes before the first scan with dust removal, and leaves
   dust removal off if the check fails. Nobody has reported that check here yet. Do not use it on Kodachrome slides
   or on traditional black-and-white film.

## On Windows

One user has reported running this scanner on Windows 11 with Epson Scan 3.04 (see Known problems). Otherwise these
steps follow Epson's documents and drivers.

1. Epson offers **Epson Scan** for this scanner for older versions of Windows only, and none for Windows 10 or 11.
   On an older Windows, get it from Epson's support and downloads page for the Perfection 4990 and install it.
2. Connect the scanner with its USB cable and switch it on.
3. Check that Windows sees it: open Epson Scan and check that it finds the scanner.
4. To scan a print: put it face down on the glass, close the lid and scan with Epson Scan.
5. To scan film: put the film in Epson's film holder as the user's guide shows, and take the white backing out of
   the lid if it has one. Then scan with Epson Scan.
6. Dust removal with infrared: in Epson Scan it is called **Digital ICE**. Epson's guide says it does not work with
   the film area guide. Do not use it on Kodachrome slides or on traditional black-and-white film.

## Known problems

- **Windows 11: the driver does not answer a question about Digital ICE.** With Epson Scan 3.04 on Windows 11,
  Timeline Negative Scanner before 0.20.20 stopped every Preview because of this. On one user's 4990, 0.20.20's
  Preview and its one-time Digital ICE check then worked. The photographs scanned there with Digital ICE came out
  poor, and the cause is not known yet. The 4490 had the same stop: see
  [Epson Scan's known problems](../../software/epson/epson-scan.md#known-problems).
- **Windows 11: the second part of a long scan would not start.** After a plain 2,400 DPI pass of about 80
  megapixels, Epson Scan 3.04 refused to start the next part of the scan a moment later, with Epson's box "EPSON
  Scan cannot be started", which offers its Troubleshooting Assistant. Shorter passes, and passes with Digital ICE,
  went on to the next part without trouble. The likely cause is that the scanner is still busy just after a long
  pass; that is not proven. Timeline Negative Scanner 0.20.21 answers No on that box, waits 5, 10 and then 15
  seconds and tries again; it has not been tried on a 4990 yet.
- **Windows 10 and 11: Epson offers no driver.** Scan with other scanning software, such as VueScan or SilverFast,
  or use a Mac. The same is true of other older Epson scanners: see
  [Epson Scan's known problems](../../software/epson/epson-scan.md#known-problems).
