from dataclasses import dataclass, field
from pathlib import Path
import pandas as pd

@dataclass
class DataSession:
    raw: pd.DataFrame
    current: pd.DataFrame = field(init=False)
    audit_log: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.current = self.raw.copy(deep=True)

    @classmethod
    def from_csv(cls, path: Path) -> "DataSession":
        # sep=None automatically detects comma, semicolon, etc. using Python engine
        frame = pd.read_csv(path, sep=None, engine="python")
        if frame.empty:
            raise ValueError("Plik nie zawiera rekordów")
        return cls(frame)

    def profile(self) -> pd.DataFrame:
        """Generates the data profile required for Lab 6."""
        return pd.DataFrame({
            "dtype": self.current.dtypes.astype(str),
            "missing": self.current.isna().sum(),
            "missing_pct": self.current.isna().mean().mul(100).round(2),
            "unique": self.current.nunique(dropna=True),
        })

    def drop_exact_duplicates(self) -> int:
        before = len(self.current)
        self.current = self.current.drop_duplicates().copy()
        removed = before - len(self.current)
        self.audit_log.append(f"Usunięto pełne duplikaty: {removed}")
        return removed

    def handle_missing_values(self, column: str, strategy: str, fill_value=None) -> None:
        """Strategies: 'drop', 'mean', 'median', 'constant'"""
        before_missing = self.current[column].isna().sum()
        if before_missing == 0:
            return

        if strategy == "drop":
            self.current = self.current.dropna(subset=[column]).copy()
            self.audit_log.append(f"Usunięto wiersze z brakami w kolumnie '{column}': {before_missing}")
        elif strategy == "mean":
            val = self.current[column].mean()
            self.current[column] = self.current[column].fillna(val)
            self.audit_log.append(f"Uzupełniono braki w '{column}' średnią ({val:.2f})")
        elif strategy == "median":
            val = self.current[column].median()
            self.current[column] = self.current[column].fillna(val)
            self.audit_log.append(f"Uzupełniono braki w '{column}' medianą ({val})")
        elif strategy == "constant":
            self.current[column] = self.current[column].fillna(fill_value)
            self.audit_log.append(f"Uzupełniono braki w '{column}' stałą: {fill_value}")

    def iqr_mask(self, column: str, factor: float = 1.5) -> pd.Series:
        values = pd.to_numeric(self.current[column], errors="coerce")
        q1, q3 = values.quantile([0.25, 0.75])
        iqr = q3 - q1
        if pd.isna(iqr) or iqr == 0:
            return pd.Series(False, index=self.current.index)
        return (values < q1 - factor * iqr) | (values > q3 + factor * iqr)

    def apply_range_rule(self, column: str, min_val=None, velvety=None, action="flag") -> int:
        """Validates or filters values outside a specific acceptable range."""
        s = pd.to_numeric(self.current[column], errors="coerce")
        mask = pd.Series(False, index=self.current.index)
        if min_val is not None:
            mask |= (s < min_val)
        if velvety is not None:
            mask |= (s > velvety)
        
        count = mask.sum()
        if count > 0 and action == "drop":
            self.current = self.current[~mask].copy()
            self.audit_log.append(f"Usunięto {count} rekordów spoza zakresu w kolumnie '{column}'")
        elif count > 0:
            self.audit_log.append(f"Wykryto {count} rekordów spoza zakresu w kolumnie '{column}' (oznaczone/pominięte)")
        return count

    def reset(self) -> None:
        self.current = self.raw.copy(deep=True)
        self.audit_log.append("Przywrócono dane surowe")