# Głosy postaci

Kwestie nagrywa model VoxCPM2 (licencja Apache 2.0) w 8-bitowej wersji MLX. Działa lokalnie na Macu z Apple Silicon, bez kont i opłat. Internet jest potrzebny raz, do pobrania ok. 3 GB modelu. Wszystkie głosy są syntetyczne, powstały z opisów słownych.

- `rezyseria.py`: opis głosu każdej postaci (`OBSADA`) i wskazówka aktorska do każdej kwestii (`GRA`), po angielsku
- `generuj.py`: nagrywa brakujące kwestie i wkleja je do `index.html`
- `wzorce/`: próbka głosu każdej postaci
- `nagrania/`: gotowe kwestie

## Instalacja (raz)

    uv venv -p 3.11 ~/glosy-venv
    uv pip install -p ~/glosy-venv/bin/python mlx-audio faster-whisper soundfile librosa

Potrzebny jest też `ffmpeg`.

## Użycie

    ~/glosy-venv/bin/python generuj.py ../../index.html

- **Zmiana tekstu w grze:** uruchom skrypt, nagra tylko nowe kwestie.
- **Inna emocja:** zmień wskazówkę w `GRA`, usuń plik tej kwestii z `nagrania/`, uruchom skrypt.
- **Inny głos postaci:** zmień opis w `OBSADA`, usuń jej próbkę z `wzorce/` i jej nagrania, uruchom skrypt.

Każda kwestia powstaje w co najmniej trzech podejściach. Skrypt sprawdza je rozpoznawaniem mowy, odrzuca charczące i wybiera najbardziej ekspresyjne. Wskazówka zaczynająca się od `KRZYK` każe wybierać podejścia wyższe od zwykłego głosu postaci. W opisach unikaj słów typu *gravelly*, *harsh*, *whisper*: model robi z nich charczenie. Opcja `--popraw="Początek kwestii"` nagrywa wybraną kwestię jeszcze raz, w większej liczbie podejść. Opcja `--od-nowa` nagrywa wszystko jeszcze raz. Kwestie z dopiskiem SPRAWDŹ warto odsłuchać.

## Stałość głosu

Każde podejście jest porównywane z wzorcem postaci (`mowca.npz`, koder mówcy z Chatterboxa, licencja MIT). W dzienniku to liczba przy słowie „głos”: 1 oznacza tę samą osobę, różne postacie mają zwykle ok. 0,73. Rozmowa powinna mieć co najmniej 0,90, krzyk 0,85.
Wskazówki typu „weak”, „whisper” albo „low voice” mocno zmieniają barwę. Lepiej opisywać uczucie niż brzmienie.
