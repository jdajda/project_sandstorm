#!/bin/zsh
# Uzycie: ./zbuduj.sh hero 2048      (hero, guard, prince, scribe; rozmiar tekstury 1024 lub 2048)
set -e
cd "${0:A:h}"
BL=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
V=human-base-meshes-bundle-v1.4.1
if [[ ! -f male3.npz || ! -f female3.npz ]]; then
  mkdir -p baza
  [[ -f baza/$V.zip ]] || curl -fL -o baza/$V.zip https://download.blender.org/demo/asset-bundles/human-base-meshes/$V.zip
  unzip -qn baza/$V.zip -d baza
  $BL -b --factory-startup --python-exit-code 1 --python base.py -- "$PWD/baza/$V/human_base_meshes_bundle.blend"
fi
$BL -b --factory-startup --python-exit-code 1 --python run.py -- $1 ${2:-1024}
$BL -b --factory-startup --python-exit-code 1 --python view.py -- $1
python3 wklej.py $1
