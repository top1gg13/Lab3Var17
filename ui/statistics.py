import tkinter as tk

from logic.statistics import empty_statistics, load_statistics
from ui import ACCENT_BLUE


BACKGROUND = "#F4F1E9"


# Показывает статистику по трём уровням.
class StatisticsScreen(tk.Frame):
    # Загружает результаты и выводит их текстом.
    def __init__(self, parent):
        super().__init__(parent, bg=BACKGROUND)
        self.message = ""
        try:
            self.statistics = load_statistics()
        except (OSError, ValueError):
            self.statistics = empty_statistics()
            self.message = "Не удалось прочитать статистику."
        else:
            if not any(played for played, _ in self.statistics.values()):
                self.message = (
                    "Вы ещё не сыграли ни одной партии.\n"
                    "Лучшее время появится после первой победы."
                )

        if self.message:
            tk.Label(
                self, text=self.message, font=("Arial", 13),
                bg=BACKGROUND, fg="#515C74", anchor="w",
                justify="left", wraplength=410,
            ).pack(fill="x", pady=(0, 12))

        for level, (played, best) in self.statistics.items():
            section = tk.Frame(self, bg=BACKGROUND)
            section.pack(fill="x", pady=(0, 13))
            section.grid_columnconfigure(0, weight=1)
            tk.Label(
                section, text=level, font=("Arial", 15, "bold"),
                bg=BACKGROUND, fg=ACCENT_BLUE,
            ).grid(row=0, column=0, sticky="w", pady=(0, 3))

            best_time = "—" if best is None else "{:02d}:{:02d}".format(*divmod(best, 60))
            for row, (title, value) in enumerate(
                (("Сыграно", played), ("Лучшее время", best_time)), start=1,
            ):
                tk.Label(
                    section, text=title, font=("Arial", 14),
                    bg=BACKGROUND, fg="#202B49",
                ).grid(row=row, column=0, sticky="w")
                tk.Label(
                    section, text=value, font=("Arial", 14, "bold"),
                    bg=BACKGROUND, fg="#202B49",
                ).grid(row=row, column=1, sticky="e", padx=(16, 0))
