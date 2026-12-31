#!/bin/sh
# Draws every label, screen, ticket and cover to PNG. Needs Node with Playwright.
set -e; cd "$(dirname "$0")"
node texshot.js bib 2400 1800 shoe 1200 3000 helmet 2200 3000 lens 900 500 ribbon 2400 300 scale 1100 420 laptop 2400 1500 keys 2800 1140 \
  phone 1000 2120 strip 3300 1000 note 1500 660 band 640 760 cushion 1400 1400 badge 900 1300 'book#ms' 1200 1700 'book#mba' 1200 1700 \
  passport 900 1280 'pass#1' 2100 900 'pass#2' 2100 900 'wrist#parties' 2400 250 'wrist#concerts' 2400 250 'wrist#people' 2400 250 \
  sleeve 1800 1800 label 1000 1000 biscuit 700 440 tea 600 600 flash 2500 1240
for i in 1 2 3 4 5 6 7 8 9 10 11 12; do set -- "$@" "ticket#$i" 640 1200; done; node texshot.js "$@"
