# Projekt 2: Studio jakości i wizualizacji danych (Milestone 1)

## Cel projektu

Zaprojektowanie i wdrożenie aplikacji do wczytywania, profilowania, diagnozy i czyszczenia danych (wersja dla kamienia milowego 1 – Lab 6)[cite: 1, 2]. Aplikacja pozwala użytkownikowi śledzić wszystkie operacje modyfikujące zbiór danych za pomocą wbudowanego dziennika zmian (audit log)[cite: 2].

## Wymagania funkcjonalne (Milestone 1)

- **Wczytywanie danych:** Obsługa plików CSV z automatycznym wykrywaniem separatorów (m.in. przecinek i średnik)[cite: 2, 5].
- **Profil danych:** Analiza liczby rekordów, kolumn, typów danych, statystyk opisowych, liczby i procentu braków, pełnych duplikatów oraz unikalnych wartości[cite: 2, 5].
- **Reguły jakości i czyszczenie:**
  - Usuwanie pełnych duplikatów[cite: 2, 5].
  - Strategie radzenia sobie z wartościami brakującymi (np. imputacja medianą, usuwanie)[cite: 2].
  - Wykrywanie i obsługa wartości spoza zakresu oraz wartości odstających (IQR)[cite: 2, 5].
- **Ślad zmian (Audit Log):** Rejestrowanie każdej operacji zmieniającej zbiór danych oraz możliwość resetu do stanu surowego[cite: 2, 5].
- **Eksport:** Zapis oczyszczonego zbioru do pliku `cleaned.csv`[cite: 2].

## Wymagania systemowe i instalacja

Aby zainstalować wymagane zależności, uruchom:

```bash
 pip install -r requirements.txt
```

## Uruchomienie

Wygenerowanie źródłowego raw_housing.csv

```bash
 python create_dataset.py
```

Uruchomienie skryptu czyszczącego i profilującego:

```bash
python run_milestone1.py
```

Uruchomienie testów jednostkowych:

```bash
    python -m pytest
```

## Autor: Mykhailo Libet
