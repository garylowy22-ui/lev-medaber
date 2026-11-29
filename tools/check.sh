#!/usr/bin/env bash
# Tout vérifier d'un coup, 0 token : cartes -> build -> SEO/liens -> navigateur (RTL, tirage)
set -e; cd "$(dirname "$0")/.."
python3 tools/parse_cartes.py && python3 tools/build.py && python3 tools/verif_seo.py && python3 tools/verif_hebreu.py && node tools/verif_rtl.mjs "${1:-}"
