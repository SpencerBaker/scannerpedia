---
maker: Epson
model: Perfection V370
display_name: Epson Perfection V370
key: v370
other_names: [GT-F740]
name_tokens: [V370, GT-F740, F740]
usb_ids: ["04b8:014a"]
group: {key: v370, name: Epson Perfection V37 / V370}
kind: flatbed with a film unit
film: [35 mm strips, 35 mm slides]
film_area: {width_in: 1.3, height_in: 9.62}
infrared: no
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
      infrared: no
  our_driver: no
  max_dpi: 4800
sources:
  - "The model list in Epson's Image Capture driver 5.8.23 (USB id, names, film units)"
  - "Epson's support pages, user guides and brochures, read on 2026-11-25 and 26 (which Epson software each model has)"
  - "Hamrick's VueScan page for this model (film and infrared)"
  - "Timeline Negative Scanner's model table"
---

# Epson Perfection V370

A flatbed scanner for prints and documents, with a light in the lid for film: 35 mm strips and 35 mm slides. It has
no infrared lamp for removing dust. In Japan it is sold as the GT-F740. It shares a USB id and Epson's driver with
the Perfection V37.

## On a Mac

Nobody has reported running this scanner here yet. These steps follow Epson's documents and drivers.

1. Get the **ICA Scanner Driver** from Epson's support and downloads page for the Perfection V370, and install it.
   It lets the Mac's own Image Capture app, and programs that use it, reach the scanner. Version 5.8.23 of the
   driver lists this scanner. Epson lists that version for macOS 10.5 to 27.
2. Connect the scanner with its USB cable and switch it on.
3. Check that the Mac sees it: open **Image Capture** (in your Applications folder) and look for the scanner in the
   list. Epson gives it and its twin one name, so it may show as **V37/V370**.
4. To scan a print: put it face down on the glass, close the lid, choose the scanner in Image Capture and press
   **Scan**.
5. To scan film: put the film in Epson's film holder as the user's guide shows, and take the white backing out of
   the lid if it has one. Epson's holder takes one strip of six 35 mm frames, or four slides. Then scan with Image
   Capture, choosing the film unit, or with [Timeline Negative
   Scanner](https://timelinescan.com/timeline-negative-scanner/), a free app that finds each frame and turns
   negatives into finished photographs. Quit Image Capture first: only one program can use the scanner at a time.

## On Windows

Nobody has reported running this scanner here yet. These steps follow Epson's documents and drivers.

1. Get **Epson Scan** from Epson's support and downloads page for the Perfection V370 and install it. It was version
   3.9.2.7 on 2026-11-25.
2. Connect the scanner with its USB cable and switch it on.
3. Check that Windows sees it: open Epson Scan and check that it finds the scanner. Epson gives it and its twin one
   name, so it may show as **V37/V370**.
4. To scan a print: put it face down on the glass, close the lid and scan with Epson Scan.
5. To scan film: put the film in Epson's film holder as the user's guide shows, and take the white backing out of
   the lid if it has one. Epson's holder takes one strip of six 35 mm frames, or four slides. Then scan with Epson
   Scan, or with [Timeline Negative Scanner](https://timelinescan.com/timeline-negative-scanner/), a free app that
   finds each frame and turns negatives into finished photographs. It works through Epson's driver. Close Epson Scan
   first: only one program can use the scanner at a time.

## Known problems

None reported yet.
