# Generator postaci

Wymaga Blendera (sprawdzone na 5.3.1) w folderze Aplikacje. Inną lokalizację podaj w zmiennej `BLENDER`.

    ./zbuduj.sh hero 2048

Polecenie buduje postać, zapisuje podgląd w `out/`, kopiuje GLB do `models/` i wkleja go do `index.html`.
Trwa to zwykle 1–3 minuty. Buduj jedną postać naraz, bo zajmuje to dużo pamięci.
Przy pierwszym użyciu skrypt pobiera siatki bazowe człowieka z blender.org (ok. 50 MB, CC0).

- `hero.py`, `guard.py`, `prince.py`, `scribe.py`: ubiór, kolory i wyposażenie postaci
- `parts.py`: materiały, fałdy, głowa, oczy, włosy
- `lib.py`: siatki, wagi kości, wypalanie tekstur, zapis GLB
- `wklej.py`: samo wklejenie gotowych GLB z `out/` do `index.html`

W grze użyto: hero i guard 2048, prince i scribe 1024.
