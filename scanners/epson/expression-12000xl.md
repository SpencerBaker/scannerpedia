---
maker: Epson
model: Expression 12000XL
display_name: Epson Expression 12000XL
key: "12000xl"
name_tokens: ["12000XL", DS-G20000]
usb_ids: []
kind: flatbed with a film unit
film: [35 mm strips, 35 mm slides, "120", 4x5]
film_area: {width_in: 12.2, height_in: 16.5}
infrared: no
optical_dpi: 2400
mac:
  route: maker's driver
  interface: Image Capture
  needs:
    - name: Epson Scan 2
      page: software/epson/epson-scan-2.md
      infrared: no
      note: "Installs the Image Capture driver for this scanner."
  our_driver: no
  max_dpi: 2400
windows:
  route: maker's driver
  interface: TWAIN
  needs:
    - name: Epson Scan 2
      page: software/epson/epson-scan-2.md
      infrared: no
  our_driver: no
  max_dpi: 2400
sources:
  - "Epson's support pages, user guides and brochures, read on 2026-11-25 and 26 (which Epson software each model has)"
  - "Hamrick's VueScan page for this model (film and infrared)"
  - "Timeline Negative Scanner's model table"
---

# Epson Expression 12000XL

A large flatbed scanner for prints and documents. With its film unit it scans 35 mm strips, 35 mm slides, 120 film
and 4x5 sheets, over an area of 12.2 x 16.5 inches. It has no infrared lamp for removing dust.

## On a Mac

Nobody has reported running this scanner here yet. These steps follow Epson's documents and drivers.

1. Get **Epson Scan 2** from Epson's support and downloads page for the Expression 12000XL, and install it. It also
   installs the driver that lets the Mac's own Image Capture app reach the scanner.
2. Connect the scanner with its USB cable and switch it on.
3. Check that the Mac sees it: open **Image Capture** (in your Applications folder) and look for the scanner in the
   list.
4. To scan a print: put it face down on the glass, close the lid, choose the scanner in Image Capture and press
   **Scan**.
5. To scan film: fit Epson's film unit, put the film in Epson's film holder as the user's guide shows, and take the
   white backing out of the lid if it has one. Epson's holders take 48 frames of 35 mm strips, 30 slides, six 120
   strips or eight 4x5 sheets. Then scan with Image Capture, choosing the film unit, or with [Timeline Negative
   Scanner](https://timelinescan.com/timeline-negative-scanner/), a free app that finds each frame and turns
   negatives into finished photographs. Quit Image Capture first: only one program can use the scanner at a time.

## On Windows

Nobody has reported running this scanner here yet. These steps follow Epson's documents and drivers.

1. Get **Epson Scan 2** from Epson's support and downloads page for the Expression 12000XL and install it. It was a
   6.7.8 release on 2026-11-25.
2. Connect the scanner with its USB cable and switch it on.
3. Check that Windows sees it: open Epson Scan 2 and check that it finds the scanner.
4. To scan a print: put it face down on the glass, close the lid and scan with Epson Scan 2.
5. To scan film: fit Epson's film unit, put the film in Epson's film holder as the user's guide shows, and take the
   white backing out of the lid if it has one. Epson's holders take 48 frames of 35 mm strips, 30 slides, six 120
   strips or eight 4x5 sheets. Then scan with Epson Scan 2, or with [Timeline Negative
   Scanner](https://timelinescan.com/timeline-negative-scanner/), a free app that finds each frame and turns
   negatives into finished photographs. It works through Epson's driver. Close Epson Scan 2 first: only one program
   can use the scanner at a time.

## Known problems

None reported yet.
