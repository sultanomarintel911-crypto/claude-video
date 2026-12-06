#!/bin/sh
# Fon OFL (Cormorant Garamond, Great Vibes) dari google/fonts, disematkan pada satu commit.
set -e
D=$(cd "$(dirname "$0")" && pwd)
GF=https://raw.githubusercontent.com/google/fonts/86aced91de05cd4f96a06838124cca45be337b2b/ofl
curl -fsSL -g -o "$D/CormorantGaramond.ttf" "$GF/cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf"
curl -fsSL -g -o "$D/CormorantGaramond-Italic.ttf" "$GF/cormorantgaramond/CormorantGaramond-Italic%5Bwght%5D.ttf"
curl -fsSL -g -o "$D/GreatVibes-Regular.ttf" "$GF/greatvibes/GreatVibes-Regular.ttf"
