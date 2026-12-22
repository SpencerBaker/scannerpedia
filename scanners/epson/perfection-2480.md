---
maker: Epson
model: Perfection 2480
display_name: Epson Perfection 2480
key: "2480"
other_names: [GT-F500]
name_tokens: ["2480", GT-F500, F500]
usb_ids: ["04b8:0121"]
group: {key: "2480", name: Epson Perfection 2480 / 2580}
kind: flatbed with a film unit
film: [35 mm strips, 35 mm slides]
infrared: no
optical_dpi: 2400
mac:
  route: maker's driver
  interface: Image Capture
  needs:
    - name: ICA Scanner Driver
      page: software/epson/ica-scanner-driver.md
      version: "5.8.23"
      infrared: no
  our_driver: no
  max_dpi: 2400
windows:
  route: maker's driver
  interface: TWAIN
  needs:
    - name: Epson Scan
      page: software/epson/epson-scan.md
      made_for: older Windows
      infrared: no
      note: "Epson offers none for Windows 10 or 11."
  our_driver: no
  max_dpi: 2400
sources:
  - "Epson's specifications: https://support2.epson.net/manuals/english/scanner/perfection2480p2580p/REF_G/SPEC_3.HTM"
  - "The model list in Epson's Image Capture driver 5.8.23 (USB id, names, film units)"
  - "Epson's support pages, user guides and brochures, read on 2026-11-25 and 26 (which Epson software each model has)"
  - "Hamrick's VueScan page for this model (film and infrared)"
  - "Timeline Negative Scanner's model table"
---

# Epson Perfection 2480

A flatbed scanner for prints and documents, with a film unit for 35 mm strips and 35 mm slides. It has no infrared
lamp for removing dust. In Japan it is sold as the GT-F500. It shares a USB id and Epson's driver with the
Perfection 2580.

## On a Mac

Nobody has reported running this scanner here yet. These steps follow Epson's documents and drivers.

1. Get the **ICA Scanner Driver** from Epson's website, and install it. It lets the Mac's own Image Capture app, and
   programs that use it, reach the scanner. Version 5.8.23 of the driver lists this scanner.
2. Connect the scanner with its USB cable and switch it on.
3. Check that the Mac sees it: open **Image Capture** (in your Applications folder) and look for the scanner in the
   list. It may be named as the Perfection 2580, which shares its USB id.
4. To scan a print: put it face down on the glass, close the lid, choose the scanner in Image Capture and press
   **Scan**.
5. To scan film: put the film in Epson's film holder as the user's guide shows, and take the white backing out of
   the lid if it has one. Then scan with Image Capture, choosing the film unit, or with [Timeline Negative
   Scanner](https://timelinescan.com/timeline-negative-scanner/), a free app that finds each frame and turns
   negatives into finished photographs. Quit Image Capture first: only one program can use the scanner at a time.

## On Windows

Nobody has reported running this scanner here yet. These steps follow Epson's documents and drivers.

1. Epson offers **Epson Scan** for this scanner for older versions of Windows only, and none for Windows 10 or 11.
   On an older Windows, get it from Epson's support and downloads page for the Perfection 2480 and install it.
2. Connect the scanner with its USB cable and switch it on.
3. Check that Windows sees it: open Epson Scan and check that it finds the scanner. It may be named as the
   Perfection 2580, which shares its USB id.
4. To scan a print: put it face down on the glass, close the lid and scan with Epson Scan.
5. To scan film: put the film in Epson's film holder as the user's guide shows, and take the white backing out of
   the lid if it has one. Then scan with Epson Scan.

## Known problems

- **Windows 10 and 11: Epson offers no driver.** Scan with other scanning software, such as VueScan or SilverFast,
  or use a Mac. The same is true of other older Epson scanners: see
  [Epson Scan's known problems](../../software/epson/epson-scan.md#known-problems).
