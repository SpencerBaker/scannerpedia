---
maker: Epson
model: Perfection 1200
display_name: Epson Perfection 1200
key: "1200"
other_names: [GT-7600]
name_tokens: ["1200", "1200U", "1200S", GT-7600]
usb_ids: ["04b8:0104"]
kind: flatbed with a film unit
film: [35 mm strips, 35 mm slides]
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
  - "The model list in Epson's Image Capture driver 5.8.23 (USB id, names, film units)"
  - "Timeline Negative Scanner's model table"
---

# Epson Perfection 1200

An older flatbed scanner for prints and documents. With a film unit it scans 35 mm strips and 35 mm slides; the unit
is built in on the Photo versions and an option on others. It has no infrared lamp for removing dust. In Japan it is
sold as the GT-7600.

## On a Mac

Nobody has reported running this scanner here yet. These steps follow Epson's documents and drivers.

1. Get the **ICA Scanner Driver** from Epson's website, and install it. It lets the Mac's own Image Capture app, and
   programs that use it, reach the scanner. Version 5.8.23 of the driver lists this scanner.
2. Connect the scanner with its USB cable and switch it on.
3. Check that the Mac sees it: open **Image Capture** (in your Applications folder) and look for the scanner in the
   list.
4. To scan a print: put it face down on the glass, close the lid, choose the scanner in Image Capture and press
   **Scan**.
5. To scan film (the film unit must be built in or fitted): put the film in Epson's film holder as the user's guide
   shows, and take the white backing out of the lid if it has one. Then scan with Image Capture, choosing the film
   unit, or with [Timeline Negative Scanner](https://timelinescan.com/timeline-negative-scanner/), a free app that
   finds each frame and turns negatives into finished photographs. Quit Image Capture first: only one program can
   use the scanner at a time.

## On Windows

Nobody has reported running this scanner here yet, and we have no Epson document that says which software it needs
on Windows.

## Known problems

None reported yet.
