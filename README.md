# Woźnica 0.5.0 dla TinTin++

## Timer anty-AFK

Po zalogowaniu (GMCP Char.Info) niezależny timer wysyła `sp` co losowe
600–900 sekund. Po każdym wysłaniu losuje nowy odstęp. Działa również,
gdy usługi są wyłączone (`/wo off`), a rozłączenie anuluje oczekiwanie.
`/antyafk on`, `/antyafk off` i `/antyafk status` służą do obsługi
w bieżącej sesji. Aby domyślnie wyłączyć timer, dodaj w prywatnym
`run.tin`, przed wczytaniem skryptu, `#VARIABLE {ark_keepalive_enabled} {0}`.

## UPO — automatyka walki drużynowej

Natywny port UPO Team Auto z Mudleta, korzystający z istniejącego GMCP
(Objects.Nums, Objects.Data, Char.State). Nie wymaga Mudleta ani dodatkowego
procesu. **Domyślnie wyłączony** po uruchomieniu i każdym ponownym połączeniu,
niezależnie od ustawienia usług `/wo`.

| Komenda lokalna | Działanie |
| --- | --- |
| `/upo` | Przełączenie on/off |
| `/upo on` / `/upo off` | Włączenie / wyłączenie automatyki |
| `/upo status` | Stan, zmęczenie, cele i oczekujące akcje |
| `/upo version` | Wersja modułu |
| `/upo config` | Lista ustawień i własnych nadpisań |
| `/upo config breakMaxFatigue 4` | Próg zmęczenia do przełamania (włącznie) |
| `/upo config breakDelay 0.8 1.8` | Losowy czas przełamania w sekundach |
| `/upo config autoCoverEnabled off` | Wyłączenie zasłon |
| `/upo config autoBreakEnabled off` | Wyłączenie przełamań |
| `/upo config showMessages on` | Komunikaty o decyzjach UPO |
| `/upo config reset all` | Przywrócenie ustawień domyślnych |
| `/zbierz` | Ręczne zebranie monet i kamieni, także z wyłączonym UPO |

Wskazany cel ma pierwszeństwo, następnie cel prowadzącego i napastnik
drużynowego. Zasłanianie wybiera najbardziej zagrożonego sojusznika według
HP i liczby przeciwników. Zasłona i przełamanie współdzielą lokalny
5-sekundowy czas odnowienia, odliczany od próby manewru. Przy
zmęczeniu >= 5 (domyślny próg 4) lub nieznanym odczycie przełamanie
jest wyłączone, ale zwykły atak pozostaje dostępny. PRE-atak działa raz
na walkę, automatyczne wskazanie celu tylko dla prowadzącego. Zbieranie
po walce wyłącznie solo i u prowadzącego. Nie korzysta z konfiguracji
worków Mudleta: monety i kamienie są pobierane do ekwipunku.

Czasy i progi można dostosować bez edycji kodu. Ustawienia są zapisywane
w prywatnym pliku `upo-config.tin` (nie stan włączenia). Można resetować
także pojedyncze ustawienia lub pary czasów, np. `/upo config reset breakDelay`.
Moduł wykorzystuje rzeczywiste ID obiektów (`ob_ID`), bez numeracji
względnej Mudleta. Oczekujące akcje są sprawdzane ponownie przed wysłaniem;
zmiana lokacji, rozłączenie i wyłączenie UPO anulują timery. Przy braku
aktualnych danych GMCP automat nic nie wysyła.

## Usługi woźnicy (dev 0.5.0)

Moduł działa po włączeniu `/wo on`, po każdym zalogowaniu trzeba go włączyć
ponownie. Zajmuje się jednym zleceniem jednocześnie, od rezerwacji aż do
zakończenia. Rozmowy z innymi osobami są obsługiwane kolejno. W trakcie
liczenia monet odpowiedzi na pozostałe pytania czekają w kolejce.

### Polecenia klienta (w grze)

| Polecenie | Działanie |
| --- | --- |
| `pomoc` | Krótkie instrukcje, również po nierozpoznanym pytaniu skierowanym do woźnicy |
| `cele` | Skróty usług woźnicy |
| `wycen novigrad` / `wycen 1234` | Cena i liczba odcinków przejezdnych wozem od aktualnego miejsca |
| `zamow novigrad` / `zamow 1234` | Rezerwacja pojedynczego kursu i wycena |
| `zamow` | Zamówienie ostatniej poprawnej wyceny tego klienta (cel lub czas) |
| `wycen czas 15` / `zamow czas 15` | Wycena lub wynajem na 15 minut |
| `zamow CEL` / `cel CEL` | Ustawienie kolejnego celu w ramach opłaconego wynajmu czasowego na postoju |
| `jedz` | Rozpoczęcie lub wznowienie opłaconego przejazdu |
| `jedz CEL` | Tylko przy aktywnym opłaconym wynajmie czasowym: wybór nowego celu na postoju i wyjazd po sprawdzeniu miejsc, bez dopłaty |
| `stop` / `stoj` | Postój na ustawiony czas, bez automatycznego wznowienia |
| `czas` | Pozostałe minuty i sekundy wynajmu czasowego |
| `zakoncz` | Wcześniejsze zakończenie własnego wynajmu czasowego; zatrzymanie i kontrola wysiadania |

