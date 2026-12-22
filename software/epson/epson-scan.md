---
maker: Epson
name: Epson Scan
windows:
  interface: TWAIN
sources:
  - "Epson's support pages, user guides and brochures, read on 2026-11-25 and 26 (which Epson software each model has)"
  - "Epson's support page and downloads: https://epson.com/Support/Scanners/Perfection-Series/Epson-Perfection-V600-Photo/s/SPT_B11B198011"
  - "Epson's guide to Digital ICE on the V600: https://support2.epson.net/manuals/english/scanner/perfectionv600p/guide/html/projs_3.htm"
  - "Epson's guide, Digital ICE: https://support2.epson.net/manuals/english/scanner/perfection4990/ref_g/SET_1.HTM"
  - "A Timeline Negative Scanner user's report, December 2026"
  - "A scanner report from a Timeline Negative Scanner user, December 2026 (Windows 11)"
---

# Epson Scan

## What it is

Epson's scanning program for Windows. Other programs reach the scanner through its TWAIN driver. It comes from
Epson's support and downloads page for each model.

On scanners with an infrared lamp it can remove dust from film, which it calls **Digital ICE**
([Epson's guide for the V600](https://support2.epson.net/manuals/english/scanner/perfectionv600p/guide/html/projs_3.htm)).

For the V600, V800 and V850 Pro, Epson also offers [Epson Scan 2](epson-scan-2.md). Install one or the other, not
both. Epson Scan is the one with Digital ICE.

For some older scanners Epson offers it for older versions of Windows only: see Known problems.

## Known problems

- **Windows 11: the driver does not answer a question about Digital ICE.** The driver gave no answer when another
  program asked whether it has a Digital ICE switch. Seen on Windows 11 with Epson Scan 3.24 on the
  [Perfection 4490 Photo](../../scanners/epson/perfection-4490-photo.md) and with Epson Scan 3.04 on the
  [Perfection 4990](../../scanners/epson/perfection-4990.md). Timeline Negative Scanner asks the driver about that
  switch before every scan, so versions before 0.20.20 stopped every Preview. On the 4490, with 0.20.17, each Preview
  stopped with the message that the Epson driver did not report Digital ICE capability operations, even with dust
  removal off. Timeline Negative Scanner 0.20.20 and later go on scanning without the answer. In December 2026 the
  version on the app's download page for Windows was still 0.20.17.
- **Windows 10 and 11: Epson offers no driver for some older scanners.** Epson offers Epson Scan for these models for
  older versions of Windows only, and none for Windows 10 or 11: Perfection
  [2400](../../scanners/epson/perfection-2400.md), [2450](../../scanners/epson/perfection-2450.md),
  [2480](../../scanners/epson/perfection-2480.md), [2580](../../scanners/epson/perfection-2580.md),
  [3170 Photo](../../scanners/epson/perfection-3170-photo.md), [3200](../../scanners/epson/perfection-3200.md),
  [4180](../../scanners/epson/perfection-4180.md), [4870](../../scanners/epson/perfection-4870.md) and
  [4990](../../scanners/epson/perfection-4990.md). Scan with other scanning software, or use a Mac. Version 3.04 has been
  seen to run on Windows 11 with a 4990.

## Scanners that use it

<!-- scanners:start -->

On Windows:

- [Epson Expression 10000XL](../../scanners/epson/expression-10000xl.md)
- [Epson Expression 11000XL](../../scanners/epson/expression-11000xl.md)
- [Epson Perfection 2400](../../scanners/epson/perfection-2400.md)
- [Epson Perfection 2450](../../scanners/epson/perfection-2450.md)
- [Epson Perfection 2480](../../scanners/epson/perfection-2480.md)
- [Epson Perfection 2580](../../scanners/epson/perfection-2580.md)
- [Epson Perfection 3170 Photo](../../scanners/epson/perfection-3170-photo.md)
- [Epson Perfection 3200](../../scanners/epson/perfection-3200.md)
- [Epson Perfection 3490](../../scanners/epson/perfection-3490.md)
- [Epson Perfection 3590](../../scanners/epson/perfection-3590.md)
- [Epson Perfection 4180](../../scanners/epson/perfection-4180.md)
- [Epson Perfection 4490 Photo](../../scanners/epson/perfection-4490-photo.md)
- [Epson Perfection 4870](../../scanners/epson/perfection-4870.md)
- [Epson Perfection 4990](../../scanners/epson/perfection-4990.md)
- [Epson Perfection V10](../../scanners/epson/perfection-v10.md)
- [Epson Perfection V100 Photo](../../scanners/epson/perfection-v100-photo.md)
- [Epson Perfection V200](../../scanners/epson/perfection-v200.md)
- [Epson Perfection V33](../../scanners/epson/perfection-v33.md)
- [Epson Perfection V330](../../scanners/epson/perfection-v330.md)
- [Epson Perfection V37](../../scanners/epson/perfection-v37.md)
- [Epson Perfection V370](../../scanners/epson/perfection-v370.md)
- [Epson Perfection V500 Photo](../../scanners/epson/perfection-v500-photo.md)
- [Epson Perfection V550 Photo](../../scanners/epson/perfection-v550-photo.md)
- [Epson Perfection V600 Photo](../../scanners/epson/perfection-v600-photo.md)
- [Epson Perfection V700 Photo](../../scanners/epson/perfection-v700-photo.md)
- [Epson Perfection V750 Pro](../../scanners/epson/perfection-v750-pro.md)
- [Epson Perfection V800](../../scanners/epson/perfection-v800.md)
- [Epson Perfection V850 Pro](../../scanners/epson/perfection-v850-pro.md)

<!-- scanners:end -->
