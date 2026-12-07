from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
import math
from pathlib import Path
import pandas as pd


@dataclass
class DataSession:
    raw: pd.DataFrame
    source_name: str = "memory.csv"
    current: pd.DataFrame = field(init=False)
    audit_log: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.raw = self.raw.copy(deep=True)
        self.current = self.raw.copy(deep=True)

    @classmethod
    def from_csv(cls, path: Path | str, encoding: str = "utf-8") -> "DataSession":
        file_path = Path(path)
        if not file_path.exists() or not file_path.is_file():
            raise FileNotFoundError(f"Plik nie istnieje: {file_path}")

        encodings_to_try = [encoding, "utf-8-sig", "cp1250", "latin-1"]
        last_err: Exception | None = None
        frame: pd.DataFrame | None = None

        for enc in dict.fromkeys(encodings_to_try):
            try:
                frame = pd.read_csv(file_path, sep=None, engine="python", encoding=enc)
                break
            except UnicodeDecodeError as exc:
                last_err = exc
            except pd.errors.EmptyDataError as exc:
                raise ValueError("Plik CSV jest pusty lub nie zawiera nagłówków.") from exc
            except pd.errors.ParserError as exc:
                raise ValueError(f"Błąd parsowania pliku CSV (wadliwy wiersz lub separator): {exc}") from exc

        if frame is None:
            raise ValueError(f"Nie udało się odczytać pliku z powodu błędu kodowania: {last_err}")

        if frame.empty or len(frame.columns) == 0:
            raise ValueError("Wczytany plik nie zawiera rekordów lub kolumn.")

        session = cls(raw=frame, source_name=file_path.name)
        session._record("Wczytanie CSV", f"plik={file_path.name}, wiersze={len(frame)}, kolumny={len(frame.columns)}", len(frame), len(frame))
        return session

    def _record(self, action: str, details: str, before_count: int, after_count: int) -> None:
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        delta = after_count - before_count
        self.audit_log.append(
            f"[{ts}] {action} ({details}) | przed: {before_count}, po: {after_count}, zmiana: {delta:+d}"
        )

    def profile(self) -> pd.DataFrame:
        df = self.current
        total = len(df)
        missing = df.isna().sum()
        missing_pct = (missing / total * 100).round(2) if total > 0 else pd.Series(0.0, index=df.columns)
        return pd.DataFrame(
            {
                "dtype": df.dtypes.astype(str),
                "missing": missing,
                "missing_pct": missing_pct,
                "unique": df.nunique(dropna=True),
            }
        )

    def summary_stats(self) -> pd.DataFrame:
        if self.current.empty or self.current.shape[1] == 0:
            return pd.DataFrame()
        return self.current.describe(include="all").T.round(4)

    def _numeric_values(self, column: str) -> pd.Series:
        if column not in self.current.columns:
            raise ValueError(f"Kolumna '{column}' nie istnieje.")
        values = pd.to_numeric(self.current[column], errors="coerce")
        invalid = self.current[column].notna() & values.isna()
        if invalid.any():
            raise ValueError(
                f"Kolumna '{column}' zawiera {int(invalid.sum())} niepoprawnych wartości. "
                "Najpierw oznacz je jako braki."
            )
        return values

    def drop_exact_duplicates(self) -> int:
        before = len(self.current)
        self.current = self.current.drop_duplicates().copy()
        after = len(self.current)
        removed = before - after
        self._record("Usunięcie pełnych duplikatów", "subset=wszystkie kolumny", before, after)
        return removed

    def handle_missing(self, column: str, strategy: str = "median") -> int:
        if column not in self.current.columns:
            raise ValueError(f"Kolumna '{column}' nie istnieje.")

        before_rows = len(self.current)
        missing_before = int(self.current[column].isna().sum())
        if missing_before == 0:
            self._record("Obsługa braków", f"kolumna={column}, strategia={strategy}, braków=0", before_rows, before_rows)
            return 0

        if strategy == "drop":
            self.current = self.current.dropna(subset=[column]).copy()
            after_rows = len(self.current)
            self._record("Usunięcie braków", f"kolumna={column}, strategia=drop", before_rows, after_rows)
            return before_rows - after_rows

        if strategy == "median":
            values = self._numeric_values(column)
            if values.notna().sum() == 0:
                raise ValueError(f"Imputacja '{strategy}' wymaga wartości liczbowych w kolumnie '{column}'.")
            fill_val = float(values.median())
        elif strategy == "mean":
            values = self._numeric_values(column)
            if values.notna().sum() == 0:
                raise ValueError(f"Imputacja '{strategy}' wymaga wartości liczbowych w kolumnie '{column}'.")
            fill_val = float(values.mean())
        elif strategy == "most_frequent":
            modes = self.current[column].mode(dropna=True)
            if modes.empty:
                raise ValueError(f"Nie można wyznaczyć najczęstszej wartości dla '{column}'.")
            fill_val = modes.iloc[0]
        else:
            raise ValueError(
                f"Nieobsługiwana strategia braków: '{strategy}'. "
                "Użyj 'drop', 'median', 'mean' lub 'most_frequent'."
            )

        self.current[column] = self.current[column].fillna(fill_val)
        after_rows = len(self.current)
        fill_description = f"{fill_val:.4f}" if isinstance(fill_val, (int, float)) else repr(fill_val)
        self._record(
            "Imputacja braków",
            f"kolumna={column}, strategia={strategy}, wartość={fill_description}, uzupełniono={missing_before}",
            before_rows,
            after_rows,
        )
        return missing_before

    def coerce_invalid_numeric(self, column: str) -> int:
        if column not in self.current.columns:
            raise ValueError(f"Kolumna '{column}' nie istnieje.")

        before_rows = len(self.current)
        values = pd.to_numeric(self.current[column], errors="coerce")
        invalid = self.current[column].notna() & values.isna()
        count = int(invalid.sum())
        if count:
            self.current[column] = values
        self._record(
            "Oznaczenie błędnych wartości liczbowych jako braki",
            f"kolumna={column}, oznaczono={count}",
            before_rows,
            len(self.current),
        )
        return count

    def check_range_violations(self, column: str, min_val: float | None = None, max_val: float | None = None) -> pd.Series:
        if column not in self.current.columns:
            raise ValueError(f"Kolumna '{column}' nie istnieje.")
        if min_val is None and max_val is None:
            raise ValueError("Podaj przynajmniej jedną granicę zakresu (min lub max).")
        if any(value is not None and not math.isfinite(value) for value in (min_val, max_val)):
            raise ValueError("Granice zakresu muszą być skończonymi liczbami.")
        if min_val is not None and max_val is not None and min_val > max_val:
            raise ValueError("Dolna granica zakresu nie może być większa od górnej.")

        num_col = self._numeric_values(column)
        mask = pd.Series(False, index=self.current.index)
        if min_val is not None:
            mask = mask | (num_col < min_val)
        if max_val is not None:
            mask = mask | (num_col > max_val)
        return mask.fillna(False)

    def apply_range_rule(
        self,
        column: str,
        min_val: float | None = None,
        max_val: float | None = None,
        action: str = "filter",
    ) -> int:
        mask = self.check_range_violations(column, min_val=min_val, max_val=max_val)
        count = int(mask.sum())
        before_rows = len(self.current)

        if action == "flag":
            flag_col = f"{column}_out_of_range"
            self.current[flag_col] = mask
            self._record(
                "Oznaczenie wartości poza zakresem",
                f"kolumna={column}, min={min_val}, max={max_val}, kolumna_flagi={flag_col}, oznaczono={count}",
                before_rows,
                len(self.current),
            )
            return count

        if action == "filter":
            self.current = self.current.loc[~mask].copy()
            self._record(
                "Filtrowanie wg zakresu",
                f"kolumna={column}, min={min_val}, max={max_val}, usunięto={count}",
                before_rows,
                len(self.current),
            )
            return count

        raise ValueError("Niepoprawna akcja dla reguły zakresu. Wybierz 'flag' lub 'filter'.")

    def iqr_mask(self, column: str, factor: float = 1.5) -> pd.Series:
        if column not in self.current.columns:
            raise ValueError(f"Kolumna '{column}' nie istnieje.")
        if not math.isfinite(factor) or factor <= 0:
            raise ValueError("Współczynnik IQR musi być większy od 0.")

        values = self._numeric_values(column)
        valid = values.dropna()
        if valid.empty:
            raise ValueError(f"Kolumna '{column}' nie zawiera danych liczbowych do analizy IQR.")

        q1, q3 = valid.quantile([0.25, 0.75])
        iqr = q3 - q1
        if pd.isna(iqr) or iqr == 0:
            return pd.Series(False, index=self.current.index)

        lower = q1 - factor * iqr
        upper = q3 + factor * iqr
        return ((values < lower) | (values > upper)).fillna(False)

    def handle_outliers_iqr(
        self,
        column: str,
        factor: float = 1.5,
        action: str = "flag",
        justification: str = "",
    ) -> int:
        mask = self.iqr_mask(column, factor=factor)
        count = int(mask.sum())
        before_rows = len(self.current)
        reason_note = f", uzasadnienie='{justification.strip()}'" if justification.strip() else ""

        if action == "flag":
            flag_col = f"{column}_outlier_iqr"
            self.current[flag_col] = mask
            self._record(
                "Oznaczenie outlierów (IQR)",
                f"kolumna={column}, k={factor}, wykryto={count}, flaga={flag_col}{reason_note}",
                before_rows,
                len(self.current),
            )
            return count

        if action == "clip":
            values = self._numeric_values(column)
            valid = values.dropna()
            q1, q3 = valid.quantile([0.25, 0.75])
            iqr = q3 - q1
            if not pd.isna(iqr) and iqr > 0:
                lower = q1 - factor * iqr
                upper = q3 + factor * iqr
                self.current[column] = values.clip(lower=lower, upper=upper)
            self._record(
                "Przycięcie outlierów (IQR)",
                f"kolumna={column}, k={factor}, przycięto={count}{reason_note}",
                before_rows,
                len(self.current),
            )
            return count

        if action == "drop":
            self.current = self.current.loc[~mask].copy()
            self._record(
                "Usunięcie outlierów (IQR)",
                f"kolumna={column}, k={factor}, usunięto={count}{reason_note}",
                before_rows,
                len(self.current),
            )
            return count

        raise ValueError("Niepoprawna akcja dla outlierów. Wybierz 'flag', 'clip' lub 'drop'.")

    def reset(self) -> None:
        before_rows = len(self.current)
        self.current = self.raw.copy(deep=True)
        self._record("Reset do danych surowych", f"plik={self.source_name}", before_rows, len(self.current))

    def export_cleaned_csv(self, output_path: Path | str) -> Path:
        target = Path(output_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        self.current.to_csv(target, index=False)
        return target

    def export_audit_report(self, output_path: Path | str) -> Path:
        target = Path(output_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "RAPORT ZMIAN (AUDIT LOG)",
            f"Źródło: {self.source_name}",
            f"Aktualny rozmiar: {self.current.shape[0]} wierszy x {self.current.shape[1]} kolumn",
            "-" * 60,
        ]
        lines.extend(self.audit_log if self.audit_log else ["Brak zarejestrowanych operacji."])
        target.write_text("\n".join(lines), encoding="utf-8")
        return target