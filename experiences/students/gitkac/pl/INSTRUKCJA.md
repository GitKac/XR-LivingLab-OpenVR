[English version](../en/README.md)

# Nieruchoma forma, zmienne oceny

## Autorstwo i cytowanie
- Autorzy (imię i nazwisko, pseudonim lub oznaczenie respektujące anonimowość): GitKac
- Rok powstania: 2026
- Tytuł projektu: Nieruchoma forma, zmienne oceny
- Adres oryginalnego projektu: https://github.com/gpVRLABippas/XR-LivingLab-OpenVR
- Licencja kodu: GPL-3.0
- Preferowany sposób cytowania: GitKac (2026). *Nieruchoma forma, zmienne oceny* [Doświadczenie VR, v0.2]. XR Living Lab, IP PAN. https://github.com/gpVRLABippas/XR-LivingLab-OpenVR
- Informacja o wkładzie własnym i wykorzystanych wcześniejszych pracach: Kod `main.py` oparto na szablonie `template/main.py` z repozytorium XR Living Lab IP PAN (wspólny schemat uruchamiania Desktop/OpenXR, obsługa przycisków kontrolera oraz stopka markerów BIOPAC). Wkład własny (2026-12-18): proceduralna scena jasnej galerii sztuki, wieloznaczna kompozycja geometryczna, tablica 3D z sekwencją opinii i fazą bez podpisów oraz markery zdarzeń (`10`–`15`).

Autorzy zachowują prawa autorskie do własnego wkładu. Zobacz [zasady współpracy i autorstwa](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/pl/ZASADY_WSPOLPRACY.md).

## Cel i mechanizm psychologiczny
Doświadczenie łączy środowisko **Jasna galeria sztuki** (nr 2 w [katalogu pomysłów na środowiska](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/pl/pomysly_na_srodowiska.md)) z ćwiczeniem **„Dzieło pozostaje, oceny się zmieniają”** (nr 6 w [katalogu ćwiczeń psychologicznych CBT i MBCT](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/pl/katalog_cwiczen_psychologicznych.md)).

- **Cel psychologiczny:** wspieranie decentracji — umiejętności zauważania myśli i ocen jako przejściowych zdarzeń poznawczych, a nie obiektywnych właściwości obserwowanego bodźca.
- **Mechanizm działania:** fizycznie niezmienne, wieloznaczne dzieło sztuki jest zestawiane kolejno z trzema wiarygodnymi, lecz odmiennymi opiniami (krytyczno-zdystansowaną, analityczno-techniczną i ciepło-refleksyjną). W końcowej fazie napisy znikają, a uczestnik obserwuje sam obraz bez narzuconej interpretacji.

## Źródła naukowe
- Segal, Z. V., Williams, J. M. G., Teasdale, J. D. (2013). *Mindfulness-Based Cognitive Therapy for Depression*, 2nd ed.
- Wewnętrzny „Katalog krótkich doświadczeń VR do warsztatów partycypacyjnych” XR Living Lab IP PAN (3.09.2026), propozycja nr 52 (opisana jako ćwiczenie nr 6 w katalogu ćwiczeń psychologicznych repozytorium).

## Element artystyczny i jego funkcja
W jasnej, spokojnej galerii na głównej ścianie umieszczono niefiguratywną kompozycję geometryczną zbudowaną proceduralnie (warstwy chłodnego błękitu, ciepłej ochry, ukośna ciemna oś oraz jasna tarcza centralna). Sztuka pełni funkcję **bezpośredniego materiału ćwiczenia**, a nie tła: celowa wieloznaczność obrazu sprawia, że żadna z trzech opinii nie jest jednoznacznie „prawdziwa” ani „fałszywa”, co pozwala bezpiecznie obserwować zmianę odbioru bez odwoływania się do osobistych, wrażliwych treści.

## Procedura i czas trwania
Domyślna długość sesji: **300 s (5 minut)** (`SESSION_SECONDS = 300.0`). W trakcie sesji komunikaty wyświetlają się na tablicy 3D umieszczonej w przestrzeni świata (zgodnej z trybem stereoskopowym OpenXR):

| Etap | Czas (s) | Marker (kod) | Opis |
|---|---:|---:|---|
| Spoczynkowy (`IDLE`) | przed startem | — | Swobodny podgląd galerii i instrukcja startowa |
| Orientacja (`INTRO_ART`) | 0–30 | `1` (`START`) + `10` | Oglądanie samego dzieła bez etykiet |
| Opinia 1 (`OPINION_1`) | 30–90 | `11` | Krytyczno-zdystansowana etykieta |
| Opinia 2 (`OPINION_2`) | 90–150 | `12` | Analityczno-techniczna etykieta |
| Opinia 3 (`OPINION_3`) | 150–210 | `13` | Ciepło-refleksyjna etykieta |
| Samo dzieło (`ART_ONLY`) | 210–270 | `14` | Krótka informacja (12 s), potem ukrycie tablicy |
| Domknięcie (`CLOSING`) | 270–300 | `15` | Pytanie refleksyjne i zakończenie (`2` `END`) |

