import tkinter as tk
from pathlib import Path

import pandas as pd
import pytest

from src.app_gui import DataQualityApp
from src.session import DataSession
from src.visuals import (
    barplot_figure,
    boxplot_figure,
    correlation_matrix,
    export_figure,
    histogram_figure,
    scatter_figure,
)


def test_gui_renders_profile_preview_and_chart_choices():
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        pytest.skip(f"Tk display is unavailable: {exc}")

    root.withdraw()
    app = DataQualityApp(root)
    app.session = DataSession(
        pd.DataFrame(
            {
                "rooms": [1.0, 2.0, 3.0],
                "price": [10.0, 20.0, 30.0],
                "zone": ["north", "south", "north"],
            }
        )
    )
    app._refresh_all()

    profile_text = app.info_text.get("1.0", "end")
    assert "STATYSTYKI OPISOWE" in profile_text
    assert "Pełne duplikaty: 0" in profile_text
    assert len(app.preview_tree.get_children()) == 3
    assert app.col1_combo["values"] == ("rooms", "price")

    app.destroy()
    root.destroy()


def test_visualizations_validate_columns_and_generate_all_required_types():
    session = DataSession(
        pd.DataFrame(
            {
                "x": [1, 2, 3, 4],
                "y": [2, 4, 6, 8],
                "group": ["a", "a", "b", "b"],
            }
        )
    )

    figures = [
        histogram_figure(session, "x"),
        scatter_figure(session, "x", "y"),
        boxplot_figure(session, "y", group_col="group"),
        barplot_figure(session, "group"),
    ]
    assert all(fig.axes for fig in figures)
    assert correlation_matrix(session).loc["x", "y"] == pytest.approx(1.0)

    for fig in figures:
        import matplotlib.pyplot as plt

        plt.close(fig)


def test_invalid_or_constant_plot_columns_are_rejected():
    session = DataSession(
        pd.DataFrame(
            {
                "constant": [1, 1, 1],
                "label": ["a", "b", "c"],
                "value": [1, 2, 3],
            }
        )
    )

    with pytest.raises(ValueError, match="stała"):
        histogram_figure(session, "constant")
    with pytest.raises(ValueError, match="niepoprawne wartości"):
        scatter_figure(session, "label", "value")


@pytest.mark.parametrize(
    ("extension", "signature"),
    [
        (".png", b"\x89PNG\r\n\x1a\n"),
        (".pdf", b"%PDF"),
        (".svg", b"<?xml"),
    ],
)
def test_csv_and_chart_exports_can_be_reopened(tmp_path, extension, signature):
    session = DataSession(
        pd.DataFrame(
            {
                "x": [1, 2, 3],
                "y": [2, 4, 6],
            }
        )
    )
    csv_path = session.export_cleaned_csv(tmp_path / "cleaned.csv")
    reloaded = DataSession.from_csv(csv_path)
    pd.testing.assert_frame_equal(reloaded.current, session.current)

    output = tmp_path / f"chart{extension}"
    export_figure(histogram_figure(session, "x"), output)
    assert output.read_bytes().startswith(signature)


def test_export_rejects_unsupported_chart_extension(tmp_path):
    session = DataSession(pd.DataFrame({"x": [1, 2, 3]}))
    with pytest.raises(ValueError, match="Nieobsługiwany format"):
        export_figure(histogram_figure(session, "x"), Path(tmp_path / "chart.jpg"))