`jedz CEL` działa również wypowiedziane publicznie przez aktualnego
klienta wynajmu czasowego (liczbowe ID nadal tylko szeptem). Podczas
jazdy należy najpierw użyć `stop`. Nie zmienia celu zwykłego kursu.
Polecenia `czas` i `zakoncz` działają również publicznie, ale tylko dla
aktualnego opłaconego klienta wynajmu czasowego. `zakoncz` kończy
zegar od razu; jeżeli trwa już wysiadanie po pośrednim odcinku,
zmienia je w końcowe rozliczenie usługi. Niewykorzystany czas nie
powoduje automatycznego zwrotu monet. Operator może sprawdzić pozostały
czas lokalnie przez `/wo czas` lub `/wo status`.

Woźnica reaguje na wiadomości skierowane bezpośrednio do niego
(`mowi do ciebie`, `nuci do ciebie`, `szepcze do ciebie`). Numer lokacji można podać
wyłącznie szeptem. Pozostałe polecenia można również wypowiedzieć do
woźnicy. Komendy `jedz`, `stop` i `stoj` wypowiedziane publicznie
(`mowi:` lub `nuci:`) działają tylko od aktualnego opłaconego klienta potwierdzonego
przez GMCP. Komendy w odpowiedziach wyróżnione są jako `<zamow CEL>`
itp. Klient może je wpisać również bez nawiasów.
Postacie niemówiące mogą korzystać z wszystkich poleceń powyżej, np.
`namysla sie nad czyms i kresli WYCEN NOVIGRAD.`, `kresli ZAMOW.`
lub `kresli JEDZ.` (także w nawiasach ostrych). Obsługiwane są też
komunikaty `wymachuje: JEDZ!`. Treść musi być pełnym rozpoznanym
poleceniem zapisanym wielkimi literami. Publiczne kreślenie umożliwia
wycenę i rezerwację od jednoznacznie widocznej postaci; kontrola jazdy
nadal wymaga opłacenia kursu, a zmiana celu, `czas` i `zakoncz` —
opłaconego wynajmu czasowego. Liczbowe ID celu nadal tylko szeptem;
minuty wynajmu można kreślić. Odpowiedzi woźnicy pozostają szeptane.
Odmiana nazwy postaci jest odczytywana przez `odmien` i zapamiętywana
w pamięci sesji. Odpowiedzi są wysyłane do celownika, zaproszenia i
dołączenie dopełniaczem. Przed przyjęciem zamówienia identyfikator klienta
musi zostać jednoznacznie dopasowany do widocznego obiektu w GMCP.

Wycena używa skierowanej sieci `woz_routes.lua` i tego samego algorytmu
najkrótszej trasy co chodzik. Nie zmienia aktywnego planu jazdy. Cel
liczbowy jest dokładnym ID TinTin++/mapy Mudleta. Dla nazw najpierw
sprawdzane są skróty usług, potem wspólne skróty z `skroty.tin`.
Jeśli dokładny wspólny skrót jest nieprzejezdny, sprawdzany jest jego
odpowiednik zakończony `w`, np. `noviw`. Domyślny skrót usług
`novigrad` wskazuje lokację 836 (tablica). Cena dotyczy odcinków
od miejsca startu, bez naliczania opłaty za samą lokację startową.
Ostatnia poprawna wycena jest zapamiętana w sesji według jednoznacznego
ID postaci z GMCP, a nie wspólnie dla wszystkich klientów. Samo
`zamow` zleca wyceniony wcześniej cel (dokładne ID) lub czas; cena
i dostępność trasy są ponownie weryfikowane od aktualnej lokacji.
Bez rozpoznanej wyceny konieczne jest podanie celu lub czasu.

### Obsługa i konfiguracja

| Polecenie | Działanie / domyślna wartość |
| --- | --- |
| `/wo on`, `/wo off` | Włączenie lub zakończenie usług |
| `/wo status` | Etap zlecenia, klient, cel, saldo, drużyna, miejsce i koniec wynajmu |
| `/wo anuluj` | Zatrzymanie i zwolnienie rezerwacji przez operatora |
| `/wo config` | Bieżące ustawienia |
| `/wo config stawka 240` | Stawka za jeden odcinek w miedziakach (1 złota) |
| `/wo config minuta 240` | Stawka za minutę wynajmu w miedziakach (1 złota) |
| `/wo config platnosc 120` | Czas oczekiwania na wpłatę od chwili przygotowania sakwy, w sekundach |
| `/wo config postoj 60` | Maksymalny postój po poleceniu stop, w sekundach |
| `/wo config gotowosc 120` | Czas na dołączenie i pierwszy wyjazd po zapłacie, w sekundach |
| `/wo config timeout 45` | Czas oczekiwania na potwierdzenie przyjmowania, zamknięcie plecaka lub wynik liczenia |
| `/wo skrot NAZWA ID` | Zapis skrótu usługi, jeśli do celu można dojechać wozem z aktualnej lokacji |
| `/wo skroty` | Lista własnych skrótów usług |
| `/wo stats` | Statystyki klientów |

