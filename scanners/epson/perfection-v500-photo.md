---
maker: Epson
model: Perfection V500 Photo
display_name: Epson Perfection V500
key: v500
other_names: [GT-X770]
name_tokens: [V500, GT-X770]
usb_ids: ["04b8:0130"]
kind: flatbed with a film unit
film: [35 mm strips, 35 mm slides, "120"]
infrared: yes
optical_dpi: 6400
mac:
  route: maker's driver
  interface: Image Capture
  needs:
    - name: ICA Scanner Driver
      page: software/epson/ica-scanner-driver.md
      version: "5.8.23"
      infrared: no
  our_driver: no
  max_dpi: 6400
windows:
  route: maker's driver
  interface: TWAIN
  needs:
    - name: Epson Scan
      page: software/epson/epson-scan.md
      infrared: yes
      note: "Epson offers it. A user has reported scanning with it on Windows 11."
  our_driver: no
  max_dpi: 6400
  tested:
    - result: works
      what: scans
      through: Epson Scan (version not known)
      system: Windows 11
      date: 2026-12
      source: a user's report
    - result: works
      what: scans
      through: Windows Scan, Microsoft's scanning app (version not known)
      system: Windows 11
      date: 2026-12
      source: a user's report
    - result: works
      what: scans of prints
      through: FrontBack Scanner for Windows (version not known)
      system: Windows 10
      date: 2026-12
      source: a user's report
    - result: fails
      what: Preview stops with the error "Access is denied"
      through: FrontBack Scanner for Windows (version not known)
      system: Windows 11
      date: 2026-12
      source: a user's report
sources:
  - "Epson's specifications: https://www.epson.com.au/products/scanner/perfectionv500photo_specs.asp"
  - "The model list in Epson's Image Capture driver 5.8.23 (USB id, names, film units)"
  - "Epson's support pages, user guides and brochures, read on 2026-11-25 and 26 (which Epson software each model has)"
  - "Hamrick's VueScan page for this model (film and infrared)"
  - "Timeline Negative Scanner's model table"
  - "Timeline Negative Scanner's page on infrared dust removal: https://timelinescan.com/timeline-negative-scanner/digital-ice-mac/"
  - "A FrontBack Scanner user's report, December 2026"
---

# Epson Perfection V500 Photo

A flatbed scanner for prints and documents, with a light in the lid for film: 35 mm strips, 35 mm slides and 120
film. It has an infrared lamp for removing dust from film. In Japan it is sold as the GT-X770.

## On a Mac

Nobody has reported running this scanner here yet. These steps follow Epson's documents and drivers.

1. Get the **ICA Scanner Driver** from Epson's support and downloads page for the Perfection V500 Photo, and install
   it. It lets the Mac's own Image Capture app, and programs that use it, reach the scanner. Version 5.8.23 of the
   driver lists this scanner. Epson lists that version for macOS 10.5 to 27. It is Epson's only driver for this
   scanner on macOS 11 and later.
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

One user has reported scanning with this scanner on Windows 10 and 11 (see Known problems). Otherwise these steps
follow Epson's documents and drivers.

1. Get **Epson Scan** from Epson's support and downloads page for the Perfection V500 Photo and install it. It was
   version 3.7.7.0 on 2026-11-25. A user has reported scanning with Epson Scan on Windows 11.
2. Connect the scanner with its USB cable and switch it on.
3. Check that Windows sees it: open Epson Scan and check that it finds the scanner.
4. To scan a print: put it face down on the glass, close the lid and scan with Epson Scan.
5. To scan film: put the film in Epson's film holder as the user's guide shows, and take the white backing out of
   the lid if it has one. Then scan with Epson Scan, or with [Timeline Negative
   Scanner](https://timelinescan.com/timeline-negative-scanner/), a free app that finds each frame and turns
   negatives into finished photographs. It works through Epson's driver. Close Epson Scan first: only one program
   can use the scanner at a time.
6. Dust removal with infrared: in Epson Scan it is called **Digital ICE**. Whether this driver lets other programs
   use it is not known. [Timeline Negative Scanner](https://timelinescan.com/timeline-negative-scanner/) tries it,
   after a one-time check. Do not use it on Kodachrome slides or on traditional black-and-white film.

## Known problems

- **Windows 11: FrontBack Scanner's Preview stops with "Access is denied".** With FrontBack Scanner for Windows on
  Windows 11, Preview stopped with the error "Access is denied". The same scanner worked in FrontBack Scanner on
  Windows 10, and in Epson Scan and in Microsoft's Windows Scan app on Windows 11. The cause is not known yet.
  On Windows 11, scan prints with Epson Scan or Windows Scan for now.
