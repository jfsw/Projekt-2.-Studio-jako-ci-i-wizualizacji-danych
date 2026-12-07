from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import pandas as pd

from src.session import DataSession
from src.visuals import (
    barplot_figure,
    boxplot_figure,
    correlation_table,
    export_figure,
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
        self.current_fig: Figure | None = None
        self.canvas_widget: tk.Widget | None = None

        self._build_ui()

    def _build_ui(self) -> None:
        toolbar = ttk.Frame(self)
        toolbar.pack(fill="x", pady=(0, 8))

        ttk.Button(toolbar, text="Wczytaj CSV", command=self.on_load_csv).pack(side="left")
        ttk.Button(toolbar, text="Reset do surowych", command=self.on_reset).pack(side="left", padx=4)
        ttk.Button(toolbar, text="Eksportuj CSV", command=self.on_export_csv).pack(side="left", padx=4)
        ttk.Button(toolbar, text="Eksportuj raport", command=self.on_export_report).pack(side="left", padx=4)
        ttk.Button(toolbar, text="Eksportuj wykres (PNG/PDF/SVG)", command=self.on_export_chart).pack(side="left", padx=4)

        self.status_var = tk.StringVar(value="Brak wczytanego zbioru danych.")
        ttk.Label(toolbar, textvariable=self.status_var).pack(side="left", padx=12)

        pane = ttk.PanedWindow(self, orient="horizontal")
        pane.pack(fill="both", expand=True)

        left = ttk.Frame(pane, padding=6)
        right = ttk.Frame(pane, padding=6)
        pane.add(left, weight=1)
        pane.add(right, weight=2)

        # Cleaning panel
        clean_frame = ttk.LabelFrame(left, text="Czyszczenie i reguły jakości", padding=8)
        clean_frame.pack(fill="x", pady=(0, 8))

        ttk.Button(clean_frame, text="Usuń pełne duplikaty", command=self.on_drop_duplicates).grid(
            row=0, column=0, columnspan=2, sticky="ew", pady=(0, 6)
        )

        ttk.Label(clean_frame, text="Kolumna:").grid(row=1, column=0, sticky="w", pady=2)
        self.clean_col_var = tk.StringVar()
        self.clean_col_combo = ttk.Combobox(clean_frame, textvariable=self.clean_col_var, state="readonly", width=20)
        self.clean_col_combo.grid(row=1, column=1, sticky="ew", pady=2)

        ttk.Label(clean_frame, text="Braki (strategia):").grid(row=2, column=0, sticky="w", pady=2)
        self.missing_strat_var = tk.StringVar(value="median")
        ttk.Combobox(
            clean_frame,
            textvariable=self.missing_strat_var,
            values=["median", "mean", "most_frequent", "drop"],
            state="readonly",
            width=20,
        ).grid(row=2, column=1, sticky="ew", pady=2)
        ttk.Button(clean_frame, text="Zastosuj braki", command=self.on_handle_missing).grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(2, 6)
        )
        ttk.Button(clean_frame, text="Błędne liczby jako braki", command=self.on_coerce_invalid).grid(
            row=3, column=2, sticky="ew", padx=(4, 0), pady=(2, 6)
        )

        ttk.Label(clean_frame, text="Min / Max zakres:").grid(row=4, column=0, sticky="w", pady=2)
        bounds_box = ttk.Frame(clean_frame)
        bounds_box.grid(row=4, column=1, sticky="ew", pady=2)
        self.min_entry = ttk.Entry(bounds_box, width=9)
        self.min_entry.pack(side="left", padx=(0, 4))
        self.max_entry = ttk.Entry(bounds_box, width=9)
        self.max_entry.pack(side="left")

        self.range_action_var = tk.StringVar(value="flag")
        ttk.Combobox(
            clean_frame,
            textvariable=self.range_action_var,
            values=["flag", "filter"],
            state="readonly",
            width=20,
        ).grid(row=5, column=1, sticky="ew", pady=2)
        ttk.Button(clean_frame, text="Zastosuj regułę zakresu", command=self.on_range_rule).grid(
            row=6, column=0, columnspan=2, sticky="ew", pady=(2, 6)
        )

        ttk.Label(clean_frame, text="IQR k / akcja:").grid(row=7, column=0, sticky="w", pady=2)
        iqr_box = ttk.Frame(clean_frame)
        iqr_box.grid(row=7, column=1, sticky="ew", pady=2)
        self.iqr_k_entry = ttk.Entry(iqr_box, width=7)
        self.iqr_k_entry.insert(0, "1.5")
        self.iqr_k_entry.pack(side="left", padx=(0, 4))
        self.iqr_action_var = tk.StringVar(value="flag")
        ttk.Combobox(
            iqr_box,
            textvariable=self.iqr_action_var,
            values=["flag", "clip", "drop"],
            state="readonly",
            width=10,
        ).pack(side="left")

        ttk.Label(clean_frame, text="Uzasadnienie:").grid(row=8, column=0, sticky="w", pady=2)
        self.iqr_reason_entry = ttk.Entry(clean_frame, width=20)
        self.iqr_reason_entry.grid(row=8, column=1, sticky="ew", pady=2)

        ttk.Button(clean_frame, text="Zastosuj IQR", command=self.on_iqr).grid(
            row=9, column=0, columnspan=2, sticky="ew", pady=(2, 0)
        )

        info_tabs = ttk.Notebook(left)
        info_tabs.pack(fill="both", expand=True)

        profile_tab = ttk.Frame(info_tabs, padding=4)
        preview_tab = ttk.Frame(info_tabs, padding=4)
        info_tabs.add(profile_tab, text="Profil i dziennik")
        info_tabs.add(preview_tab, text="Podgląd (pierwsze 100)")

        self.info_text = tk.Text(profile_tab, height=16, width=48, state="disabled", wrap="none")
        self.info_text.pack(fill="both", expand=True)
        self.preview_tree = ttk.Treeview(preview_tab, show="headings", height=12)
        preview_y = ttk.Scrollbar(preview_tab, orient="vertical", command=self.preview_tree.yview)
        preview_x = ttk.Scrollbar(preview_tab, orient="horizontal", command=self.preview_tree.xview)
        self.preview_tree.configure(yscrollcommand=preview_y.set, xscrollcommand=preview_x.set)
        self.preview_tree.grid(row=0, column=0, sticky="nsew")
        preview_y.grid(row=0, column=1, sticky="ns")
        preview_x.grid(row=1, column=0, sticky="ew")
        preview_tab.rowconfigure(0, weight=1)
        preview_tab.columnconfigure(0, weight=1)

        # Chart controls & preview
        chart_ctrl = ttk.LabelFrame(right, text="Wizualizacja i korelacja", padding=8)
        chart_ctrl.pack(fill="x")

        ttk.Label(chart_ctrl, text="Typ:").grid(row=0, column=0, padx=4)
        self.chart_type_var = tk.StringVar(value="histogram")
        chart_combo = ttk.Combobox(
            chart_ctrl,
            textvariable=self.chart_type_var,
            values=["histogram", "scatter", "boxplot", "barplot"],
            state="readonly",
            width=12,
        )
        chart_combo.grid(row=0, column=1, padx=4)
        chart_combo.bind("<<ComboboxSelected>>", lambda _e: self._refresh_column_choices())

        ttk.Label(chart_ctrl, text="Kolumna 1:").grid(row=0, column=2, padx=4)
        self.col1_var = tk.StringVar()
        self.col1_combo = ttk.Combobox(chart_ctrl, textvariable=self.col1_var, state="readonly", width=16)
        self.col1_combo.grid(row=0, column=3, padx=4)

        ttk.Label(chart_ctrl, text="Kolumna 2:").grid(row=0, column=4, padx=4)
        self.col2_var = tk.StringVar()
        self.col2_combo = ttk.Combobox(chart_ctrl, textvariable=self.col2_var, state="readonly", width=16)
        self.col2_combo.grid(row=0, column=5, padx=4)

        ttk.Button(chart_ctrl, text="Rysuj wykres", command=self.on_plot).grid(row=0, column=6, padx=4)
        ttk.Button(chart_ctrl, text="Korelacja", command=self.on_correlation).grid(row=0, column=7, padx=4)

        self.chart_frame = ttk.Frame(right)
        self.chart_frame.pack(fill="both", expand=True, pady=(8, 0))

    def _require_session(self) -> DataSession | None:
        if self.session is None:
            messagebox.showwarning("Brak danych", "Najpierw wczytaj plik CSV.")
            return None
        return self.session

    def _parse_optional_float(self, text: str, label: str) -> float | None:
        cleaned = text.strip().replace(",", ".")
        if not cleaned:
            return None
        try:
            return float(cleaned)
        except ValueError as exc:
            raise ValueError(f"Niepoprawna wartość liczbowa dla '{label}': '{text}'.") from exc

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
            messagebox.showerror("Błąd wczytywania", str(exc))

    def on_drop_duplicates(self) -> None:
        session = self._require_session()
        if not session:
            return
        try:
            removed = session.drop_exact_duplicates()
            self._refresh_all()
            messagebox.showinfo("Duplikaty", f"Usunięto pełnych duplikatów: {removed}")
        except Exception as exc:
            messagebox.showerror("Błąd operacji", str(exc))

    def on_handle_missing(self) -> None:
        session = self._require_session()
        if not session:
            return
        col = self.clean_col_var.get().strip()
        strat = self.missing_strat_var.get().strip()
        try:
            if not col:
                raise ValueError("Wybierz kolumnę do obsługi braków.")
            affected = session.handle_missing(col, strategy=strat)
            self._refresh_all()
            messagebox.showinfo("Braki danych", f"Przetworzono rekordów: {affected}")
        except Exception as exc:
            messagebox.showerror("Błąd obsługi braków", str(exc))

    def on_coerce_invalid(self) -> None:
        session = self._require_session()
        if not session:
            return
        col = self.clean_col_var.get().strip()
        try:
            if not col:
                raise ValueError("Wybierz kolumnę, w której chcesz oznaczyć błędne liczby.")
            affected = session.coerce_invalid_numeric(col)
            self._refresh_all()
            messagebox.showinfo("Błędne wartości", f"Oznaczono jako braki: {affected}")
        except Exception as exc:
            messagebox.showerror("Błąd walidacji", str(exc))

    def on_range_rule(self) -> None:
        session = self._require_session()
        if not session:
            return
        col = self.clean_col_var.get().strip()
        try:
            if not col:
                raise ValueError("Wybierz kolumnę dla reguły zakresu.")
            min_v = self._parse_optional_float(self.min_entry.get(), "Min")
            max_v = self._parse_optional_float(self.max_entry.get(), "Max")
            action = self.range_action_var.get().strip()
            affected = session.apply_range_rule(col, min_val=min_v, max_val=max_v, action=action)
            self._refresh_all()
            messagebox.showinfo("Reguła zakresu", f"Liczba rekordów dotkniętych regułą: {affected}")
        except Exception as exc:
            messagebox.showerror("Błąd reguły zakresu", str(exc))

    def on_iqr(self) -> None:
        session = self._require_session()
        if not session:
            return
        col = self.clean_col_var.get().strip()
        try:
            if not col:
                raise ValueError("Wybierz kolumnę dla reguły IQR.")
            factor = self._parse_optional_float(self.iqr_k_entry.get(), "IQR k")
            if factor is None:
                raise ValueError("Podaj współczynnik k dla IQR (np. 1.5).")
            action = self.iqr_action_var.get().strip()
            reason = self.iqr_reason_entry.get()
            affected = session.handle_outliers_iqr(col, factor=factor, action=action, justification=reason)
            self._refresh_all()
            messagebox.showinfo("Analiza IQR", f"Liczba rekordów objętych operacją: {affected}")
        except Exception as exc:
            messagebox.showerror("Błąd IQR", str(exc))

    def on_reset(self) -> None:
        session = self._require_session()
        if not session:
            return
        session.reset()
        self._refresh_all()

    def on_export_csv(self) -> None:
        session = self._require_session()
        if not session:
            return
        target = filedialog.asksaveasfilename(
            title="Zapisz oczyszczony CSV",
            defaultextension=".csv",
            initialfile="cleaned.csv",
            filetypes=[("CSV files", "*.csv")],
        )
        if not target:
            return
        try:
            saved = session.export_cleaned_csv(target)
            messagebox.showinfo("Eksport CSV", f"Zapisano plik:\n{saved}")
        except Exception as exc:
            messagebox.showerror("Błąd zapisu CSV", str(exc))

    def on_export_report(self) -> None:
        session = self._require_session()
        if not session:
            return
        target = filedialog.asksaveasfilename(
            title="Zapisz raport zmian",
            defaultextension=".txt",
            initialfile="audit_report.txt",
            filetypes=[("Text files", "*.txt"), ("Markdown files", "*.md")],
        )
        if not target:
            return
        try:
            saved = session.export_audit_report(target)
            messagebox.showinfo("Eksport raportu", f"Zapisano raport:\n{saved}")
        except Exception as exc:
            messagebox.showerror("Błąd zapisu raportu", str(exc))

    def on_export_chart(self) -> None:
        if self.current_fig is None:
            messagebox.showwarning("Brak wykresu", "Najpierw wygeneruj wykres przyciskiem 'Rysuj wykres'.")
            return
        target = filedialog.asksaveasfilename(
            title="Eksportuj wykres",
            defaultextension=".png",
            initialfile="wykres.png",
            filetypes=[
                ("PNG image", "*.png"),
                ("PDF document", "*.pdf"),
                ("SVG vector", "*.svg"),
            ],
        )
        if not target:
            return
        try:
            saved = export_figure(self.current_fig, target, close_after=False)
            messagebox.showinfo("Eksport wykresu", f"Zapisano wykres:\n{saved}")
        except Exception as exc:
            messagebox.showerror("Błąd eksportu wykresu", str(exc))

    def on_plot(self) -> None:
        session = self._require_session()
        if not session:
            return
        ctype = self.chart_type_var.get().strip()
        c1 = self.col1_var.get().strip()
        c2 = self.col2_var.get().strip() or None

        try:
            if not c1:
                raise ValueError("Wybierz poprawną kolumnę.")
            if ctype == "histogram":
                fig = histogram_figure(session, c1)
            elif ctype == "scatter":
                if not c2:
                    raise ValueError("Wykres punktowy wymaga wyboru kolumny 2 (oś Y).")
                fig = scatter_figure(session, c1, c2)
            elif ctype == "boxplot":
                fig = boxplot_figure(session, c1, group_col=c2)
            elif ctype == "barplot":
                fig = barplot_figure(session, c1, value_col=c2)
            else:
                raise ValueError(f"Nieznany typ wykresu: {ctype}")

            self._embed_figure(fig)
        except Exception as exc:
            messagebox.showerror("Błąd wizualizacji", str(exc))

    def on_correlation(self) -> None:
        session = self._require_session()
        if not session:
            return
        try:
            corr = correlation_matrix(session)
            self._show_text_in_info(f"=== KORELACJA (PEARSON) ===\n{corr.to_string()}\n\nUwaga: korelacja nie oznacza przyczynowości.")
        except Exception as exc:
            messagebox.showerror("Błąd korelacji", str(exc))

    def _embed_figure(self, fig: Figure) -> None:
        if self.canvas_widget is not None:
            self.canvas_widget.destroy()
            self.canvas_widget = None

        self.current_fig = fig
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        widget = canvas.get_tk_widget()
        widget.pack(fill="both", expand=True)
        self.canvas_widget = widget

    def _refresh_all(self) -> None:
        if self.session is None:
            return
        rows, cols = self.session.current.shape
        self.status_var.set(f"Plik: {self.session.source_name} | Rekordy: {rows} | Kolumny: {cols}")

        all_cols = self.session.current.columns.tolist()
        self.clean_col_combo["values"] = all_cols
        if all_cols and self.clean_col_var.get() not in all_cols:
            self.clean_col_var.set(all_cols[0])
        elif not all_cols:
            self.clean_col_var.set("")

        self._refresh_column_choices()
        profile = self.session.profile()
        stats = self.session.summary_stats()
        duplicate_count = int(self.session.current.duplicated().sum())
        self._refresh_preview(self.session.current.head(100))
        stats_text = stats.to_string() if not stats.empty else "(brak statystyk dla pustego zbioru)"
        log_str = "\n".join(f"- {item}" for item in self.session.audit_log) or "(brak wpisów)"
        self._show_text_in_info(
            f"=== ROZMIAR ===\nRekordy: {rows} | Kolumny: {cols} | Pełne duplikaty: {duplicate_count}"
            f"\n\n=== PROFIL ===\n{profile.to_string()}"
            f"\n\n=== STATYSTYKI OPISOWE ===\n{stats_text}"
            f"\n\n=== DZIENNIK ZMIAN ===\n{log_str}"
        )

    def _refresh_preview(self, frame) -> None:
        self.preview_tree.delete(*self.preview_tree.get_children())
        columns = [str(column) for column in frame.columns]
        self.preview_tree["columns"] = columns
        for column in columns:
            self.preview_tree.heading(column, text=column)
            self.preview_tree.column(column, width=120, minwidth=80, stretch=False)
        for _, row in frame.iterrows():
            values = ["" if pd.isna(value) else str(value) for value in row.tolist()]
            self.preview_tree.insert("", "end", values=values)

    def _refresh_column_choices(self) -> None:
        if self.session is None:
            self.col1_combo["values"] = []
            self.col2_combo["values"] = []
            return

        df = self.session.current
        num_cols = df.select_dtypes(include="number").columns.tolist()
        all_cols = df.columns.tolist()
        ctype = self.chart_type_var.get()

        if ctype in ("histogram", "boxplot"):
            c1_vals = num_cols
            c2_vals = [""] + all_cols if ctype == "boxplot" else []
        elif ctype == "scatter":
            c1_vals = num_cols
            c2_vals = num_cols
        else:  # barplot
            c1_vals = all_cols
            c2_vals = [""] + num_cols

        self.col1_combo["values"] = c1_vals
        self.col2_combo["values"] = c2_vals

        if c1_vals and self.col1_var.get() not in c1_vals:
            self.col1_var.set(c1_vals[0])
        elif not c1_vals:
            self.col1_var.set("")

        if self.col2_var.get() not in c2_vals:
            self.col2_var.set(c2_vals[0] if c2_vals else "")

    def _show_text_in_info(self, text: str) -> None:
        self.info_text.configure(state="normal")
        self.info_text.delete("1.0", "end")
        self.info_text.insert("1.0", text)
        self.info_text.configure(state="disabled")