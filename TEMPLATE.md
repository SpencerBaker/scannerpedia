---
# Copy this file to scanners/<maker>/<model>.md (lowercase, hyphens for spaces), fill it in, and delete
# every line you have no fact for. Only maker, model, usb_ids, kind and sources are required.
# Each fact needs a source in "sources". schema.json has every rule; python tools/check.py checks the file.

maker: Epson                          # required: the maker, as it writes its own name
model: Perfection V000 Photo          # required: the full product name, without the maker
display_name: Epson Perfection V000   # the name a program shows, when not simply maker and model
key: v000                             # a short id for programs, lowercase; never changes once set
other_names: [GT-X000]                # other names it is sold under
name_tokens: [V000, GT-X000]          # whole words that identify it in the name a driver gives it
usb_ids: ["04b8:0000"]                # required: "vendor:product", lowercase hex; [] if not known yet
group: {key: v000, name: Epson Perfection V000 / V001}   # only for models sold under one driver and one USB id
kind: flatbed with a film unit        # required: flatbed, flatbed with a film unit, film scanner, sheet-fed,
                                      #   multifunction printer or other
film: [35 mm strips, 35 mm slides, "120", 4x5]   # [] means no film unit; leave the line out if not known
film_area: {width_in: 2.7, height_in: 9.54}      # the area the film light covers, in inches
infrared: no                          # yes if it has an infrared lamp for dust removal
optical_dpi: 4800                     # the maker's stated optical resolution

mac:
  route: maker's driver               # maker's driver, our driver, built into the system, or none known
  interface: Image Capture            # Image Capture, TWAIN, WIA, eSCL or USB
  built_in:                           # only when route is "built into the system": the system's own drivers;
                                      #   the first is the one to choose
    - name: AirScan                   # exactly the name its page gives
      page: software/apple/airscan.md # its page under software/
      note: One short sentence, if needed.
  needs:                              # the maker's software; one is enough, the first is the one to choose
    - name: ICA Scanner Driver        # exactly the name its page gives
      page: software/epson/ica-scanner-driver.md   # required: its page under software/ (none yet? add one
                                      #   from TEMPLATE_SOFTWARE.md)
      version: "0.0.0"                # the version you used, in quotes
      link: https://example.com/support-page   # the maker's page for it, for this model; https only
      infrared: no                    # yes if this software offers infrared dust removal
      note: One short sentence, if needed.
  our_driver: no                      # no, or the family name of our driver in drivers/<name>/
  max_dpi: 4800                       # the highest resolution to offer on this system
  timeouts: {cancel_seconds: 60}      # open_seconds, preview_seconds, scan_seconds, cancel_seconds
  infrared:                           # only if it has an infrared lamp
    available: no                     # yes if dust removal with infrared works on this system
    through: What does it             # Epson Scan's Digital ICE, or a named program
  message:                            # one short sentence a program may show
    text: Install the ICA Scanner Driver from the maker's page.
    link: https://example.com/support-page
  tested:                             # one line per test; without any, it reads "Not yet tested"
    - result: works                   # works, partly or fails
      what: film previews and film scans at 3,200 DPI   # what you tried, in a few words
      through: Program name 1.0       # the program and its version
      driver: ICA Scanner Driver 0.0.0                 # the maker's software and its version
      system: macOS 26.4, Apple silicon                # the system and its version
      date: 2026-01-31                # a full day (YYYY-MM-DD), or YYYY-MM when only the month is known
      source: contributor             # contributor, or the pull request link; never a person's name

windows:
  route: maker's driver
  interface: TWAIN
  needs:
    - name: Epson Scan
      page: software/epson/epson-scan.md
      made_for: older Windows         # only when the maker does not offer it for the current versions
      link: https://example.com/support-page
  our_driver: no

sources:                              # required: where each fact came from; links to the maker's pages
  - "The maker's specifications: https://example.com/specs"
  - The scanner itself, on a Mac and on Windows
---

# Maker Model

One or two sentences: what kind of scanner it is, what film it takes, and whether it needs the maker's software.

## On a Mac

1. Where to get the maker's software, with a link, and which one to install.
2. How to check the Mac sees the scanner.
3. How to scan a print.
4. How to scan film, if it can.
5. What dust removal with infrared needs, if it has an infrared lamp.

## On Windows

1. The same steps for Windows.

## Known problems

- One short paragraph per problem: what happens, and what to do about it. When the problem is on the software's page,
  say only what happens, in one sentence, and what is particular to this model, and link to that page's "Known
  problems".
