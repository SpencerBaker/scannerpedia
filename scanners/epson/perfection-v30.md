---
maker: Epson
model: Perfection V30
display_name: Epson Perfection V30
key: v30
other_names: [GT-S620]
name_tokens: [V30, GT-S620]
usb_ids: ["04b8:0131"]
group: {key: v300, name: Epson Perfection V30 / V300}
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
  our_driver: no
sources:
  - "Epson's specifications for the V30 and V300: https://files.support.epson.com/htmldocs/prv30ph/prv30phug/specs_2.htm"
  - "The model list in Epson's Image Capture driver 5.8.23 (USB id, names, film units)"
  - "Timeline Negative Scanner's model table"
---

# Epson Perfection V30

A flatbed scanner for prints and documents. It has no film unit, so it cannot scan film. In Japan it is sold as the
GT-S620. It shares a USB id and Epson's driver with the Perfection V300.

## On a Mac

Nobody has reported running this scanner here yet. These steps follow Epson's documents and drivers.

1. Get the **ICA Scanner Driver** from Epson's website, and install it. It lets the Mac's own Image Capture app, and
   programs that use it, reach the scanner. Version 5.8.23 of the driver lists this scanner.
2. Connect the scanner with its USB cable and switch it on.
3. Check that the Mac sees it: open **Image Capture** (in your Applications folder) and look for the scanner in the
   list. It may be named as the Perfection V300, which shares its USB id.
4. To scan a print: put it face down on the glass, close the lid, choose the scanner in Image Capture and press
   **Scan**.

## On Windows

Nobody has reported running this scanner here yet, and we have no Epson document that says which software it needs
on Windows.

## Known problems

None reported yet.