#### Zajezdnia, bank i objazd reklamowy

Ustaw skróty **mapy**, nie skróty usług, np. dla Ishtaru:
```
/dodaj_skrot ID_ZAJAZDU zajazdishtar Zajazd
/dodaj_skrot ID_BANKU bankishtar Bank
/wo config domena ishtar
/wo logistyka
```
Dla Imperium użyj `zajazdimperium`, `bankimperium` i domeny
`imperium`. `/wo on` sprawdza aktualną domenę; brakujące skróty
wypisuje w terminalu. Zajazd musi należeć do sieci wozowej, a bank
być osiągalny pieszo w obu kierunkach. Nie ustawiaj tych miejsc na tej
samej lokacji. Nie ma automatycznego transportu pomiędzy domenami.

| Polecenie | Działanie |
| --- | --- |
| `/wo zajazd` | Powrót wozem do zajezdni |
| `/wo bank` | Powrót, zsiadanie, bank i powrót pieszo do skrótu `woz` |
| `/wo objazd` | Natychmiastowy objazd z zajezdni |
| `/wo logistyka` | Sprawdzenie skrótów i stan zadania |
| `/wo config bank_auto 1` | Wpłata po każdej zakończonej opłaconej usłudze; 0 = tylko powrót |
| `/wo config bank_max 30` | Maksymalna liczba kroków pieszych w każdą stronę |
| `/wo config bank_wait 5` | Odstęp po poleceniach `dep` przed powrotem (sekundy) |
| `/wo config objazd 1800` | Czas oczekiwania w zajezdni przed objazdem (sekundy); 0 = wyłącznie ręcznie |
| `/wo config objazd_postoj 60` | Postój w każdym celu objazdu poza zajezdnią (sekundy) |

`dep` to alias wykonujący otwarcie plecaka, pobranie monet z niego
i z banku, denominację oraz wpłatę monet do banku. Ponieważ nie znamy
komunikatu potwierdzającego wpłatę, automatyka wysyła sekwencję raz
i czeka ustawiony czas; warto skontrolować odpowiedzi gry. Nie ponawia
wpłaty automatycznie. Jeśli bank jest niedostępny, woźnica jedynie wraca
do zajezdni. W razie przerwania drogi w banku wróć ręcznie `/idz woz`.

Objazd odwiedza różne ID z `/wo skroty`, osiągalne w obu kierunkach
z zajezdni, wybierając za każdym razem najbliższy pozostały cel. Nie
wjeżdża do drugiej domeny bez połączenia w sieci wozowej. Reklama
włącza się na początku, wyłącza po powrocie i przy zaakceptowanym
zamówieniu. Podczas postoju można zamówić kurs; przyjęcie rezerwacji
anuluje dalszy objazd. Przy reklamie GMCP wykrywa nieprzedstawione
istoty żywe po wielowyrazowym opisie (mogą to być też NPC); dla nowo
napotkanych obiektów wysyła `przedstaw sie` raz w danym objeździe.
`/stop`, `/wo anuluj` i `/wo off` wstrzymują logistykę.
Przerwana trasa nie jest automatycznie powtarzana.

Ustawienia i skróty usług zapisują się w prywatnym pliku
`woznica-config.tin`. Dotychczasowe `/woz stawka LICZBA_ZLOTA` i
`/woz licz ODCINKI` nadal korzystają z tego samego cennika.

Po `/wo on` skrypt wysyła `opcje przyjmowanie wylacz` i czeka na
potwierdzenie gry. Nowa rezerwacja jest możliwa tylko przy potwierdzonym
wyłączeniu przyjmowania. Po wycenie opcja pozostaje wyłączona.
Przyjmowanie zostaje włączone dopiero po przygotowaniu pustej sakwy i
kontrolnym liczeniu. Dopiero po potwierdzeniu `Wlaczone` klient dostaje
prośbę o wpłatę. Każda wpłata zamyka przyjmowanie przed liczeniem;
dopłata ponownie je otwiera do końca pierwotnego limitu. Anulowanie,
błąd, wygaśnięcie rezerwacji i wyłączenie modułu pozostawiają przyjmowanie
wyłączone. Gdy nie ma potwierdzenia opcji, skrypt nie prosi o zapłatę ani
nie rozpoczyna nowej rezerwacji; sprawdź ustawienia i w razie potrzeby
ponów `/wo on` w stanie bez zlecenia. Opcja gry jest globalna, więc
podczas okna płatności nie można ograniczyć podarunków wyłącznie do
wybranego klienta. Po rozłączeniu w trakcie płatności sprawdź opcję
ręcznie (bez połączenia nie można jej zmienić).

