---
maker: Epson
model: Perfection 4490 Photo
display_name: Epson Perfection 4490
key: "4490"
other_names: [GT-X750]
name_tokens: ["4490", GT-X750]
usb_ids: ["04b8:0119"]
kind: flatbed with a film unit
film: [35 mm strips, 35 mm slides, "120"]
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
  tested:
    - result: works
      what: a film preview of 35 mm colour negatives, and small test scans at 300 to 4,800 DPI in 8 and 16 bits, also through the film unit at 300, 3,200 (16-bit) and 4,800 DPI
      through: Timeline Negative Scanner 0.20.27
      driver: ICA Scanner Driver 5.8.23
      system: macOS 27.3.1, Apple silicon
      date: 2026-12
      source: a user's report
    - result: fails
      what: a film scan at 2,400 DPI with infrared dust removal, tried twice
      through: Timeline Negative Scanner 0.20.27
      driver: ICA Scanner Driver 5.8.23
      system: macOS 27.3.1, Apple silicon
      date: 2026-12
      source: a user's report
    - result: partly
      what: the app's check before infrared dust removal. A colour pass and an infrared pass at 1,200 DPI were made; the next colour pass did not start, because the film lamp was warming up
      through: Timeline Negative Scanner 0.20.28
      driver: ICA Scanner Driver 5.8.23
      system: macOS 27.3.1, Apple silicon
      date: 2026-12
      source: a user's report
windows:
  route: maker's driver
  interface: TWAIN
  needs:
    - name: Epson Scan
      page: software/epson/epson-scan.md
      version: "3.24"
      infrared: yes
      note: "Epson offers it. Version 3.24 has been seen running with this scanner on Windows 11."
  our_driver: no
  max_dpi: 4800
  tested:
    - result: fails
      what: film previews, each stopped by the app's Digital ICE question
      through: Timeline Negative Scanner 0.20.17
      driver: Epson Scan 3.24
      system: Windows 11
      date: 2026-12
      source: a user's report
sources:
  - "Epson's specifications: https://www.epson.com.au/products/scanner/perfection4490photo_specs.asp"
  - "The model list in Epson's Image Capture driver 5.8.23 (USB id, names, film units)"
  - "Epson's support pages, user guides and brochures, read on 2026-11-25 and 26 (which Epson software each model has)"
  - "Hamrick's VueScan page for this model (film and infrared)"
  - "Timeline Negative Scanner's model table"
  - "Timeline Negative Scanner's page on infrared dust removal: https://timelinescan.com/timeline-negative-scanner/digital-ice-mac/"
  - "Reports from two Timeline Negative Scanner users, one on a Mac and one on Windows, December 2026"
---

# Epson Perfection 4490 Photo

A flatbed scanner for prints and documents, with a light in the lid for film: 35 mm strips, 35 mm slides and 120
film. It has an infrared lamp for removing dust from film. In Japan it is sold as the GT-X750.

## On a Mac

One user has reported running this scanner on macOS 27.3.1, on an Apple silicon Mac with a USB cable. The film
preview found 6 frames on 35 mm colour negatives, and small test scans worked. The report holds no finished
photograph. Otherwise these steps follow Epson's documents and drivers.

1. Get the **ICA Scanner Driver** from Epson's support and downloads page for the Perfection 4490 Photo, and install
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
   The film lamp has to warm up when it has been off: Epson's driver then says "Scanner is warming up". On the one
   scanner reported it said so five times, for 6 to 35 seconds. Wait for it.
6. Dust removal with infrared: Epson's software for this model does accept infrared, at 300, 600, 1,200, 2,400 and
   4,800 DPI, but Epson's Mac drivers do not offer it to other programs. [Timeline Negative
   Scanner](https://timelinescan.com/timeline-negative-scanner/), a free app, has its own infrared pass that it
   tries on this model, after a check that can take up to ten minutes. The infrared pass does run on this scanner: a
   user's 4490 made one at 1,200 DPI. But version 0.20.28 did not get through the whole check (see Known problems):
   turn off **Remove dust with infrared** to scan with it. Nobody has reported dust removal working here yet. Do not
   use it on Kodachrome slides or on traditional black-and-white film.

## On Windows

One user has reported trying this scanner on Windows 11 (see Known problems). Otherwise these steps follow Epson's
documents and drivers.

1. Get **Epson Scan** from Epson's support and downloads page for the Perfection 4490 Photo and install it. It was
   version 3.24 on 2026-11-25. A user's report shows that version running with this scanner on Windows 11.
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

- **Mac: Timeline Negative Scanner 0.20.28 stops partway in its check for infrared dust removal**, with "could not
  start scanning (status 0x92)". The scanner is fine. Its film lamp is off during an infrared pass and has to warm up
  again before the next colour pass, and the app did not wait for it. Turn off **Remove dust with infrared** to scan.
  Its makers say this is mended for the version after 0.20.28, but no 4490 has tried it yet.
- **Mac: Timeline Negative Scanner 0.20.27 stops at once at a film scan with dust removal**, saying the scanner
  "stopped answering. Check its USB cable and power". The scanner, cable and power were fine: the app first asked for
  800 DPI, which this scanner does not offer for film, and took the refusal to mean the scanner was gone. Mended in
  version 0.20.28, which got past this on the same scanner.
- **Windows: Timeline Negative Scanner 0.20.17 stops at every Preview.** With Epson Scan 3.24 on Windows 11, Epson's
  driver did not answer the app's question about Digital ICE. Timeline Negative Scanner 0.20.20 and later go on
  scanning without that answer: the reported Preview, replayed against 0.20.20, passes, but no 4490 has confirmed it
  yet. The 4990 had the same stop: see [Epson Scan's known problems](../../software/epson/epson-scan.md#known-problems).
