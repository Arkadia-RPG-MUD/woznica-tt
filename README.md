# Woźnica TinTin++ 0.3.2 — chodzik pieszy i wozowy

## Instalacja (Ubuntu/Debian)

Rozpakuj ZIP do jednego katalogu. Z jego wnętrza:

    sudo apt install tintin++ python3
    cp -n run.tin.example run.tin
    chmod 600 run.tin

W pliku `run.tin` ustaw nazwę postaci (`arkadia_name`), hasło
(`arkadia_password`) i sposób logowania (`arkadia_auto_password`:
0 = wpisywanie hasła ręcznie, 1 = automatyczne wysłanie hasła).
Następnie uruchom:

    tt++ run.tin

`run.tin` jest Twoim prywatnym plikiem konfiguracyjnym. Możesz w nim
dodawać własne ustawienia przed ostatnim poleceniem
`#READ {woznica-gmcp.tin}`. Domyślne wartości ustawień mapy i chodzika
nie nadpisują tych podanych w `run.tin`.
Hasło pozostaje w jawnym tekście lokalnie; nie udostępniaj tego pliku.
Połączenie Telnet nie jest szyfrowane.

### Aktualizacje

Archiwum programu celowo nie zawiera `run.tin`, tylko przykład
`run.tin.example`. Przy aktualizacji zachowaj swój `run.tin` i kopię
`skroty.tin` (jeśli zmieniałeś skróty). Nie nadpisuj prywatnej konfiguracji
przykładem. W przyszłości nie trzeba edytować kodu programu, by zmienić
ustawienia logowania.

## Komendy

| Komenda | Działanie |
| --- | --- |
| `/idz wyzima` | Chodzik pieszy do skrótu |
| `/idz 339` | Chodzik pieszy do ID Mudleta z domyślnym opóźnieniem |
| `/idz 56 2` | Marsz do ID 56 z opóźnieniem 2 s |
| `/idz wyzima 0.5` | Marsz do skrótu z opóźnieniem 0,5 s |
| `/dalej 1.5` | Zmień opóźnienie na 1,5 s; po zatrzymaniu wznów ostatni pieszy cel |
| `/dalej` | Wznów/utrzymaj ostatnie tempo |
| `/wolniej` | Zwiększ bieżące opóźnienie o 25% |
| `/szybciej` | Zmniejsz bieżące opóźnienie o 25% |
| `/woz wyzimaw` | Jazda do skrótu po sieci wozowej |
| `/woz 312` | Jazda do ID Mudleta |
| `/idz i1fd75c220` | Cel wskazany przez internal_id (obsługiwany także przez /woz) |
| `/idz_trasa CEL`, `/woz_trasa CEL` | Wyznacz i pokaż trasę bez wykonywania ruchu |
| `/stop`, `/idz_stop` | Zatrzymaj automat; podczas jazdy wysyła fizyczne stop |
| `/woz_stop` | Awaryjny fizyczny stop, także bez aktywnego automatu |
| `/wznow`, `/woz_wznow`, `/idz_wznow` | Przelicz ostatni cel z bieżącej znanej pozycji |
| `/chodzik_status`, `/woz_status`, `/idz_status` | Stan chodzika |
| `/pokaz_skroty` | Lista wspólnych skrótów |
| `/skrot wyzimaw` | Szczegóły skrótu |
| `/dodaj_skrot 312 mojskrot Wyzima plac` | Dodaj lub nadpisz skrót |
| `/woz_skrot mojskrot Wyzima plac` | Zapisz bieżącą lokację jako wspólny skrót |
| `/usun_skrot mojskrot` | Usuń skrót |
| `/lokacja` | ID, internal_id, hash i status lokalizacji |
| `/odswiez`, `/gmcp` | Odświeżenie GMCP / ostatni pakiet |
| `/mapa on`, `/mapa off`, `/mapa` | Panel mapy w terminalu |
| `/mapa_id 312` | Ręczne ustawienie pozycji (bez ruchu w grze) |
| `/chodzik_pomoc` | Lista komend |

## Jak działa

* Mapa Delwing zawiera 26 989 lokacji i 96 445 skierowanych połączeń.
  Zachowano ID Mudleta, internal_id, wagi, blokady, specjalne wyjścia i indeks
  7 590 autorytatywnych hashy GMCP.