Przelicznik to 1 mithrylowa = 24 000 miedziaków, 1 złota = 240,
1 srebrna = 12. Woźnica prosi o wpłatę dopiero po przeniesieniu monet
do własnego plecaka, potwierdzeniu jego zamknięcia i stwierdzeniu
zerowego salda we wszystkich czterech nominałach. Każde `policz`
czeka na `Doliczyles sie ...` dla właściwego nominału lub
`Nie widzisz tu niczego takiego.`. Kolejne wpłaty w trakcie liczenia
powodują ponowne przeliczenie całego salda. Przy niedopłacie klient
otrzymuje brakującą kwotę, a przy nadpłacie podziękowanie. Monety od
innej osoby albo niejednoznaczny wynik wstrzymują rozliczenie do
ręcznej decyzji. W trakcie liczenia nie wydawaj ręcznie poleceń
dotyczących ekwipunku ani innych poleceń policz. Jeżeli rezerwacja
wygaśnie po częściowej wpłacie, ostatnie potwierdzone saldo pozostaje
w dzienniku do ręcznego rozliczenia. Skrypt nie wysyła automatycznych
zwrotów.

Po pełnej wpłacie woźnica zaprasza klienta do drużyny, może też
przyjąć zaproszenie klienta. Aktualne członkostwo potwierdza GMCP
`Objects.Nums/Data`. Tylko przy pierwszym potwierdzeniu drużyny w ramach
zlecenia oraz po każdym poleceniu `jedz` automat wysyła
`obejrzyj swoj woz`. Sama nieobecność, powrót lub zajęcie miejsca przez
klienta na postoju aktualizują dane bez ponawiania oględzin i szeptów.
Utrata obecności lub drużyny anuluje oczekujące sprawdzanie miejsc
i zamiar wyjazdu; do wznowienia potrzebne jest nowe polecenie `jedz`.
Woźnica nie szepcze do klienta, którego nie ma na liście GMCP.
Rozpoznaje
listę osób zarówno z wnętrza (`Poza toba w ... bryczce siedzi/siedza ...`),
jak i z zewnątrz (`W ... bryczce siedzi/siedza ...`, analogicznie dla
wozu). Jeżeli woźnica stoi obok pojazdu, zajmuje w nim miejsce i
ponawia sprawdzenie. Dopiero po sprawdzeniu prosi klienta o zajęcie
miejsca, jeżeli nie ma go na liście; już siedzącego nie prosi ponownie.
Wyjazd następuje po wyraźnym `jedz`, potwierdzeniu drużyny i miejsca
klienta w naszym pojeździe. Zsiadanie, utrata drużyny lub przerwanie
chodzika wstrzymują jazdę. Po upływie limitu postoju zlecenie
przechodzi do etapu wysiadania.
Automatyczne wpłaty, wyjazdy i wstępowanie do drużyny nie działają,
gdy moduł usług jest wyłączony.

Przy wynajmie czasowym zegar biegnie od pełnej wpłaty; postoje
wchodzą do wykupionego czasu. Po dojeździe do celu (również każdego
odcinka wynajmu czasowego), wygaśnięciu wynajmu lub limitu postoju
automat przechodzi do stanu `unload`. Prosi klienta i całą jego drużynę
o `<wstan>` i ponawia sprawdzenie pojazdu co 5 sekund oraz po zdarzeniach
zsiadania. Przypomnienia szeptem są wysyłane co 20 sekund, jeśli klient jest obecny. Do końca
sprawdzania nie przyjmuje nowego zlecenia. Lista bagażu (np.
`Bryczka jest calkiem pusta.`) nie ma żadnego wpływu na ocenę pasażerów.
Jeśli została tylko jedna osoba, która nie jest klientem ani członkiem
jego drużyny, automat rozpoznaje NPC przez `odmien` i dokładny token
`woznica` w `Rozpoznawane nazwy:`, po czym jeszcze raz sprawdza listę.
Dopiero jednoznaczne potwierdzenie, że nie ma pasażerów lub został sam
potwierdzony NPC woźnica, pozwala zwolnić rezerwację i opuścić drużynę.
Gdy trwa wynajem czasowy, po wysiadaniu drużyna pozostaje do następnego
celu lub końca wynajmu. Nieznany komunikat o zajętości nie jest uznawany
za pusty pojazd. Operator może awaryjnie przerwać sprawdzanie poleceniami
`/wo anuluj` lub `/wo off` (bez potwierdzenia wysiadania). Po zakończeniu rezerwacji,
utracie połączenia lub wyłączeniu automatu nie następuje samoczynne
wznowienie starego kursu.

Dziennik `woznica-statystyki.jsonl` zapisuje daty, wpłaty, zakończenia
i zrealizowane przejazdy wraz z ich początkiem, celem i liczbą
potwierdzonych odcinków. `/wo stats` podsumowuje osobno liczbę
ukończonych kursów, opłacone zlecenia, wynajmy, wpływy, odcinki i
wykupione minuty dla każdego klienta. Kluczem jest rozpoznana nazwa
lub opis z chwili zamówienia (ta sama osoba rozpoznana później
pod inną nazwą może mieć osobny wpis).

## Aktualizacja w wersji 0.4.4

Obsługa notatek reklamowych na tablicy

## Aktualizacja z wersji 0.4.2

Zamknij TinTin++, rozpakuj archiwum aktualizacji w katalogu z używanym
`run.tin` i zastąp pliki programu. Z tego samego katalogu uruchom
`tt++ run.tin`. Polecenie `/wersja` pokazuje 0.4.4 dla programu i modułów
`imie` oraz `stan`, a 0.4.3 dla chodzika i pojazdu.

