---
# Copy this file to software/<maker>/<name>.md (lowercase, hyphens for spaces), fill it in, and delete every
# line you have no fact for. Only maker, name, sources and one of mac and windows are required.
# One page for each driver or scanning program that is not ours. What is true of one scanner only goes on that
# scanner's page: its version, and the maker's page for that model.
# Each fact needs a source in "sources". software.schema.json has every rule; python tools/check.py checks the file.

maker: Epson                          # required: who makes the software, as it writes its own name
name: Epson Scan 0                    # required: the software's name, as its maker writes it
other_names: [Another Name]           # other ways the same software is named
built_in: yes                         # only when it is part of the system and there is nothing to install

mac:                                  # a block means the software exists for that system; mac: {} is enough
  interface: Image Capture            # how another program reaches a scanner through it: Image Capture, TWAIN,
                                      #   WIA, eSCL or USB
  link: https://example.com/software  # the maker's page for the software as a whole, never for one model; https only
  note: One short sentence, if needed.

windows:
  interface: TWAIN

sources:                              # required: where each fact came from; links to the maker's pages
  - "The maker's guide: https://example.com/guide"
---

# Epson Scan 0

## What it is

One or two sentences: what the software does, and how other programs reach a scanner through it. (The title above is
the maker and the name, or just the name when it already starts with the maker.)

## Known problems

- **Windows: what happens, in a few words.** What was seen with two or more models, or what the maker says of the
  software as a whole. Name the models and versions it has been seen with, and say what to do about it. With no
  problems, write "None reported yet." here instead.

## Scanners that use it

<!-- scanners:start -->
<!-- scanners:end -->