* Chodzik pieszy wyznacza trasę ważonym algorytmem Dijkstry, omijając
  zablokowane pokoje i wyjścia. Wysyła kolejne polecenia po aktualizacji
  Room.Info. Obsługuje zwykłe, jednokomendowe specjalne przejścia.
  Pierwszy krok rusza od razu; opóźnienie liczone jest po potwierdzeniu
  danego kroku. Zmiana tempa podczas oczekiwania uruchamia odliczanie
  z nową wartością od momentu zmiany; nie wysyła dodatkowego ruchu.
  `/idz CEL` bez czasu korzysta z domyślnej wartości nav_foot_delay,
  a `/wznow` / `/dalej` zachowują ostatnią wartość, jeśli nie podano nowej.
* Chodzik wozowy korzysta wyłącznie z 4 222 lokacji i 8 826 skierowanych
  połączeń z dostarczonego `woz_routes.lua`, w tym 11 rozdroży force_stop.
  Przed rozpoczęciem jazdy trzeba samemu wsiąść do wozu. Chodzik wysyła
  `jedz na KIERUNEK`, pozwala pojazdowi samodzielnie jechać po odcinku,
  reaguje na rozdroża, wymusza stop w odpowiednich punktach oraz w celu.
* Baza `skroty.tin` zawiera 216 dostarczonych skrótów. Używa jej zarówno
  /idz, jak i /woz. Zmiany zapisują się do tego pliku. Zrób jego kopię
  zapasową przed aktualizacją pakietu.
* Python uruchamia się tylko przy wyznaczaniu trasy lub sprawdzaniu ID
  nowego skrótu. Nawigacja nie wykonuje subprocessów przy każdym kroku.
* Kontrola pozycji: prawidłowy hash GMCP ma pierwszeństwo. Podczas
  aktywnego przejazdu, gdy pakiet nie zawiera współrzędnych, następny
  węzeł można śledzić na podstawie planu i zgodności standardowych wyjść
  GMCP; status to **sledzona**, nie **gmcp**. Jest to pozycja wnioskowana,
  a nie niezależne potwierdzenie ID. Sprzeczne ID, niezgodne wyjścia,
  nieznany hash lub timeout przerywają trasę. Jeżeli pozycja jest
  nieznana, użyj /odswiez lub /mapa_id po samodzielnym ustaleniu lokacji.
  Ręczne ruchy bez aktywnego chodzika nie są śledzone na niehaszowanych
  lokacjach. Nie używaj ręcznych poleceń ruchu ani /odswiez w czasie trasy.

## Ustawienia własne w run.tin

- `nav_foot_delay` = 0.25 s – domyślne opóźnienie dla nowej trasy pieszej.
- `nav_stop_delay` = 0.80 s – oczekiwanie po wysłaniu stop wozu,
  skracane po rozpoznaniu potwierdzenia zatrzymania.
- `nav_junction_delay` = 0.30 s – oczekiwanie przy komunikacie rozdroża.
- `nav_timeout_seconds` = 10 s – brak Room.Info przerywa automat.
- `nav_track_unhashed` = 1 – śledzenie po zgodności wyjść, 0 – wyłącznie
  precyzyjny hash GMCP.

## Ograniczenia

Nie otwiera automatycznie drzwi, nie rozwiązuje skryptów przejść
wieloetapowych i nie obsługuje jeszcze opłat, drużyn, pasażerów ani nauki
nowych dróg. Współrzędne rysunku Mudleta nie służą do zgadywania hashy.
TinTin++ renderuje topologię mapy, a nie identyczny układ graficzny Mudleta.
Plik `woz_walker_settings.lua` dotyczy nakładki kolorów Mudleta i nie jest
potrzebny do nawigacji. W tej wersji nie dodano kolorowej nakładki traktów.

Wykonano podstawowe sprawdzenie odczytu plików i skrótów oraz planowania
w TinTin++ 2.02.20. W 0.3.1 sprawdzono wczytanie konfiguracji bez połączenia
z serwerem; w 0.3.2 sprawdzono obsługę parametrów tempa offline. Nie wykonywano jazdy ani logowania na żywym serwerze.
Przed użyciem na długiej trasie zweryfikuj zachowanie na krótkim odcinku.

Źródło mapy:
https://github.com/Delwing/arkadia-mapa/raw/refs/heads/master/map_master3.dat
Wersja danych mapy 0.260.0 (szczegóły w map-conversion.json).