Aktualizacja zachowuje `run.tin`, `PLIK.tin`, `skroty.tin`, `woz_routes.lua`
i lokalny plik `imiona.tin`. Pełną paczkę rozpakuj w osobnym katalogu.
Jeśli nadal widzisz „Trasa juz trwa. Najpierw /stop.”, sprawdź, czy
własne skrypty nie wczytują starego `chodzik.tin`. Taki komunikat występował
w 0.3.2. Możesz wyszukać go w katalogu gry poleceniem powłoki
`grep -rnF --include='*.tin' 'Trasa juz trwa' .`.

## Panele i mysz

Na terminalu o szerokości co najmniej 78 kolumn (i dostatecznej wysokości)
po prawej znajdują się Kondycje, Mapa i Rozmowy. Na mniejszych ekranach
panele są dostępne jako zakładki nad tekstem gry.

- Kondycje: aktualne istoty na lokacji, HP w skali 1–7, oznaczenia
  własnej postaci (@), lidera (L), drużyny (+), wroga (!) i pozostałych (-).
  Kliknięcie wiersza wysyła `obejrzyj ob_ID`. Kółko przewija listę.
- Mapa: kliknięcie lokacji wskazuje jej ID; kliknięcie `[Idz]` lub `[Woz]`
  uruchamia istniejący chodzik z wybranym celem.
- Rozmowy: komunikaty GMCP typu `comm` i `emotes`, zachowane w historii
  ostatnich 100 wierszy. Do historii trafiają także wiadomości kreślone
  lub migane (np. „namysla sie nad czyms i kresli TRAKTACH.”), niezależnie
  od kategorii GMCP. Rozpoznawane są komunikaty z treścią pisaną wielkimi
  literami, a nie zwykłe gesty. Rozpoznawane jest również `nuci: TEKST`
  (bez wymagania wielkich liter). Kółko przewija historię, nagłówek wraca do najnowszych.
  Tekst gry z GMCP nadal przechodzi przez istniejące triggery oraz główne
  okno gry. Wymaga programu `base64` z systemu Linux. Gdy go brakuje, zwykłe
  komunikaty gry pozostają w głównym oknie; wyjątkiem są rozpoznane
  wiadomości kreślone, migane lub nucone, także zapisywane z bezpośredniego tekstu gry.

| Komenda | Działanie |
| --- | --- |
| `/mysz on`, `/mysz off` | Włączenie lub wyłączenie obsługi myszy w terminalu |
| `/okno kondycje`, `/okno mapa`, `/okno rozmowy` | Wybór zakładki na wąskim ekranie |
| `/rozmowy` | Powrót do najnowszych rozmów |
| `/rozmowy gora`, `/rozmowy dol` | Przewijanie historii |
| `/mapa off`, `/mapa on` | Ukrycie lub pokazanie mapy |

Mysz wymaga terminala obsługującego raportowanie zdarzeń myszy. Domyślnie
jest włączona. W prywatnym `run.tin`, przed wczytaniem `woznica-gmcp.tin`,
można ustawić `#VARIABLE {arkadia_mouse} {0}`, aby wyłączyć ją przy starcie.

## Pasek stanu postaci

Nad wierszem poleceń widać dane z GMCP `Char.State`. Przy szerokości
od 65 kolumn górny rząd pokazuje `Zme`, `Man`, `Pra`, `Upi` i `HP`,
a dolny `Prz`, `Pan`, `Pos` i `For`. Na węższym ekranie pola przechodzą
do kolejnych rzędów. Pasek działa również przy `/mapa off`.

Liczby w nawiasach oznaczają bieżącą wartość i maksimum w skali Mudleta.
Kondycja (`HP`) mieści się w przedziale 1–7. Znak `?` oznacza brak odczytu
lub nieznane maksimum. Częściowy pakiet GMCP zmienia tylko przesłane pola. Ostatni rząd pokazuje
`Room.Info.id` i `Room.Info.name`. Przy braku tych pól w pakiecie pojawia
się znak zapytania, a jeśli dostępne, dodatkowo lokalny numer mapy i obszar
z `Room.Info.map.name`.

## Wznowienie jazdy po zajęciu miejsca

Gdy gra po `/woz gar` prosi o zajęcie miejsca w bryczce, automat wysyła
`usiadz w bryczce`. W przypadku wozu zaczyna od `usiadz na wozie`. Po 1,5 s
bez potwierdzenia próbuje drugiego pojazdu. Komunikat `Siadasz w ... bryczce.`
lub `Siadasz na ... wozie.` anuluje oczekiwanie i ponawia planowanie trasy
bezpośrednio od aktualnej pozycji. Automat pyta o GMCP, a w razie braku
odpowiedzi korzysta z mapy.

