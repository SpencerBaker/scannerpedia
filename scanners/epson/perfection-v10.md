---
maker: Epson
model: Perfection V10
display_name: Epson Perfection V10
key: v10
other_names: [GT-S600]
name_tokens: [V10, GT-S600]
usb_ids: ["04b8:012d"]
group: {key: v100, name: Epson Perfection V10 / V100}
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
      note: "Epson offers it; whether it still installs on Windows 11 is not confirmed."
  our_driver: no
sources:
  - "Epson's guide to the V10 (film is for the V100 Photo only): https://support.epson-europe.com/onlineguides/en/perfv10/html/specs_2.htm"
  - "The model list in Epson's Image Capture driver 5.8.23 (USB id, names, film units)"
  - "Epson's support pages, user guides and brochures, read on 2026-11-25 and 26 (which Epson software each model has)"
  - "Timeline Negative Scanner's model table"
---

# Epson Perfection V10

A flatbed scanner for prints and documents. It has no film unit, so it cannot scan film. In Japan it is sold as the
GT-S600. It shares a USB id and Epson's driver with the Perfection V100.

## On a Mac

Nobody has reported running this scanner here yet. These steps follow Epson's documents and drivers.

1. Get the **ICA Scanner Driver** from Epson's website, and install it. It lets the Mac's own Image Capture app, and
   programs that use it, reach the scanner. Version 5.8.23 of the driver lists this scanner.
2. Connect the scanner with its USB cable and switch it on.
3. Check that the Mac sees it: open **Image Capture** (in your Applications folder) and look for the scanner in the
   list. It may be named as the Perfection V100, which shares its USB id.
4. To scan a print: put it face down on the glass, close the lid, choose the scanner in Image Capture and press
   **Scan**.

## On Windows

Nobody has reported running this scanner here yet. These steps follow Epson's documents and drivers.

1. Get **Epson Scan** from Epson's support and downloads page for the Perfection V10 and install it. Whether it
   still installs on Windows 11 is not confirmed.
2. Connect the scanner with its USB cable and switch it on.
3. Check that Windows sees it: open Epson Scan and check that it finds the scanner. It may be named as the
   Perfection V100, which shares its USB id.
4. To scan a print: put it face down on the glass, close the lid and scan with Epson Scan.

## Known problems

None reported yet.
