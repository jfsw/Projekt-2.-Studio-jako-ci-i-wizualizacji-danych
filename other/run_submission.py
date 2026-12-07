from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.session import DataSession
from src.visuals import export_figure, histogram_figure, scatter_figure


SOURCE = ROOT / "data" / "california_housing_projekt2.csv"
OUTPUT = ROOT / "results" / "lab9"


def main() -> None:
    if not SOURCE.is_file():
        raise FileNotFoundError(f"Brak zbioru wejściowego: {SOURCE}")

    session = DataSession.from_csv(SOURCE)
    session.drop_exact_duplicates()
    session.coerce_invalid_numeric("MedInc")
    session.coerce_invalid_numeric("HouseAge")
    session.handle_missing("MedInc", strategy="median")
    session.apply_range_rule("MedInc", min_val=0, action="filter")
    session.apply_range_rule("HouseAge", min_val=0, max_val=120, action="filter")
    session.handle_outliers_iqr(
        "MedInc",
        factor=1.5,
        action="flag",
        justification="Outliery pozostawiono do interpretacji; nie są automatycznie usuwane.",
    )

    session.export_cleaned_csv(OUTPUT / "cleaned.csv")
    session.export_audit_report(OUTPUT / "audit_report.txt")
    export_figure(histogram_figure(session, "MedInc"), OUTPUT / "hist_MedInc.png")
    export_figure(
        scatter_figure(session, "AveRooms", "AveBedrms"),
        OUTPUT / "scatter_AveRooms_AveBedrms.pdf",
    )

    print(f"Zapisano pliki wynikowe w: {OUTPUT}")
    print(f"Pozostało rekordów: {len(session.current)}")


if __name__ == "__main__":
    main()