import tkinter as tk


DIGITS = "123456789"


# Рисует цифровую панель и обрабатывает клики.
class NumberPad(tk.Canvas):
    # Создаёт панель и привязывает события.
    def __init__(self, parent, width, command):
        super().__init__(
            parent, width=width, height=64, bg="#F4F1E9",
            highlightthickness=0, bd=0,
        )
        self.command = command
        self.enabled = True
        self.bind("<Configure>", self.draw)
        self.bind("<Button-1>", self.choose)

    # Рассчитывает ширину кнопки и промежуток.
    def key_dimensions(self):
        width = self.winfo_width()
        gap = max(1, round(width * 0.018))
        return (width - gap * (len(DIGITS) - 1)) / len(DIGITS), gap

    # Перерисовывает кнопки и цифры по размеру панели.
    def draw(self, event=None):
        self.delete("all")
        width, gap = self.key_dimensions()
        height = self.winfo_height()
        if width <= 2 or height <= 2:
            return
        fill = "#E7EBFD" if self.enabled else "#EAE9E4"
        text = "#1E2944" if self.enabled else "#73798A"
        size = -max(1, round(height * 0.46))

        for index, digit in enumerate(DIGITS):
            left = index * (width + gap)
            right = left + width
            self.create_rectangle(
                left, 0, right, height,
                fill=fill, outline="", tags=("key",),
            )
            self.create_text(
                left + width / 2, height / 2, text=digit, fill=text,
                font=("Segoe UI", size, "bold"), tags=("digit",),
            )

    # Определяет цифру по координате клика.
    def choose(self, event):
        width, gap = self.key_dimensions()
        index = int(event.x // (width + gap))
        if self.enabled and 0 <= index < len(DIGITS):
            if event.x - index * (width + gap) < width:
                self.command(DIGITS[index])

    # Отключает панель при завершении партии.
    def disable(self):
        self.enabled = False
        self.draw()
