# PROJECT SANDSTORM
## Koncepcja gry przygodowej 3D sci-fi

**Status:** koncepcja i kierunek artystyczny — przedprodukcyjny prototyp  
**Technologia prototypu:** Three.js, JavaScript, CSS, jeden plik HTML  
**Perspektywa:** klasyczna kamera przygodowa TPP z adaptacyjnym zachowaniem (hybryda klasycznej i filmowej)

---

## 1. Wizja

`Project Sandstorm` to kinowa gra przygodowo-akcyjna 3D osadzona na odległej, pustynnej planecie. Łączy dynamiczną akcję i płynność ruchu znane z MDK, eksplorację oraz platformowanie Tomb Raidera, precyzję przeszkód Prince of Persia i atmosferę tajemnicy Another World.

Świat i ton czerpią inspirację z monumentalności *Diuny*, przygodowego sci-fi *The Mandalorian* oraz pustynnych ruin *Johna Cartera*. Projekt ma zachować własną tożsamość — bez kopiowania postaci, lokacji czy chronionych elementów tych dzieł.

**Główna obietnica:** samotna wyprawa przez piękny, obcy i niebezpieczny świat, w którym każda ruina skrywa historię, a przetrwanie wymaga refleksu, spostrzegawczości i odwagi.

## 2. Filary rozgrywki

1. **Eksploracja** — odkrywanie pałaców, osad, kanionów i starożytnych kompleksów.
2. **Platformowanie** — skoki, wspinaczka, chwytanie krawędzi, przepaście i pułapki.
3. **Akcja** — zwięzłe, dynamiczne starcia oraz sekwencje pościgowe.
4. **Zagadki środowiskowe** — obserwowanie otoczenia, uruchamianie mechanizmów i odkrywanie przejść.
5. **Atmosfera** — wiatr, cisza, ogrom przestrzeni, osamotnienie i narastające zagrożenie.

Gra ma być przede wszystkim przygodą, a nie nieprzerwaną strzelanką.

## 3. Świat i kierunek artystyczny

Planeta jest sucha, stara i surowa. Jej krajobraz tworzą wydmy, skalne iglice, głębokie wąwozy, opuszczone osady i ruiny dawnej cywilizacji. Futurystyczna technologia współistnieje z architekturą przypominającą starożytne pałace i świątynie.

### Paleta barw
- piaskowy beż, ochra i przygaszony pomarańcz,
- wypłowiały brąz i kamienne szarości,
- grafit i zużyty metal,
- oszczędne, chłodne błękity w odległym planie.

### Obraz
Realistyczny, filmowy styl 3D: materiały PBR, wyraźna faktura piasku i skał, zużyte powierzchnie, naturalne światło słoneczne, mocne lecz wiarygodne cienie, subtelna mgła atmosferyczna i światło odbite od piasku. Kolory stonowane. Bez kreskówkowości, neonów, przesadnego bloom i jaskrawego HUD-u.

## 4. Kamera i sterowanie postacią

**Wybrany kierunek: klasyczna kamera przygodowa TPP z adaptacją.**

- W eksploracji kamera znajduje się nieco dalej, pokazuje całą sylwetkę i otoczenie.
- Podczas walki może delikatnie zbliżyć się do bohatera, dając bardziej filmowe odczucie.
- Przy skokach i wspinaczce kamera powinna zapewniać czytelny widok krawędzi, lądowania i odległości.
- Kamera nie może gwałtownie zmieniać kierunku ani zasłaniać bohatera.
- Gracz powinien mieć kontrolę nad obrotem widoku myszą.

Ruch bohatera: chód, bieg, skok, dłuższy skok, chwytanie krawędzi, wspinanie, schodzenie, kucanie, strzelanie i interakcje. Sterowanie ma być responsywne, z czytelnym przyspieszaniem i hamowaniem. Platformowanie wymaga precyzyjnej kontroli w powietrzu.

## 5. Zarys fabuły — pierwszy rozdział

1. **Pałac:** agent otrzymuje tajną wiadomość do dostarczenia. Monumentalna sala i widok pustyni za oknami ustanawiają skalę świata.
2. **Zdrada:** książę okazuje się zdrajcą lub uczestnikiem spisku. Bohater zostaje zdemaskowany.
3. **Ucieczka:** pościg przez pałac, korytarze i hangar; krótkie starcia oraz przeszkody.
4. **Lot i pościg:** bohater ucieka latającym pojazdem przez skaliste kaniony. Ścigające jednostki próbują go strącić.
5. **Katastrofa:** uszkodzony pojazd rozbija się na pustyni. Bohater zostaje sam.
6. **Osada:** dociera do pustynnego miasteczka, dostarcza wiadomość, zdobywa lepszą broń i otrzymuje kolejne zadanie.
7. **Droga do ruin:** wspinaczka po skałach, wąskie półki, naturalne mosty i przepaście.
8. **Ruiny:** starożytny kompleks ukryty w skałach. Mechanizmy, pułapki, ruchome platformy, ukryte przejścia i zagadki.

