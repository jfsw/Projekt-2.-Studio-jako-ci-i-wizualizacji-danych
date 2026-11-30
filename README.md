# Projekt 2: Studio jakości i wizualizacji danych (kamień milowy 3)

### Cel projektu

Rozbudowa aplikacji o graficzny interfejs użytkownika (`Tkinter`/`ttk`) zintegrowany z modelem sesji danych (`DataSession`) oraz modułem wizualizacji (`Matplotlib` / `Seaborn`)[cite: 2, 5]. Aplikacja umożliwia wczytywanie plików CSV, przeglądanie profilu danych i dziennika zmian, wykonywanie operacji czyszczenia, resetowanie stanu do danych surowych oraz dynamiczny dobór kolumn i podgląd wykresów bezpośrednio w oknie programu[cite: 2, 5, 6].

## Obsługiwane funkcje (kamień milowy 3)

- **Wczytywanie i odporność na błędy:** Wybór pliku CSV w oknie dialogowym, automatyczne rozpoznawanie separatorów (m.in. przecinek i średnik) oraz bezpieczna obsługa błędnych lub pustych plików (komunikat błędu bez zamykania aplikacji)[cite: 2, 5].
- **Zarządzanie stanem sesji:** Stan przechowywany w obiekcie `DataSession` oddzielonym od warstwy GUI (brak ukrytych zmiennych globalnych), z możliwością powrotu do danych surowych bez ponownego uruchamiania programu[cite: 2, 4, 5].
- **Profil danych i ślad zmian:** Podgląd liczby rekordów i kolumn, typów danych, braków (liczba i procent), unikalnych wartości oraz dziennika wykonanych operacji (`audit_log`)[cite: 2, 5].
- **Czyszczenie danych:** Usuwanie pełnych duplikatów, obsługa brakujących wartości, reguły zakresu oraz detekcja wartości odstających (IQR)[cite: 2, 5].
- **Interaktywna wizualizacja w GUI:**
  - Obsługa czterech typów wykresów: histogram, wykres punktowy (scatter), wykres pudełkowy (box plot) oraz wykres słupkowy (bar plot).
  - Dynamiczne odświeżanie list wyboru kolumn po zmianie zbioru danych lub typu wykresu.
  - Walidacja typów kolumn (blokowanie niepoprawnych kombinacji z czytelnym komunikatem błędu).
  - Osadzanie wykresu w oknie przez `FigureCanvasTkAgg` z poprawnym usuwaniem poprzedniego płótna przy przerysowaniu[cite: 2, 3, 4, 6].

## Wymagania i instalacja

Wymagany jest Python 3.11+ oraz biblioteki wymienione w pliku requirements.txt (pandas, numpy, matplotlib, seaborn, pytest):

```bash

pip install -r requirements.txt
```

## Uruchomienie (kamień milowy 3)

1. Uruchomienie aplikacji GUI:

```bash

python run_gui.py
```

Po uruchomieniu kliknij Wczytaj CSV, wybierz plik (np. california_housing_projekt2.csv), sprawdź profil danych, wykonaj operacje czyszczenia lub wybierz typ wykresu i kolumny, a następnie kliknij Rysuj wykres.

3. Uruchomienie testów automatycznych:

```bash

python -m pytest -v
```

2. Skrypty z wcześniejszych etapów:

- python run_milestone1.py — potok czyszczenia i zapis cleaned.csv.

- python run_milestone2.py — generowanie wykresów porównawczych before/after oraz macierzy korelacji.

## Autorzy

Mykhailo Libet
