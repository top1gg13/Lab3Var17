import tkinter as tk

from ui import ACCENT_BLUE
from ui.play import show_game
from ui.scaling import scale_screen
from ui.statistics import StatisticsScreen


# Убирает виджеты текущего экрана и сохраняет верхнее меню.
def clear_screen(window):
    for widget in window.winfo_children():
        if not isinstance(widget, tk.Menu):
            widget.destroy()


# Показывает выбор сложности новой партии.
def show_difficulty(window):
    clear_screen(window)

    frame = tk.Frame(window, bg="#F4F1E9")
    frame.pack(expand=True)

    tk.Label(
        frame,
        text="Выбери сложность",
        font=("Arial", 30, "bold"),
        bg="#F4F1E9",
        fg="#202B49"
    ).pack(pady=(20, 35))

    difficulties = ["Лёгкая", "Средняя", "Сложная"]

    for difficulty in difficulties:
        tk.Button(
            frame,
            text=difficulty,
            font=("Arial", 18),
            bg=ACCENT_BLUE,
            fg="#FFFFFF",
            relief="flat",
            width=20,
            pady=12,
            command=lambda d=difficulty: show_game(window, d, lambda: show_menu(window))
        ).pack(pady=8)

    tk.Button(
        frame,
        text="Назад",
        font=("Arial", 15),
        bg="#F4F1E9",
        fg="#202B49",
        relief="flat",
        command=lambda: show_menu(window)
    ).pack(pady=25)

    scale_screen(frame)


# Рисует главное меню и подключает кнопки.
def show_menu(window):
    clear_screen(window)

    main_frame = tk.Frame(window, bg="#F4F1E9")
    main_frame.pack(expand=True, fill="x", padx=35, pady=18)

    log_frame = tk.Frame(main_frame)
    log_frame.pack(pady=(8, 16))

    log_numbers = [
        [5, 3, 8],
        [1, 9, 2],
        [7, 4, 6]
    ]

    blue_cells = [(0,0), (0,2), (1,1), (2,0), (2,2)]

    for row in range(3):
        for col in range(3):
            is_blue = (row, col) in blue_cells

            cell = tk.Label(
                log_frame,
                text=str(log_numbers[row][col]),
                font=("Arial", 25, "bold"),
                width=3,
                height=1,
                bg=ACCENT_BLUE if is_blue else "#FFFFFF",
                fg="#FFFFFF" if is_blue else "#202B49",
                relief="solid",
                bd=2
            )

            cell.grid(row=row, column=col, padx=4, pady=4, ipady=8)
    tk.Label(
        main_frame,
        text="Судоку",
        font=("Arial", 45, "bold"),
        bg="#F4F1E9",
        fg="#202B49"
    ).pack(pady=(5, 21))

    tk.Button(
        main_frame,
        text="Новая игра",
        font=("Arial", 20, "bold"),
        bg=ACCENT_BLUE,
        fg="#FFFFFF",
        activebackground="#263FC0",
        activeforeground="#FFFFFF",
        relief="solid",
        anchor="center",
        command=lambda: show_difficulty(window)
    ).pack(fill="x", pady=7)

    for title, action in (
        ("Статистика", lambda: show_statistics(window)),
        ("Как играть", lambda: show_help(window)),
        ("Выйти", window.destroy),
    ):
        tk.Button(
            main_frame,
            text=title,
            font=("Arial", 20, "bold"),
            bg="#F4F1E9",
            fg="#202B49",
            activebackground="#E8E8E8",
            relief="solid",
            bd=2,
            pady=12,
            command=action
        ).pack(fill="x", pady=7)

    scale_screen(main_frame, content_width=530)


# Открывает экран статистики.
def show_statistics(window):
    frame, content = create_info_screen(window, "Статистика")
    StatisticsScreen(content).pack(fill="x")
    scale_screen(frame, content_width=410)


# Выводит правила игры и способы ввода.
def show_help(window):
    frame, content = create_info_screen(window, "Как играть")

    tk.Label(
        content,
        text=(
            "Заполни пустые клетки цифрами от 1 до 9. "
            "Каждая цифра должна встречаться один раз в каждой строке, "
            "столбце и квадрате 3 × 3.\n\n"
            "Выбери клетку и введи цифру с клавиатуры или кнопкой под полем. "
            "Верные цифры закрепляются сразу. Ошибочная клетка краснеет. "
            "Введи другую цифру или очисти клетку клавишей Backspace или Delete.\n\n"
            "Таймер показывает время игры. Третья ошибка завершает партию."
        ),
        font=("Arial", 15),
        bg="#F4F1E9",
        fg="#202B49",
        justify="left",
        wraplength=410
    ).pack()

    scale_screen(frame, content_width=410)


# Создаёт общий заголовок, область текста и кнопку возврата.
def create_info_screen(window, title):
    clear_screen(window)
    frame = tk.Frame(window, bg="#F4F1E9")
    frame.pack(expand=True, fill="x", padx=35)

    tk.Label(
        frame,
        text=title,
        font=("Arial", 30, "bold"),
        bg="#F4F1E9",
        fg="#202B49"
    ).pack(pady=(20, 25))

    content = tk.Frame(frame, bg="#F4F1E9")
    content.pack(fill="x")
    back = tk.Button(
        frame,
        text="Назад",
        font=("Arial", 15),
        bg="#F4F1E9",
        fg="#202B49",
        relief="flat",
        command=lambda: show_menu(window)
    )
    back.pack(pady=25)
    back.bind("<Escape>", lambda event: show_menu(window))
    back.focus_set()

    return frame, content


# Создаёт системное меню с тремя размерами окна.
def create_window_menu(window):
    window.config(bg="#F4F1E9")
    menu = tk.Menu(window, tearoff=False)
    sizes = tk.Menu(menu, tearoff=False)

    # Устанавливает выбранный размер окна.
    def resize_window(geometry):
        if window.state() == "zoomed":
            window.state("normal")
        window.geometry(geometry)

    for title, size in (
        ("Маленький", "560x700"),
        ("Средний", "600x700"),
        ("Большой", "780x820")
    ):
        sizes.add_command(
            label=title,
            command=lambda geometry=size: resize_window(geometry)
        )

    menu.add_cascade(label="Размер окна", menu=sizes)
    window.config(menu=menu)
