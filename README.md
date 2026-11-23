# Projekt 2: Studio jakości i wizualizacji danych (kamień milowy 2)

## Cel projektu

Rozwinięcie aplikacji z kamienia milowego 1 o moduł wizualizacji danych oraz analizę korelacji przed i po czyszczeniu danych (Lab 7)[cite: 8, 9]. Wykresy są budowane na podstawie parametrów i zwracają obiekty `Figure` z biblioteki `Matplotlib`, co pozwala zarówno zapisywać je do plików, jak i osadzić w interfejsie `Tkinter` w kolejnych etapach[cite: 9, 12, 13].

## Obsługiwane funkcje (kamień milowy 1 + 2)

- **Wczytywanie i profil danych:** Wczytywanie plików CSV (w tym z różnymi separatorami) oraz profilowanie kolumn (typy, braki, duplikaty, unikalność, statystyki)[cite: 9, 10, 12].
- **Czyszczenie i ślad zmian:** Usuwanie duplikatów, obsługa braków danych, reguły jakości/zakresów, dziennik zmian (`audit_log`) oraz reset do danych surowych[cite: 9, 10, 12].
- **Wizualizacje (`Matplotlib` i `Seaborn`):**
  - Histogram (`histogram_figure`)[cite: 9, 13]
  - Wykres punktowy (`scatter_figure`)
  - Wykres pudełkowy (`boxplot_figure`)[cite: 9]
  - Wykres słupkowy (`barplot_figure`)[cite: 9]
- **Walidacja typów kolumn:** Sprawdzanie poprawności i zmienności kolumn przed budową wykresu (zwracanie czytelnych błędów przy niepoprawnym doborze kolumn)[cite: 9, 10, 11].
- **Analiza korelacji:** Obliczanie macierzy korelacji dla danych przed i po czyszczeniu (z zachowaniem zasady, że korelacja nie oznacza przyczynowości)[cite: 9, 11].

## Wymagania i instalacja

Wymagany jest Python 3.11+ oraz biblioteki wymienione w pliku requirements.txt (pandas, numpy, matplotlib, seaborn, pytest):

```bash

pip install -r requirements.txt
```

## Uruchomienie (kamień milowy 2)

- 1. Wygeneruj wykresy porównawcze (before / after) oraz wypisz macierze korelacji w konsoli:

```bash

python run_milestone2.py
```

- 2. Sprawdź wygenerowane pliki graficzne w katalogu outputs/lab7/.
- 3. Uruchom testy jednostkowe:

```bash

python -m pytest -v
```

## Autorzy

Mykhailo Libet
