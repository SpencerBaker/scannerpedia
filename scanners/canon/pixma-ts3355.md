---
maker: Canon
model: PIXMA TS3355
display_name: Canon PIXMA TS3355
key: ts3355
name_tokens: [TS3355, TS3300 series]
usb_ids: []
kind: multifunction printer
film: []
optical_dpi: 600
mac:
  route: built into the system
  interface: Image Capture
  built_in:
    - name: AirScan
      page: software/apple/airscan.md
      note: It served this printer in one user's report.
  needs:
    - name: IJ Scan Utility Lite
      page: software/canon/ij-scan-utility-lite.md
      link: https://www.canon-europe.com/support/consumer/products/printers/pixma/ts-series/pixma-ts3355.html
      note: Canon's scanning program for the Mac. Other programs reach the scanner through macOS's own driver.
  our_driver: no
windows:
  route: maker's driver
  interface: TWAIN
  needs:
    - name: MP Drivers
      page: software/canon/mp-drivers.md
      link: https://www.canon-europe.com/support/consumer/products/printers/pixma/ts-series/pixma-ts3355.html
      note: Canon's driver package. Its scanner drivers are ScanGear (TWAIN) and a WIA driver; IJ Scan Utility is its scanning program.
  our_driver: no
sources:
  - "Canon's online manual for the TS3300 series, which names the TS3355: https://ij.manual.canon/ij/webmanual/Manual/All/TS3300%20series/EN/CNT/Top.html"
  - "Canon's specifications in that manual: https://ij.manual.canon/ij/webmanual/Manual/All/TS3300%20series/EN/UG/ug-187.html"
  - "Canon's manual, scanning with the WIA driver: https://ij.manual.canon/ij/webmanual/ScanUtility/W/TS3300%20series/1.1/EN/SU/su-401.html"
  - "Canon's manual contents (IJ Scan Utility and ScanGear on Windows, IJ Scan Utility Lite on a Mac): https://ij.manual.canon/ij/webmanual/Manual/All/TS3300%20series/EN/CNT/cnt_sitemap.html"
  - "Canon's support and downloads page for the TS3355: https://www.canon-europe.com/support/consumer/products/printers/pixma/ts-series/pixma-ts3355.html"
  - "A FrontBack Scanner user's report, November 2026"
  - "FrontBack Scanner for Mac 1.7.2's release notes (the message for a scanner in use)"
---

# Canon PIXMA TS3355

An inkjet printer with a flatbed scanner for prints and documents, connected by USB or Wi-Fi. It has no film
unit. Canon states its optical resolution as 600 by 1,200 DPI. Canon's manual for the TS3300 series covers it.

## On a Mac

These steps follow Canon's documents and one user's report.

1. In one user's report, macOS's own scanner driver, AirScan, served this printer, so programs that use Image
   Capture can reach it.
2. Canon's scanning program for the Mac is **IJ Scan Utility Lite**, if you want it. Get it from
   [Canon's support page for the TS3355](https://www.canon-europe.com/support/consumer/products/printers/pixma/ts-series/pixma-ts3355.html).
3. Connect the printer to the Mac with a USB cable, or put both on the same Wi-Fi network.
4. Check that the Mac sees it: open **Image Capture** (in your Applications folder) and look for the printer in
   the list.
5. To scan a print: lift the lid, put the print face down on the glass, close the lid and scan with Image
   Capture, IJ Scan Utility Lite or another program that uses Image Capture.
6. Use one scanning program at a time: see Known problems.

## On Windows

Nobody has reported running this scanner here yet. These steps follow Canon's documents.

1. From [Canon's support page for the TS3355](https://www.canon-europe.com/support/consumer/products/printers/pixma/ts-series/pixma-ts3355.html),
   install Canon's **MP Drivers** and **IJ Scan Utility**. The drivers hold ScanGear, Canon's TWAIN driver, and
   a WIA driver for Windows' own scanning programs.
2. Connect the printer with a USB cable, or over Wi-Fi.
3. To scan a print: lift the lid, put the print face down on the glass, close the lid and scan with IJ Scan
   Utility, or from another program through ScanGear (TWAIN) or WIA.
4. Through the WIA driver, Canon's manual says you can choose 50 to 600 DPI over USB, and only 150, 300 or
   600 DPI over a network. Over a network WIA also cannot set brightness or contrast, or preview.

## Known problems

- **Mac: the scanner is in use by another app.** While Image Capture and Canon's own scanning app were open,
  macOS's AirScan driver refused every other program. Its log said "Too Many Clients" (Image Capture error -47),
  and a program may show this as "com.apple.imagecapture error 4294967249". Quit Image Capture and Canon's app,
  then scan again. FrontBack Scanner for Mac 1.7.2 and later says this in plain words, names the scanning apps
  that are open, and has a **Try Again** button.