## 6. Zakres pierwszego prototypu (vertical slice)

Nie budować od razu całej planety. Pierwszy grywalny fragment powinien dowieźć jeden spójny ciąg:

- początek w pałacu,
- krótka scena zdrady i ucieczki,
- przejście przez hangar,
- krótka sekwencja lotu i pościgu,
- katastrofa,
- eksploracja niewielkiego obszaru pustyni,
- dotarcie do wejścia do ruin.

Ważniejsze od rozmiaru mapy są jakość sterowania, czytelność przestrzeni, klimat, światło i dopracowanie kilku mechanik. Osada i pełny kompleks ruin mogą być kolejnymi etapami rozwoju.

## 7. Mechaniki

- ruch i kamera TPP,
- kolizje, grawitacja i wykrywanie podłoża,
- skoki o różnych długościach,
- chwytanie krawędzi i wspinaczka,
- broń dystansowa, celowanie, strzelanie i przeładowanie,
- zdrowie i podstawowi przeciwnicy,
- interakcje z obiektami,
- cele misji i oszczędny interfejs,
- później: pojazd latający, pościg i zagadki mechaniczne.

## 8. Dźwięk

Dźwięk powinien być oszczędny i przestrzenny:
- stały, delikatny szum wiatru,
- silniejsze podmuchy w kanionach,
- kroki różniące się zależnie od podłoża,
- odległe metaliczne odgłosy i rezonans wielkich wnętrz,
- mechaniczne dźwięki pojazdów,
- wyraziste, ale nieprzesadzone efekty broni,
- muzyka używana rzadko — cisza ma być pełnoprawnym narzędziem budowania napięcia.

## 9. Technologia i ograniczenia prototypu

**Docelowy format:** pojedynczy plik `index.html`, zawierający HTML, CSS i kod JavaScript. Three.js oraz ewentualne biblioteki pomocnicze mogą być ładowane z CDN.

Proponowane elementy:
- Three.js — renderowanie 3D,
- Rapier.js — fizyka i kolizje, jeśli integracja w pojedynczym HTML będzie praktyczna,
- GLTF/GLB — modele postaci i otoczenia,
- Web Audio API — dźwięk,
- proceduralne tekstury i geometria — elementy środowiska.

Wymagania: pętla `requestAnimationFrame`, obsługa zmiany rozmiaru okna, wydajne cienie, kontrola liczby obiektów, instancing dla powtarzalnych elementów, czytelny kod i brak pseudokodu w kluczowych mechanikach.

**Uwaga praktyczna:** pojedynczy HTML jest dobry do prototypu i demonstratora. Przy większej produkcji warto później rozdzielić kod, modele, tekstury i dźwięki na osobne zasoby, nawet jeśli końcowy build będzie uruchamiany prostym sposobem.

## 10. Sterowanie — propozycja

| Klawisz / wejście | Działanie |
|---|---|
| WASD | ruch |
| Mysz | obrót kamery / celowanie |
| Spacja | skok / wspinanie kontekstowe |
| Shift | bieg |
| Ctrl | kucanie |
| E | interakcja |
| LPM | strzał |
| R | przeładowanie |

## 11. Priorytety produkcyjne

1. Grywalność i responsywność sterowania.
2. Kamera oraz czytelne platformowanie.
3. Klimat, kompozycja scen i oświetlenie.
4. Eksploracja i projektowanie poziomów.
5. Walka i sekwencje pojazdowe.
6. Narracja i rozwój świata.

## 12. Definicja sukcesu pierwszego prototypu

Prototyp jest udany, gdy gracz może rozpocząć grę w pałacu, poruszać się i skakać, przejść przez krótką sekwencję ucieczki, doświadczyć pościgu/lotu w uproszczonej formie, rozbić się i samodzielnie dotrzeć do wejścia do ruin. Całość powinna mieć spójny, realistyczny styl wizualny i atmosferę pustynnej planety.

---

## Materiały wizualne

Folder `screenshots/` zawiera plansze koncepcyjne wygenerowane na potrzeby projektu. Są to **wizualizacje kierunku artystycznego i przykładowych scen**, a nie zrzuty ekranu z działającej gry. Pokazują m.in. pałac, pościg powietrzny, katastrofę, osadę, wspinaczkę i ruiny.