Podczas oczekiwania kolejne `/woz CEL` zmienia cel tej samej próby.
Drugie potwierdzenie nie powtarza wyjazdu. Polecenia `/stop`, `/woz_stop`,
nowa trasa piesza, zsiadanie i rozłączenie anulują oczekiwanie. Po upływie
`nav_timeout_seconds` (domyślnie 10 s) albo po powtórnej odmowie przed
ruszeniem sprawdź pojazd i wpisz `/dalej`.

## Imię postaci i odmiana

Po zalogowaniu skrypt odczytuje `Char.Info.name` z GMCP. Jeśli w pakiecie
brakuje imienia, wysyła `ob siebie` i rozpoznaje imię po własnym opisie.
Przy pierwszym rozpoznaniu postaci pyta grę o `odmien IMIE`. Zapisuje komplet
sześciu form w lokalnym pliku `imiona.tin`, osobno dla każdej postaci.
Przy kolejnym logowaniu wczytuje zapisane formy. Odmiana NPC i niepełne
odpowiedzi nie zastępują zapisanych danych.

- `/imie` wyświetla znane formy.
- `/imie odswiez` ponawia odczyt z gry, np. po niepełnej odpowiedzi.
- `$imie` jest dostępne od chwili ustalenia imienia. Pozostałe przypadki
  uzupełniają się po otrzymaniu odmiany lub odczycie pliku.

| Zmienna | Przykładowa wartość |
| --- | --- |
| `$imie`, `$imie_mianownik` | Siemowit |
| `$imie_dopelniacz` | Siemowita |
| `$imie_celownik` | Siemowitowi |
| `$imie_biernik` | Siemowita |
| `$imie_narzednik` | Siemowitem |
| `$imie_miejscownik` | Siemowicie |

Przykład reklamy w `PLIK.tin`

    #VARIABLE {rek_tekst} {Szybkie przewozy w dowolne miejsce! Uslugi $imie_dopelniacz!}

Po sprawdzeniu form poleceniem `/imie` wpisz `/rek on`. TinTin++ podstawia
zmienne podczas odczytu pliku. Po zmianie form ponownie wpisz `/rek on`.

## Gdzie został wóz?

Komunikaty gry o siadaniu w bryczce i na wozie ustawiają stan postaci.
Sprawdzisz go poleceniem `/woz_status`. Po połączeniu stan jest nieznany
do czasu otrzymania odpowiedniego komunikatu. Sam postój wozu nie zmienia
tego stanu.

Gdy gra potwierdzi zsiadanie z wozu lub bryczki, automat kończy jazdę
i zapisuje bieżące ID pod wspólnym skrótem `woz` w `skroty.tin`.
Jeśli skrótu brakuje, tworzy go. Istniejący opis pozostaje bez zmian.
Działa to także po ręcznej jeździe i bez wcześniejszego wykrycia siadania.

- `/skrot woz` pokazuje zapisaną lokację.
- `/idz woz` rozpoczyna powrót pieszo do pozostawionego pojazdu.

Wpisanie `wstan`, zsiadanie innej postaci lub wstawanie z krzesła
nie zapisuje skrótu. Skrypt korzysta z bieżącej pozycji mappera, również
śledzonej po wyjściach. Przy braku ID, stanie `ostatnia_znana` lub rozbieżności
z mapą zachowuje poprzedni wpis i wyświetla ostrzeżenie. W takim przypadku
po ustaleniu pozycji możesz wpisać `/woz_skrot woz GPS Woz` w miejscu postoju.

## Pierwsza instalacja na Ubuntu lub Debianie

Rozpakuj pełną paczkę do osobnego katalogu. Z jego wnętrza wykonaj

    sudo apt install tintin++ python3
    cp -n run.tin.example run.tin
    chmod 600 run.tin

W `run.tin` ustaw `arkadia_name`. Wartość `arkadia_auto_password` równa 0
oznacza ręczne wpisanie hasła. Przy wartości 1 klient używa `arkadia_password`.
Hasło przechowywane jest w pliku jawnym tekstem. Połączenie Telnet na porcie
20023 jest nieszyfrowane. Zachowaj swoje ustawienia przed ostatnią linią
`#READ {woznica-gmcp.tin}`. Uruchom program przez `tt++ run.tin`.

## Trasy i tempo

| Komenda | Działanie |
| --- | --- |
| `/idz 56 2` | Marsz do ID 56 z przerwą 2 s po kolejnych krokach |
| `/idz wyzima 0.5` | Marsz do skrótu z przerwą 0,5 s |
| `/idz wyzima` | Marsz z domyślną przerwą z konfiguracji |
| `/woz wyzimaw` lub `/woz 312` | Przejazd wozem po sieci drogowej |
| `/idz_trasa CEL`, `/woz_trasa CEL` | Podgląd, gdy automat jest zatrzymany |
| `/dalej` lub `/wznow` | Odczyt GMCP i przeliczenie ostatniej trasy z bieżącego miejsca w ostatnim trybie |
| `/dalej 1.5` | Wznowienie ostatniej trasy pieszej z nowym opóźnieniem |
| `/wolniej`, `/szybciej` | Zmiana bieżącej przerwy odpowiednio o +25% i −25% |
| `/stop`, `/idz_stop` | Anulowanie trasy. W trakcie jazdy wysyła też polecenie stop |
| `/woz_stop` | Wysyła stop również przy wyłączonym automacie |
| `/chodzik_status`, `/idz_status`, `/woz_status` | Tryb, etap, pozycja, cel i krok |
| `/chodzik_pomoc` | Skrócona pomoc |

