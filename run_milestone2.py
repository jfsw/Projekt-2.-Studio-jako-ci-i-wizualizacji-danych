from pathlib import Path
from src.session import DataSession
from src.visuals import (
    barplot_figure,
    boxplot_figure,
    correlation_matrix,
    histogram_figure,
    save_figure,
    scatter_figure,
)

def generate_set(session: DataSession, tag: str, out_dir: Path) -> None:
    num_cols = session.current.select_dtypes(include="number").columns.tolist()
    col_a = num_cols[0]
    col_b = num_cols[1] if len(num_cols) > 1 else num_cols[0]

    save_figure(histogram_figure(session, col_a, label_suffix=tag), out_dir / f"hist_{col_a}_{tag}.png")
    save_figure(scatter_figure(session, col_a, col_b, label_suffix=tag), out_dir / f"scatter_{col_a}_{col_b}_{tag}.png")
    save_figure(boxplot_figure(session, col_a, label_suffix=tag), out_dir / f"box_{col_a}_{tag}.png")
    save_figure(barplot_figure(session, col_a, top_n=8, label_suffix=tag), out_dir / f"bar_{col_a}_{tag}.png")

    corr = correlation_matrix(session)
    print(f"\n--- KORELACJA ({tag}) ---")
    print(corr.round(2))


if __name__ == "__main__":
    out_dir = Path("results/lab7")
    session = DataSession.from_csv(Path("data/california_housing_projekt2.csv"))

    generate_set(session, "before", out_dir)

    # Example cleaning before "after" comparison
    session.drop_exact_duplicates()
    first_num = session.current.select_dtypes(include="number").columns[0]
    session.handle_missing_values(first_num, strategy="median")

    generate_set(session, "after", out_dir)