Dodatkowe markery systemowe zgodne z `protokol_biopac.md`: `3` (`TEST`), `4` (`ABORT`), `5` (`RESET`). Domyślnie `MARKER_MODE = 'OFF'`.

## Sterowanie w trybie desktop i VR
- `ENTER` / przycisk `A` (kontroler VR): start sesji (`START`).
- `SPACJA` / prawy spust: przed startem wysyła marker `TEST`; w trakcie sesji przechodzi kolejno przez widoki `OPINION_1` → `OPINION_2` → `OPINION_3` → `ART_ONLY` (tryb ręczny do szybkiej prezentacji i testów).
- `1`, `2`, `3`: bezpośredni podgląd opinii 1, 2 lub 3.
- `0`: ukrycie opinii (widok samego dzieła).
- `T`: jawny marker `TEST` (kod `3`).
- `P`: pauza / wznowienie licznika czasu sesji.
- `H`: pokazanie / ukrycie tablicy tekstowej i podpowiedzi.
- `E` / przycisk `B` (kontroler VR): zakończenie sesji (`END`).
- `R`: przerwanie aktywnej sesji (`ABORT`) i reset (`RESET`).
- `Strzałki`: rozglądanie się w trybie desktop (bez wymuszonego ruchu kamery).
- `HOME`: przywrócenie widoku początkowego (desktop).
- `ESC`: bezpieczne przerwanie i zamknięcie programu.

## Instalacja, wersja Vizarda i zależności
- Środowisko docelowe: **WorldViz Vizard 8.3.1** (Windows). Skrypt uruchamia się w edytorze Vizarda klawiszem `F5` (wybór `Desktop / Monitor` lub `VR / Gogle (OpenXR)`).
- Zależności zewnętrzne: **brak** (używane są wyłącznie standardowe moduły Pythona `time`, `collections` oraz wbudowane moduły Vizarda: `viz`, `vizact`, `vizinput`, `vizshape` i opcjonalnie `openxr`).
- Uwaga licencyjna: edycja Vizard Free służy wyłącznie do ewaluacji i przerywa działanie skryptu po 5 minutach; pełny test 300 s wymaga odpowiedniej licencji lub uprawnionego stanowiska (ew. czasowego skrócenia `SESSION_SECONDS` do celów technicznych przed przywróceniem `300.0`).

## Hipoteza dotycząca EDA i HRV
Hipoteza eksploracyjna (dydaktyczna, do ewentualnej weryfikacji w protokole `protokol_biopac.md`, nie dowód kliniczny): w fazach zestawiania niezmiennego dzieła z odmiennymi ocenami (`OPINION_1`–`OPINION_3`) można obserwować większe chwilowe wahania przewodnictwa skóry (SCL/EDA) w reakcji na treść poznawczą, natomiast w spokojnej fazie obserwacji samego dzieła bez podpisów (`ART_ONLY`) można sprawdzać, czy następuje stabilizacja SCL oraz wzrost lub utrzymanie spoczynkowego RMSSD (wyznaczonego z EKG) względem poprzednich etapów.

## Testy i sprzęt
- Desktop: DO POTWIERDZENIA po uruchomieniu `main.py` w edytorze Vizarda (`F5`, środowisko Vizard/Python na laptopie działa; dopisz wynik testu i dokładną wersję Vizarda przed oddaniem końcowym)
- VR: NIE TESTOWANO (brak dostępu do gogli podczas prac roboczych)
- BIOPAC: NIE TESTOWANO (`MARKER_MODE = 'OFF'`)

## Bezpieczeństwo i ograniczenia
- Brak wymuszonego ruchu kamery w trybie desktop i VR; w VR działa wyłącznie śledzenie głowy.
- Możliwość natychmiastowej pauzy (`P`), resetu (`R`) i bezpiecznego wyjścia (`ESC`).
- Scena nie zawiera migających ani nagłych bodźców oraz nie gromadzi danych uczestników.
- Aktualne ograniczenia: brak nagrania lektora i dźwięku tła; prosta geometria proceduralna; testy sprzętowe PC VR (OpenXR) i BIOPAC nie zostały jeszcze wykonane.

## Zasoby i autorstwo
Zobacz [LICENCJE_ZASOBOW.md](LICENCJE_ZASOBOW.md).

## Licencja
GPL-3.0 dla kodu źródłowego, z zastrzeżeniem sprawdzenia zgodności z licencją środowiska wykonawczego Vizard.

Prototyp badawczy, nie zwalidowana interwencja kliniczna.