Oba tryby przyjmują ID, internal_id lub skrót. Możesz zmienić cel również
w trakcie ruchu. Kolejne prawidłowe `/idz` lub `/woz` kasuje oczekujące
polecenia starej trasy. Jadący wóz dostaje `stop`. Program pyta o Room.Info,
po czym wylicza trasę z potwierdzonego ID. Gdy nie ma odpowiedzi lub
dopasowania, korzysta z ostatniej pozycji na mapie i informuje o tym.
Jeśli oba źródła są puste, automat czeka na ponowne polecenie po lokalizacji.

Pierwszy krok pieszy następuje po wyznaczeniu trasy. Czas kolejnego
kroku liczony jest od potwierdzenia poprzedniego. Zmiana tempa podczas
odliczania uruchamia je od nowa. `/dalej` zachowuje ostatni cel, tryb
i tempo. `/idz_wznow` oraz `/woz_wznow` pozostają aliasami `/wznow`.

## Mapa i wyjścia

| Komenda | Działanie |
| --- | --- |
| `/lokacja` | ID, internal_id, klucz GMCP oraz źródło pozycji |
| `/gmcp` | Ostatni pakiet Room.Info |
| `/odswiez` | Zatrzymanie automatu i ręczne odświeżenie GMCP |
| `/mapa_id 312` | Wskazanie znanej pozycji na mapie bez ruchu w grze |
| `/mapa`, `/mapa on`, `/mapa off` | Podgląd, włączenie lub wyłączenie panelu |
| `/wyjscia` | Lokalne przejścia, przypisania kierunków i ich cele |
| `/wyjscie przejdz za barak` | Przejście po pełnej nazwie polecenia z mapy |

Skróty kierunków to `n ne e se s sw w nw u d`. Rozpoznawane są też
pełne nazwy angielskie i polskie, w tym `gora`, `gore`, `dol` i kierunki
z łącznikiem. Możesz wpisać samo polecenie specjalne, np. `schody`.

Wzorując się na mapperze Arkadii, program uwzględnia lokalne reguły
`dir_bind`, w tym przygotowanie przejścia i polecenia po ruchu.
W lokacji 897 wpisanie `d` wysyła `otworz klape` oraz `d`.
W lokacji 83 wpisanie `sw` używa `przejdz za barak` do lokacji 88.
Jeśli nie ma zwykłego kierunku ani przypisania, program może przypisać
kierunek do jednoznacznego wyjścia specjalnego lub schodów na tym samym
obszarze na podstawie ich położenia. Ostrzeżenia mapy blokują dany kierunek.
Przejścia ze skryptami Lua i niejednoznaczne przypisania bez celu wymagają
ręcznej decyzji. Nie ma automatycznego otwierania wszystkich drzwi.

Ruch ręczny znanym wyjściem przesuwa znacznik po grafie. Typowe komunikaty
o blokadzie cofają ostatni taki krok. Dopasowanie GMCP koryguje pozycję.
Status `gmcp` oznacza zgodny hash. `sledzona` oznacza wnioskowanie po
połączeniu na mapie. `mapa`, `reczna` i `ostatnia_znana` także nie dają
niezależnego potwierdzenia z serwera. Przy braku ID chodzik pieszy korzysta
z oczekiwanego przejścia i pakietu z wyjściami. Gdy brakuje całego pakietu,
automat po czasie oczekiwania przerywa marsz. Zweryfikuj pozycję przed
wznowieniem, szczególnie po nierozpoznanej blokadzie lub teleportacji.

## Wóz i rozstaje

Polecenie `/woz` działa również przed zajęciem miejsca. Program wyznacza trasę
wyłącznie po skierowanych połączeniach z `woz_routes.lua`. Używa polecenia
`jedz na KIERUNEK`. Między rozstajami pojazd jedzie sam.

W Zachodnim Mahakamie możliwy jest przejazd przez dwa wysuwane mosty
(1380 ↔ 1419 oraz 1137 ↔ 1549). Automat wymusza postój na brzegu i
odpytuje GMCP o aktualne wyjścia. Jeżeli most jest już otwarty, jedzie
bez dodatkowej komendy. W przeciwnym razie wysyła `pociagnij line`
(od zachodu) lub `uderz w dzwon` (od wschodu) i czeka na komunikat
„Mozna teraz bezpiecznie przejsc na druga strone.” lub potwierdzenie
wyjścia w aktualnym GMCP. Nie rusza po samym komunikacie o rozpoczęciu
wysuwania. Brak potwierdzenia przez 30 sekund przerywa trasę; czas można
zmienić w run.tin przez `#VARIABLE {nav_bridge_timeout} {30}`.
Stop, zmiana celu lub opuszczenie lokacji anuluje oczekiwanie.
Obsługa dotyczy wszystkich automatycznych przejazdów wozowych; nie
zmienia mapy pieszej ani ręcznego sterowania pojazdem.

