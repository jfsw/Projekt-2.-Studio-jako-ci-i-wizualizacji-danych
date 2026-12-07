from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
import pandas as pd
import seaborn as sns

from src.session import DataSession


def _numeric_series(df: pd.DataFrame, column: str, allow_constant: bool = False) -> pd.Series:
    if column not in df.columns:
        raise ValueError(f"Kolumna '{column}' nie istnieje w zbiorze danych.")
    values = pd.to_numeric(df[column], errors="coerce")
    invalid = df[column].notna() & values.isna()
    if invalid.any():
        raise ValueError(f"Kolumna '{column}' zawiera niepoprawne wartości liczbowe.")
    s = values.dropna()
    if s.empty:
        raise ValueError(f"Kolumna '{column}' nie zawiera poprawnych danych liczbowych.")
    if not allow_constant and s.nunique() <= 1:
        raise ValueError(f"Kolumna '{column}' jest stała (brak zmienności) dla tego wykresu.")
    return s


def histogram_figure(session: DataSession, column: str, bins: int | str = "auto", label_suffix: str = "") -> Figure:
    data = _numeric_series(session.current, column, allow_constant=False)
    fig = Figure(figsize=(7, 4), dpi=100)
    ax = fig.add_subplot()
    sns.histplot(data=data, bins=bins, kde=False, edgecolor="white", ax=ax)
    title_suffix = f" ({label_suffix})" if label_suffix else ""
    ax.set(
        title=f"Histogram: {column}{title_suffix}",
        xlabel=column,
        ylabel="Liczba rekordów",
    )
    fig.tight_layout()
    return fig


def scatter_figure(session: DataSession, x_col: str, y_col: str, label_suffix: str = "") -> Figure:
    if x_col not in session.current.columns or y_col not in session.current.columns:
        raise ValueError("Wybierz istniejące kolumny dla obu osi wykresu punktowego.")
    if x_col == y_col:
        raise ValueError("Wybierz dwie różne kolumny dla osi X i Y na wykresie punktowym.")
    x_values = _numeric_series(session.current, x_col)
    y_values = _numeric_series(session.current, y_col)
    df_num = pd.concat([x_values.rename("x"), y_values.rename("y")], axis=1).dropna()
    if df_num.empty:
        raise ValueError(f"Brak wspólnych danych liczbowych dla '{x_col}' i '{y_col}'.")

    fig = Figure(figsize=(7, 4), dpi=100)
    ax = fig.add_subplot()
    sns.scatterplot(data=df_num, x="x", y="y", alpha=0.6, ax=ax)
    title_suffix = f" ({label_suffix})" if label_suffix else ""
    ax.set(
        title=f"Wykres punktowy: {y_col} vs {x_col}{title_suffix}",
        xlabel=x_col,
        ylabel=y_col,
    )
    fig.tight_layout()
    return fig


def boxplot_figure(session: DataSession, value_col: str, group_col: str | None = None, label_suffix: str = "") -> Figure:
    val_s = _numeric_series(session.current, value_col, allow_constant=True)
    fig = Figure(figsize=(7, 4), dpi=100)
    ax = fig.add_subplot()
    title_suffix = f" ({label_suffix})" if label_suffix else ""

    if group_col:
        if group_col not in session.current.columns:
            raise ValueError(f"Kolumna grupująca '{group_col}' nie istnieje.")
        plot_df = pd.DataFrame({
            value_col: val_s,
            group_col: session.current[group_col],
        }).dropna()
        if plot_df.empty or plot_df[value_col].dropna().empty:
            raise ValueError(f"Brak danych liczbowych w kolumnie '{value_col}'.")
        if plot_df[group_col].nunique() > 20:
            raise ValueError(f"Kolumna '{group_col}' ma zbyt wiele kategorii ({plot_df[group_col].nunique()}) dla wykresu pudełkowego.")
        sns.boxplot(data=plot_df, x=group_col, y=value_col, ax=ax)
        ax.tick_params(axis="x", rotation=30)
        ax.set(title=f"Wykres pudełkowy: {value_col} wg {group_col}{title_suffix}", xlabel=group_col, ylabel=value_col)
    else:
        clean_vals = val_s.dropna()
        if clean_vals.empty:
            raise ValueError(f"Kolumna '{value_col}' nie zawiera danych liczbowych.")
        sns.boxplot(y=clean_vals, ax=ax)
        ax.set(title=f"Wykres pudełkowy: {value_col}{title_suffix}", ylabel=value_col)

    fig.tight_layout()
    return fig


def barplot_figure(session: DataSession, category_col: str, value_col: str | None = None, top_n: int = 10, label_suffix: str = "") -> Figure:
    if category_col not in session.current.columns:
        raise ValueError(f"Kolumna '{category_col}' nie istnieje.")
    if top_n < 1:
        raise ValueError("Liczba kategorii (top_n) musi być co najmniej równa 1.")

    fig = Figure(figsize=(7, 4), dpi=100)
    ax = fig.add_subplot()
    title_suffix = f" ({label_suffix})" if label_suffix else ""

    if value_col:
        num_s = _numeric_series(session.current, value_col, allow_constant=True)
        df_sub = pd.DataFrame({"cat": session.current[category_col], "val": num_s}).dropna()
        if df_sub.empty:
            raise ValueError(f"Brak poprawnych par dla '{category_col}' i '{value_col}'.")
        top_cats = df_sub["cat"].value_counts().head(top_n).index
        agg_df = (
            df_sub[df_sub["cat"].isin(top_cats)]
            .groupby("cat", observed=False)["val"]
            .mean()
            .reset_index()
        )
        sns.barplot(data=agg_df, x="cat", y="val", ax=ax)
        ax.set(
            title=f"Średnia {value_col} wg {category_col} (top {top_n}){title_suffix}",
            xlabel=category_col,
            ylabel=f"Średnia: {value_col}",
        )
    else:
        counts = session.current[category_col].value_counts(dropna=True).head(top_n)
        if counts.empty:
            raise ValueError(f"Kolumna '{category_col}' nie zawiera wartości do zliczenia.")
        sns.barplot(x=counts.index.astype(str), y=counts.values, ax=ax)
        ax.set(
            title=f"Liczebność kategorii: {category_col} (top {top_n}){title_suffix}",
            xlabel=category_col,
            ylabel="Liczba rekordów",
        )

    ax.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    return fig


def correlation_matrix(session: DataSession, method: str = "pearson") -> pd.DataFrame:
    num_df = session.current.select_dtypes(include="number")
    if num_df.shape[1] < 2:
        raise ValueError("Potrzeba co najmniej dwóch kolumn liczbowych do obliczenia korelacji.")
    return num_df.corr(method=method)


def save_figure(fig: Figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150)
    plt.close(fig)


def export_figure(fig: Figure, output_path: Path | str, close_after: bool = False) -> Path:
    target = Path(output_path)
    allowed_exts = {".png", ".pdf", ".svg"}
    extension = target.suffix.lower()
    if extension not in allowed_exts:
        raise ValueError(f"Nieobsługiwany format wykresu '{extension}'. Dozwolone: PNG, PDF, SVG.")

    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=150)
    if close_after:
        plt.close(fig)
    return target


def correlation_table(session: DataSession, method: str = "pearson") -> pd.DataFrame:
    return correlation_matrix(session, method=method)