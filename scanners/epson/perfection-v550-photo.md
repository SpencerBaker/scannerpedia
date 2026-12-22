---
maker: Epson
model: Perfection V550 Photo
display_name: Epson Perfection V550
key: v550
name_tokens: [V550]
usb_ids: ["04b8:013b"]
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
  our_driver: no
  max_dpi: 6400
sources:
  - "Epson's specifications: https://epson.com.au/products/scanner/PerfectionV550Photo_specs.asp"
  - "The model list in Epson's Image Capture driver 5.8.23 (USB id, names, film units)"
  - "Epson's support pages, user guides and brochures, read on 2026-11-25 and 26 (which Epson software each model has)"
  - "Hamrick's VueScan page for this model (film and infrared)"
  - "Timeline Negative Scanner's model table"
  - "Timeline Negative Scanner's page on infrared dust removal: https://timelinescan.com/timeline-negative-scanner/digital-ice-mac/"
---

# Epson Perfection V550 Photo

A flatbed scanner for prints and documents, with a light in the lid for film: 35 mm strips, 35 mm slides and 120
film. It has an infrared lamp for removing dust from film.

## On a Mac

Nobody has reported running this scanner here yet. These steps follow Epson's documents and drivers.

1. Get the **ICA Scanner Driver** from Epson's support and downloads page for the Perfection V550 Photo, and install
   it. It lets the Mac's own Image Capture app, and programs that use it, reach the scanner. Version 5.8.23 of the
   driver lists this scanner. Epson lists that version for macOS 10.5 to 27.
2. Connect the scanner with its USB cable and switch it on.
3. Check that the Mac sees it: open **Image Capture** (in your Applications folder) and look for the scanner in the
   list.
4. To scan a print: put it face down on the glass, close the lid, choose the scanner in Image Capture and press
   **Scan**.
5. To scan film: put the film in Epson's film holder as the user's guide shows, and take the white backing out of
   the lid if it has one. Epson's holders take two strips of six 35 mm frames, four slides, or one 120 strip. Then
   scan with Image Capture, choosing the film unit, or with [Timeline Negative
   Scanner](https://timelinescan.com/timeline-negative-scanner/), a free app that finds each frame and turns
   negatives into finished photographs. Quit Image Capture first: only one program can use the scanner at a time.
6. Dust removal with infrared: Epson's Mac drivers do not offer it to other programs. [Timeline Negative
   Scanner](https://timelinescan.com/timeline-negative-scanner/), a free app, has its own infrared pass that it
   tries on this model. It runs a check of about four minutes before the first scan with dust removal, and leaves
   dust removal off if the check fails. Nobody has reported that check here yet. Do not use it on Kodachrome slides
   or on traditional black-and-white film.

## On Windows

Nobody has reported running this scanner here yet. These steps follow Epson's documents and drivers.

1. Get **Epson Scan** from Epson's support and downloads page for the Perfection V550 Photo and install it. It was
   version 3.9.2.4 on 2026-11-25.
2. Connect the scanner with its USB cable and switch it on.
3. Check that Windows sees it: open Epson Scan and check that it finds the scanner.
4. To scan a print: put it face down on the glass, close the lid and scan with Epson Scan.
5. To scan film: put the film in Epson's film holder as the user's guide shows, and take the white backing out of
   the lid if it has one. Epson's holders take two strips of six 35 mm frames, four slides, or one 120 strip. Then
   scan with Epson Scan, or with [Timeline Negative Scanner](https://timelinescan.com/timeline-negative-scanner/), a
   free app that finds each frame and turns negatives into finished photographs. It works through Epson's driver.
   Close Epson Scan first: only one program can use the scanner at a time.
6. Dust removal with infrared: in Epson Scan it is called **Digital ICE**. [Timeline Negative
   Scanner](https://timelinescan.com/timeline-negative-scanner/) can use it through Epson Scan's driver, after a
   one-time check that nobody has reported here yet. Do not use it on Kodachrome slides or on traditional
   black-and-white film.

## Known problems

None reported yet.