Mapper uwzględnia komunikat o kierunku jazdy wozem i aktualizacje GMCP.
Komunikat o rozstajach, końcu drogi lub zatrzymaniu może poprzedzać
aktualizację lokacji. Program chwilę czeka na zmianę pozycji, a następnie
wybiera kierunek. Na rozgałęzieniach z bazy jest dodatkowe odliczanie
na wypadek braku komunikatu. Na polach `force_stop` i u celu wysyłany jest
`stop`. Przy braku postępu automat odświeża GMCP i może jednokrotnie
ponowić kierunek. Kolejne niepowodzenie przerywa jazdę.

## Reklama i komenda po ruchu

W pliku `PLIK.tin` zmień treść zmiennej `rek_tekst` i zapisz plik, np.

    #VARIABLE {rek_tekst} {Wolna bryczka! Kto potrzebuje podwozki?}

- `/rek on` wczytuje plik ponownie i włącza reklamę. Komenda gry to
  `krzyknij TEKST`. W samym pliku wpisz wyłącznie treść reklamy.
- `/rek off` wyłącza reklamę. Po połączeniu jest domyślnie wyłączona.
- `/rek` pokazuje stan. Po edycji pliku ponownie wpisz `/rek on`.
- `/post_walk rozejrzyj sie` ustawia dodatkowe pojedyncze polecenie gry
  po zmianie lokacji pieszo i wozem. Nie jest wymagane do reklamy.
- `/pwalk-` usuwa to polecenie i wyłącza reklamę.

Reklama działa w trakcie `/woz` i rozpoznanej jazdy ręcznej. Zmiany przy
lokalizacji startowej, ręcznym ustawieniu mapy i odświeżaniu tego samego ID
nie wywołują okrzyku. Przy utracie części zdarzeń nie da się odtworzyć
każdej pominiętej lokacji. Program nie wysyła zaległych okrzyków.

## Skróty

| Polecenie | Znaczenie |
| --- | --- |
| `/pokaz_skroty` | Lista wspólnych skrótów |
| `/skrot wyzimaw` | Szczegóły skrótu |
| `/dodaj_skrot 312 mojskrot Wyzima plac` | Zapisz nazwę i opis dla podanego ID |
| `/woz_skrot mojskrot Wyzima plac` | Zapisz bieżącą lokację |
| `/usun_skrot mojskrot` | Usuń skrót |

## Parametry opcjonalne w run.tin

Zmienną ustaw przed wczytaniem głównego skryptu, np.
`#VARIABLE {nav_sync_timeout} {1.5}`. Wszystkie czasy są w sekundach.

| Zmienna | Domyślnie | Zastosowanie |
| --- | --- | --- |
| `nav_foot_delay` | 0.25 | Przerwa między krokami |
| `nav_sync_grace` | 0.20 | Czas na dokończenie poprzedniego ruchu przed zapytaniem |
| `nav_sync_timeout` | 1.0 | Oczekiwanie na odpowiedź o pozycji |
| `nav_stop_delay` | 0.80 | Oczekiwanie po wymuszonym zatrzymaniu |
| `nav_junction_delay` | 0.30 | Czas na komunikaty z rozstajów |
| `nav_junction_wait` | 1.25 | Oczekiwanie na sygnał postoju w rozgałęzieniu |
| `nav_timeout_seconds` | 10 | Brak postępu na odcinku |
| `ark_pair_window` | 0.65 | Powiązanie komunikatu o jeździe z pakietem GMCP |
| `nav_track_unhashed` | 1 | Wnioskowanie o kroku chodzika z pakietu bez hasha. Ustaw 0, by je wyłączyć |

## Dane i zakres kontroli

Mapa Delwing 0.260.0 zawiera 26 989 lokacji, 96 445 połączeń, 4 283 wyjścia
specjalne i 7 590 hashy GMCP. Baza wozu zawiera 4 222 lokacje, 8 826
połączeń i 11 oznaczeń `force_stop`. Pełna paczka zawiera 216 skrótów.
W czasie gry wymagane są jedynie TinTin++ i Python 3. Konwerter Node.js
służy do odtworzenia mapy i indeksu `arkadia-ruch.tin` z pliku Mudleta.
W katalogu z plikami projektu wykonaj `npm ci`, potem
`node convert-map.mjs map_master3.dat .` tylko przy ponownej konwersji.

Źródło mapy — https://github.com/Delwing/arkadia-mapa/raw/refs/heads/master/map_master3.dat

Przy porównaniu wykorzystano skrypty Arkadii z katalogu arkadia-master,
w szczególności mapper/map.lua, mapper/core.lua, mapper/walker.lua,
mapper/walk_cmd.lua, mapper.lua i trigger jedziesz-wozem w Arkadia.xml.
W wersji 0.4.3 sprawdzono offline w TinTin++ 2.02.20 powtórzenie
`/woz gar` na trasie 836 → 54, potwierdzenia siadania w obu pojazdach,
zmianę celu, anulowanie, odczyt sześciu form imienia i ponowne wczytanie
lokalnego zapisu. Test nie obejmował połączenia z serwerem gry.
