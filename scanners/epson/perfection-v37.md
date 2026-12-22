---
maker: Epson
model: Perfection V37
display_name: Epson Perfection V37
key: v37
other_names: [GT-S640]
name_tokens: [V37, GT-S640]
usb_ids: ["04b8:014a"]
group: {key: v370, name: Epson Perfection V37 / V370}
kind: flatbed
film: []
infrared: no
mac:
  route: maker's driver
  interface: Image Capture
  needs:
    - name: ICA Scanner Driver
      page: software/epson/ica-scanner-driver.md
      version: "5.8.23"
      infrared: no
  our_driver: no
windows:
  route: maker's driver
  interface: TWAIN
  needs:
    - name: Epson Scan
      page: software/epson/epson-scan.md
      infrared: no
  our_driver: no
sources:
  - "The model list in Epson's Image Capture driver 5.8.23 (USB id, names, film units)"
  - "Epson's support pages, user guides and brochures, read on 2026-11-25 and 26 (which Epson software each model has)"
  - "Hamrick's VueScan page for this model (film and infrared)"
  - "Timeline Negative Scanner's model table"
---

# Epson Perfection V37

A flatbed scanner for prints and documents. It has no film unit, so it cannot scan film. In Japan it is sold as the
GT-S640. It shares a USB id and Epson's driver with the Perfection V370.

## On a Mac

Nobody has reported running this scanner here yet. These steps follow Epson's documents and drivers.

1. Get the **ICA Scanner Driver** from Epson's website, and install it. It lets the Mac's own Image Capture app, and
   programs that use it, reach the scanner. Version 5.8.23 of the driver lists this scanner.
2. Connect the scanner with its USB cable and switch it on.
3. Check that the Mac sees it: open **Image Capture** (in your Applications folder) and look for the scanner in the
   list. Epson gives it and its twin one name, so it may show as **V37/V370**.
4. To scan a print: put it face down on the glass, close the lid, choose the scanner in Image Capture and press
   **Scan**.

## On Windows

Nobody has reported running this scanner here yet. These steps follow Epson's documents and drivers.

1. Get **Epson Scan** from Epson's support and downloads page for the Perfection V37 and install it. It was version
   3.9.2.7 on 2026-11-25. The V37 uses the same driver package as the V370.
2. Connect the scanner with its USB cable and switch it on.
3. Check that Windows sees it: open Epson Scan and check that it finds the scanner. Epson gives it and its twin one
   name, so it may show as **V37/V370**.
4. To scan a print: put it face down on the glass, close the lid and scan with Epson Scan.

## Known problems

None reported yet.
