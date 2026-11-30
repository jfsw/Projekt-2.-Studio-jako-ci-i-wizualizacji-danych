import tkinter as tk
from src.app_gui import DataQualityApp


def main() -> None:
    root = tk.Tk()
    root.geometry("1150x720")
    DataQualityApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()