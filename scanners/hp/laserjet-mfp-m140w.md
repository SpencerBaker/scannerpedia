---
maker: HP
model: LaserJet MFP M140w
display_name: HP LaserJet MFP M140w
key: m140w
name_tokens: [M140w, M139-M142, M139M142]
usb_ids: []
kind: multifunction printer
film: []
optical_dpi: 600
mac:
  needs:
    - name: HP Smart
      page: software/hp/hp-smart.md
      link: https://www.hp.com/support/ljM139MFP
      note: HP's app for printing and scanning, for macOS 10.14 and later, also in the Mac App Store.
    - name: HP Easy Scan
      page: software/hp/hp-easy-scan.md
      link: https://www.hp.com/support/ljM139MFP
  our_driver: no
windows:
  route: built into the system
  interface: WIA
  built_in:
    - name: eSCL driver
      page: software/microsoft/escl-driver.md
      note: In one user's report, 600 DPI colour scans worked through it.
    - name: WSD Scan Device
      page: software/microsoft/wsd-scan-device.md
      note: In one user's report, it offered 75, 150 and 300 DPI only.
  our_driver: no
  max_dpi: 600
  tested:
    - result: partly
      what: scans over Wi-Fi through Windows' WSD Scan Device driver, at 75, 150 and 300 DPI only
      through: FrontBack Scanner for Windows
      system: Windows 11
      date: 2026-12
      source: a user's report
    - result: fails
      what: scans over USB through HP's drivers (WIA and TWAIN), which reported the scanner offline
      through: FrontBack Scanner for Windows
      driver: HP's full software (version not known)
      system: Windows 11
      date: 2026-12
      source: a user's report
    - result: works
      what: 600 DPI colour scans through Windows' own eSCL driver, after the printer was removed and added again
      through: FrontBack Scanner for Windows
      system: Windows 11
      date: 2026-12
      source: a user's report
sources:
  - "HP's specifications: https://hp.com/ie-en/products/printers/product-details/product-specifications/34443704"
  - "HP's user guide for the M139-M142 series: https://h10032.www1.hp.com/ctg/Manual/c07833315.pdf"
  - "HP's support page for the M139-M142 series: https://www.hp.com/support/ljM139MFP"
  - "A FrontBack Scanner user's report, December 2026"
---

# HP LaserJet MFP M140w

A black-and-white laser printer with a flatbed scanner for prints and documents, connected by USB or Wi-Fi. It
has no film unit. HP states its optical resolution as 600 DPI. HP documents it with its M139, M141 and M142
siblings.

## On a Mac

Nobody has reported running this scanner on a Mac yet. These steps follow HP's user guide.

1. HP's guide names two HP programs for scanning on a Mac: **HP Smart** (macOS 10.14 and later), and
   **HP Easy Scan**. Get HP Smart from the Mac App Store or from
   [HP's support page for the M139-M142 series](https://www.hp.com/support/ljM139MFP), and set the printer up
   with it.
2. To add the printer to the Mac: open **Printers & Scanners** in System Settings, click **+**, choose the
   printer and click **Add**.
3. To scan a print: lift the lid, put the print face down on the glass, lined up with the marks along its
   edge, close the lid and scan with HP Smart, or open **HP Easy Scan** from your Applications folder and follow
   its steps.

Whether macOS's own scanner driver reaches this printer has not been reported here.

## On Windows

These steps follow one user's report on Windows 11.

1. Windows has its own driver for this printer's scanner (eSCL). On the reported computer, programs that use
   Windows' scanner interface (WIA) got 200, 300 and 600 DPI through it. HP's own app for Windows 10 and later is
   **HP Smart**.
2. If a scanning program offers no more than 300 DPI, Windows is using its older network scanning driver
   (**WSD Scan Device**). Remove the printer in Windows Settings, under **Printers & scanners**, and add it again.
   On the reported computer, Windows then listed the scanner as **HP HP LaserJet MFP M139-M142**, with 200, 300
   and 600 DPI.
3. To scan a print: lift the lid, put the print face down on the glass, close the lid and scan with HP Smart or
   another scanning program.

## Known problems

- **Windows: only up to 300 DPI over Wi-Fi.** With the printer on Wi-Fi, Windows used its **WSD Scan Device**
  driver, which offered 75, 150 and 300 DPI only, though the printer itself lists 200, 300 and 600 DPI. Device
  Manager offered no HP driver for that scanner. Removing the printer in Windows Settings and adding it again
  made Windows use its own eSCL driver, and 600 DPI colour scans then worked.
- **Windows: over USB, HP's driver says the scanner is offline.** With the USB cable in, Windows added a second
  scanner, **HP LJ M139M142 (USB)**, run by HP's driver. It reported the scanner offline at every try, and HP's
  TWAIN driver could not connect to it either. Scanning over USB never worked on that computer, and the cause is
  not known. Removing the printer and adding it again, as above, gave a scanner that works; whether that one
  runs over USB or Wi-Fi is not known.
