from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from src.session import DataSession
from src.visuals import (
    barplot_figure,
    boxplot_figure,
    histogram_figure,
    scatter_figure,
)


class DataQualityApp(ttk.Frame):
    def __init__(self, master: tk.Tk) -> None:
        super().__init__(master, padding=10)
        self.master = master
        self.master.title("Studio jakości i wizualizacji danych")
        self.pack(fill="both", expand=True)

        self.session: DataSession | None = None
        self.canvas_widget: tk.Widget | None = None

        self._build_ui()

    def _build_ui(self) -> None:
        top_bar = ttk.Frame(self)
        top_bar.pack(fill="x", pady=(0, 8))

        ttk.Button(top_bar, text="Wczytaj CSV", command=self.on_load_csv).pack(side="left")
        ttk.Button(top_bar, text="Reset do surowych", command=self.on_reset).pack(side="left", padx=6)
        self.status_var = tk.StringVar(value="Brak wczytanego pliku.")
        ttk.Label(top_bar, textvariable=self.status_var).pack(side="left", padx=10)

        main_pane = ttk.PanedWindow(self, orient="horizontal")
        main_pane.pack(fill="both", expand=True)

        left_panel = ttk.Frame(main_pane, padding=6)
        right_panel = ttk.Frame(main_pane, padding=6)
        main_pane.add(left_panel, weight=1)
        main_pane.add(right_panel, weight=2)

        # Profile & audit log area
        ttk.Label(left_panel, text="Profil danych i dziennik zmian").pack(anchor="w")
        self.info_text = tk.Text(left_panel, height=22, width=48, state="disabled")
        self.info_text.pack(fill="both", expand=True, pady=(4, 8))

        # Cleaning controls
        clean_box = ttk.LabelFrame(left_panel, text="Czyszczenie", padding=6)
        clean_box.pack(fill="x")
        ttk.Button(clean_box, text="Usuń pełne duplikaty", command=self.on_drop_duplicates).pack(side="left")

        # Chart controls
        chart_ctrl = ttk.LabelFrame(right_panel, text="Wizualizacja", padding=6)
        chart_ctrl.pack(fill="x")

        ttk.Label(chart_ctrl, text="Typ:").grid(row=0, column=0, padx=4)
        self.chart_type_var = tk.StringVar(value="histogram")
        self.chart_combo = ttk.Combobox(
            chart_ctrl,
            textvariable=self.chart_type_var,
            values=["histogram", "scatter", "boxplot", "barplot"],
            state="readonly",
            width=14,
        )
        self.chart_combo.grid(row=0, column=1, padx=4)
        self.chart_combo.bind("<<ComboboxSelected>>", lambda _e: self._refresh_column_choices())

        ttk.Label(chart_ctrl, text="Kolumna 1:").grid(row=0, column=2, padx=4)
        self.col1_var = tk.StringVar()
        self.col1_combo = ttk.Combobox(chart_ctrl, textvariable=self.col1_var, state="readonly", width=18)
        self.col1_combo.grid(row=0, column=3, padx=4)

        ttk.Label(chart_ctrl, text="Kolumna 2:").grid(row=0, column=4, padx=4)
        self.col2_var = tk.StringVar()
        self.col2_combo = ttk.Combobox(chart_ctrl, textvariable=self.col2_var, state="readonly", width=18)
        self.col2_combo.grid(row=0, column=5, padx=4)

        ttk.Button(chart_ctrl, text="Rysuj wykres", command=self.on_plot).grid(row=0, column=6, padx=6)

        self.chart_frame = ttk.Frame(right_panel)
        self.chart_frame.pack(fill="both", expand=True, pady=(8, 0))

    def on_load_csv(self) -> None:
        file_str = filedialog.askopenfilename(
            title="Wybierz plik CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if not file_str:
            return
        try:
            self.session = DataSession.from_csv(Path(file_str))
            self._refresh_all()
        except Exception as exc:
            messagebox.showerror("Błąd wczytywania", f"Nie udało się wczytać pliku:\n{exc}")

    def on_drop_duplicates(self) -> None:
        if self.session is None:
            messagebox.showwarning("Brak danych", "Najpierw wczytaj plik CSV.")
            return
        try:
            self.session.drop_exact_duplicates()
            self._refresh_all()
        except Exception as exc:
            messagebox.showerror("Błąd operacji", str(exc))

    def on_reset(self) -> None:
        if self.session is None:
            return
        self.session.reset()
        self._refresh_all()

    def _refresh_all(self) -> None:
        if self.session is None:
            return
        rows, cols = self.session.current.shape
        self.status_var.set(f"Rekordy: {rows} | Kolumny: {cols}")
        self._refresh_column_choices()
        self._refresh_info_text()

    def _refresh_column_choices(self) -> None:
        if self.session is None:
            self.col1_combo["values"] = []
            self.col2_combo["values"] = []
            return

        df = self.session.current
        num_cols = df.select_dtypes(include="number").columns.tolist()
        all_cols = df.columns.tolist()
        chart_type = self.chart_type_var.get()

        if chart_type in ("histogram", "boxplot"):
            c1_values = num_cols
            c2_values = [""] + all_cols if chart_type == "boxplot" else []
        elif chart_type == "scatter":
            c1_values = num_cols
            c2_values = num_cols
        else:  # barplot
            c1_values = all_cols
            c2_values = [""] + num_cols

        self.col1_combo["values"] = c1_values
        self.col2_combo["values"] = c2_values

        if c1_values and self.col1_var.get() not in c1_values:
            self.col1_var.set(c1_values[0])
        elif not c1_values:
            self.col1_var.set("")

        if self.col2_var.get() not in c2_values:
            self.col2_var.set(c2_values[0] if c2_values else "")

    def _refresh_info_text(self) -> None:
        if self.session is None:
            return
        prof_str = self.session.profile().to_string()
        log_str = "\n".join(f"- {entry}" for entry in self.session.audit_log) or "(brak wpisów)"
        content = f"=== PROFIL ===\n{prof_str}\n\n=== DZIENNIK ZMIAN ===\n{log_str}"

        self.info_text.configure(state="normal")
        self.info_text.delete("1.0", "end")
        self.info_text.insert("1.0", content)
        self.info_text.configure(state="disabled")

    def on_plot(self) -> None:
        if self.session is None:
            messagebox.showwarning("Brak danych", "Najpierw wczytaj plik CSV.")
            return

        chart_type = self.chart_type_var.get()
        col1 = self.col1_var.get().strip()
        col2 = self.col2_var.get().strip() or None

        try:
            if not col1:
                raise ValueError("Wybierz poprawną kolumnę przed narysowaniem wykresu.")

            if chart_type == "histogram":
                fig = histogram_figure(self.session, col1)
            elif chart_type == "scatter":
                if not col2:
                    raise ValueError("Wykres punktowy wymaga wybrania dwóch kolumn liczbowych.")
                fig = scatter_figure(self.session, col1, col2)
            elif chart_type == "boxplot":
                fig = boxplot_figure(self.session, col1, group_col=col2)
            elif chart_type == "barplot":
                fig = barplot_figure(self.session, col1, value_col=col2)
            else:
                raise ValueError(f"Nieobsługiwany typ wykresu: {chart_type}")

            self._embed_figure(fig)
        except Exception as exc:
            messagebox.showerror("Błąd wizualizacji", str(exc))

    def _embed_figure(self, fig) -> None:
        if self.canvas_widget is not None:
            self.canvas_widget.destroy()
            self.canvas_widget = None

        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        widget = canvas.get_tk_widget()
        widget.pack(fill="both", expand=True)
        self.canvas_widget = widget