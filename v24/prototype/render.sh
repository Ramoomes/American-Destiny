#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for id in plate brass; do
  size='360 124'
  if [ "$id" = brass ]; then size='294 34'; fi
  set -- $size
  sed '/<\/defs>/q' preview.svg | sed "s/800 236/$size/g; s/800/$1/; s/236/$2/" > "$tmp/source.svg"
  echo "<use xlink:href=\"#$id\"/></svg>" >> "$tmp/source.svg"
  inkscape "$tmp/source.svg" -o "$tmp/$id.png"
  convert "$tmp/$id.png" -alpha off -define dds:compression=none -define dds:mipmaps=0 "ad_24_$id.dds"
done
