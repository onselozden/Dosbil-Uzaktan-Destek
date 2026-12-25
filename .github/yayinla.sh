#!/usr/bin/env bash
# Musteri linkine dosya koyar: yayinla.sh <dosya> <linkteki-ad>
# Once gecici adla yukler, yukleme bitince eskisiyle yer degistirir. Boylece link yukleme boyunca bos kalmaz.
set -euo pipefail
R=onselozden/Dosbil-Destek-Indir; T=guncel; AD=$2; G="yeni-${GITHUB_RUN_ID}-$2"
cp "$1" "$G"
gh release upload "$T" "$G" -R "$R" --clobber
bul() { gh api "repos/$R/releases/tags/$T" --jq ".assets[] | select(.name==\"$1\") | .id"; }
YENI=$(bul "$G"); ESKI=$(bul "$AD")
[ -n "$YENI" ]
if [ -n "$ESKI" ]; then gh api -X PATCH "repos/$R/releases/assets/$ESKI" -f name="eski-${GITHUB_RUN_ID}-$AD" >/dev/null; fi
if ! gh api -X PATCH "repos/$R/releases/assets/$YENI" -f name="$AD" >/dev/null; then
  if [ -n "$ESKI" ]; then gh api -X PATCH "repos/$R/releases/assets/$ESKI" -f name="$AD" >/dev/null; fi
  exit 1
fi
if [ -n "$ESKI" ]; then gh api -X DELETE "repos/$R/releases/assets/$ESKI"; fi
# Link gercekten yeni dosyayi veriyor mu
B=$(sha256sum "$1" | cut -d' ' -f1)
for i in $(seq 20); do
  if [ "$(curl -sL "https://github.com/$R/releases/latest/download/$AD" | sha256sum | cut -d' ' -f1)" = "$B" ]; then echo "$AD yayinda"; exit 0; fi
  sleep 10
done
echo "::error::$AD linkte gorunmuyor"; exit 1
