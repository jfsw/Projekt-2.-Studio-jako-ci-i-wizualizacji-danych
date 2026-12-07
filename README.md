# Projekt 2: Studio jakości i wizualizacji danych

Desktopowa aplikacja Python/Tkinter prowadząca przez wczytanie CSV, profilowanie, czyszczenie, wizualizację i eksport. Ten opis dotyczy końcowego oddania z laboratorium 9; skrypty wcześniejszych etapów w `other/` są niezależnymi materiałami historycznymi.

## Wymagania

- Python 3.11 lub nowszy
- Pakiety wymienione w `requirements.txt`
- Tkinter (dołączony do większości instalacji Pythona; w Linuksie może wymagać osobnego pakietu systemowego)

## Instalacja i uruchomienie

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python run_gui.py
```

W aplikacji wybierz **Wczytaj CSV**, wskaż plik, sprawdź profil lub podgląd danych, a następnie wykonaj wybrane operacje i wykresy. Błędy wczytywania, walidacji i zapisu są pokazywane w komunikatach GUI.

Do odtworzenia przykładowego wyniku Lab 9 z dołączonego zbioru referencyjnego:

```powershell
python other/run_submission.py
```

Skrypt zapisuje `cleaned.csv`, raport operacji oraz histogram PNG i wykres punktowy PDF w `results/lab9/`. Outliery IQR są w przykładzie oznaczane i pozostawiane, nie usuwane automatycznie.

## Funkcje

- Wczytywanie plików CSV z autodetekcją separatora (przecinek i średnik) i obsługą popularnych kodowań; pusty lub wadliwy plik zgłasza kontrolowany błąd.
- Profil: rozmiar, typy kolumn, statystyki opisowe, braki liczbowo i procentowo, pełne duplikaty oraz unikalność kolumn.
- Podgląd do 100 pierwszych rekordów.
- Czyszczenie: usuwanie pełnych duplikatów, usuwanie brakujących danych lub imputacja średnią, medianą albo najczęstszą wartością; jawne oznaczanie niepoprawnych wartości liczbowych jako braków.
- Reguły zakresu z możliwością oznaczania albo filtrowania rekordów. Outliery wykrywane są metodą IQR; można je oznaczyć, przyciąć lub usunąć po świadomym wyborze. Każda operacja trafia do dziennika z parametrami i liczbą rekordów przed/po.
- Reset danych do oryginalnego CSV bez ponownego uruchomienia.
- Histogram, scatter plot, box plot i bar plot z walidacją kolumn, tytułami i opisami osi; korelacja Pearsona jest prezentowana z przypomnieniem, że korelacja nie oznacza przyczynowości.
- Podgląd wykresu osadzony w Tkinter oraz eksport oczyszczonego CSV, raportu zmian i wykresów PNG/PDF/SVG.

## Testy i przykładowe dane

Uruchom testy z katalogu głównego repozytorium:

```powershell
python -m pytest -v
```

Trzy małe, ręcznie kontrolowane pliki wejściowe w `tests/data/`:

| Plik                  | Przypadek                                                           | Oczekiwany wynik                                                                |
| --------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| `comma_issues.csv`    | separator przecinkowy, brak, pełny duplikat i wartość poza zakresem | 3 kolumny, 5 wierszy; reguła zakresu wykrywa rekord bez zmian przy akcji `flag` |
| `semicolon_range.csv` | separator średnikowy i wartość poza zakresem                        | 3 kolumny, 4 wiersze; autodetekcja separatora działa                            |
| `text_missing.csv`    | kategoria tekstowa z brakiem                                        | 2 kolumny, 4 wiersze; `most_frequent` uzupełnia brak kategorią `standard`       |

Testy obejmują profil i statystyki, czyszczenie, walidację, reset, cztery rodzaje wykresów, GUI (jeśli system udostępnia Tk) oraz ponowny odczyt wyeksportowanego CSV i plików PNG/PDF/SVG. Podsumowanie ostatniego uruchomienia znajduje się w `results/lab9/test_report.md`.

## Przykładowe wyniki

- `results/lab9/cleaned.csv` — przykładowe oczyszczone dane
- `results/lab9/audit_report.txt` — raport zmian
- `results/lab9/hist_MedInc.png` i `results/lab9/scatter_AveRooms_AveBedrms.pdf` — wyeksportowane wykresy

## Znane ograniczenia

- Podgląd GUI pokazuje pierwszych 100 wierszy; operacje są wykonywane na całym zbiorze.
- IQR jest jednowymiarową regułą statystyczną. Wartość oznaczona jako odstająca nie musi być błędem — wybór akcji należy do użytkownika.
- Autodetekcja separatora opiera się na mechanizmie parsera Pythona Pandas; niejednoznaczne lub nieregularne pliki CSV mogą wymagać poprawienia przed wczytaniem.
- GUI wymaga środowiska graficznego Tk. Test GUI pomija się, jeśli system testowy nie udostępnia Tk/display.
- `create_dataset.py` może wymagać połączenia z internetem do pobrania źródłowego California Housing; do uruchomienia aplikacji używany jest już dołączony plik w `data/`.

## Autorzy

- Autor: Mykhailo Libet
