---
maker: Canon
model: CanoScan LiDE 400
display_name: Canon CanoScan LiDE 400
key: lide-400
name_tokens: [LiDE 400]
usb_ids: ["04a9:1912"]
kind: flatbed
film: []
infrared: no
optical_dpi: 4800
mac:
  route: built into the system
  interface: Image Capture
  needs:
    - name: IJ Scan Utility Lite
      page: software/canon/ij-scan-utility-lite.md
      link: https://ij.manual.canon/ij/webmanual/WebPortal/PTL/ptl-setup.html?lng=en&type=setup&mdl=LiDE+400&area=us&os=m
      note: Canon's scanning program for the Mac. Canon's guide says other programs scan with it through AirPrint, which is built into macOS.
  our_driver: no
windows:
  route: maker's driver
  interface: TWAIN
  needs:
    - name: ScanGear
      page: software/canon/scangear.md
      link: https://ij.manual.canon/ij/webmanual/WebPortal/PTL/ptl-setup.html?lng=en&type=setup&mdl=LiDE+400&area=us&os=m
      note: Canon's TWAIN driver, used by Canon's IJ Scan Utility. Canon's WIA driver, used by other programs, stops at 600 DPI.
  our_driver: no
  max_dpi: 4800
  tested:
    - result: partly
      what: scans through Canon's WIA driver, at no more than 600 DPI
      through: FrontBack Scanner for Windows (version not known)
      system: Windows (version not known)
      date: 2026-12
      source: a user's report
sources:
  - "Canon's specifications in its online manual: https://ij.manual.canon/ij/webmanual/ScanUtility/All/LiDE%20400/1.0/EN/SU/su-020.html"
  - "Canon's manual, scanning with the WIA driver (50 to 600 DPI): https://ij.manual.canon/ij/webmanual/ScanUtility/W/LiDE%20400/1.1/EN/SU/su-401.html"
  - "Canon's online manual for the LiDE 400 (IJ Scan Utility on Windows, IJ Scan Utility Lite on a Mac): https://ij.manual.canon/ij/webmanual/Manual/All/LiDE%20400/EN/CNT/Top.html"
  - "Canon's guide to IJ Scan Utility Lite, scanning through AirPrint on a Mac: https://ij.manual.canon/ij/webmanual/ScanUtilityLite/M/3.3/EN/SUL/sul-602.html"
  - "Canon's setup page for the LiDE 400: https://ij.manual.canon/ij/webmanual/WebPortal/PTL/ptl-setup.html?lng=en&type=setup&mdl=LiDE+400&area=us&os=m"
  - "The USB id list at linux-usb.org (usb.ids, version 2026.11.25): http://www.linux-usb.org/usb.ids"
  - "A FrontBack Scanner user's report, December 2026"
---

# Canon CanoScan LiDE 400

A slim flatbed scanner for prints and documents, powered through its USB cable. It has no film unit. Canon
states its optical resolution as 4,800 DPI.

## On a Mac

Nobody has reported running this scanner here yet. These steps follow Canon's documents.

1. Canon's scanning program for the Mac is **IJ Scan Utility Lite**. Get it from
   [Canon's setup page for the LiDE 400](https://ij.manual.canon/ij/webmanual/WebPortal/PTL/ptl-setup.html?lng=en&type=setup&mdl=LiDE+400&area=us&os=m):
   press **Download** and follow the steps.
2. Connect the scanner with the USB cable that came with it. Canon says it works best in a USB 3.0 port or
   faster. It has no power cord: the cable powers it.
3. Programs other than Canon's reach the scanner through AirPrint, which is built into macOS. Canon's guide
   says a program must support AirPrint to scan with it. Check that the Mac sees it: open **Image Capture**
   (in your Applications folder) and look for the scanner in the list.
4. To scan a print: put it face down on the glass, close the lid and scan with IJ Scan Utility Lite or Image
   Capture.
5. Canon says scans on a Mac come out at 8 bits per colour. 16 bits per colour needs Canon's TWAIN driver on
   Windows.

## On Windows

One user has reported scanning with this scanner on Windows (see Known problems). Otherwise these steps follow
Canon's documents.

1. Go to [Canon's setup page for the LiDE 400](https://ij.manual.canon/ij/webmanual/WebPortal/PTL/ptl-setup.html?lng=en&type=setup&mdl=LiDE+400&area=us&os=m),
   choose **Windows** and install Canon's software: **IJ Scan Utility**, its scanning program, and
   **ScanGear**, its scanner driver (TWAIN).
2. Connect the scanner with the USB cable that came with it.
3. To scan a print: put it face down on the glass, close the lid and scan with IJ Scan Utility, or from another
   program through ScanGear.
4. For more than 600 DPI, scan through ScanGear. Canon's other driver, the WIA driver that Windows' own scanning
   programs use, accepts 50 to 600 DPI only. ScanGear offers up to 19,200 DPI, but anything above 4,800 DPI is
   made up by the driver, not seen by the scanner.

## Known problems

- **Windows: no more than 600 DPI in some programs.** Programs that scan through Windows' own scanner interface
  (WIA), such as Windows Fax and Scan, Paint and FrontBack Scanner for Windows, can ask for 600 DPI at most:
  Canon's WIA driver accepts 50 to 600 DPI. For more, scan with IJ Scan Utility or another program that uses
  ScanGear. FrontBack Scanner for Windows cannot use TWAIN drivers yet. Whether other programs get more than
  600 DPI through ScanGear has not been reported here.
