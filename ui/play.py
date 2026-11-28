import tkinter as tk
from tkinter import font

from logic.board import create_board
from logic.generator import fill_board, remove_numbers
from logic.session import Game, MAX_MISTAKES
from logic.statistics import record_result
from ui import ACCENT_BLUE
from ui.dialogs import show_message
from ui.keypad import DIGITS, NumberPad
from ui.scaling import scale_screen


GRID_LINE = "#D3D7E4"
BLOCK_LINE = "#1E2944"
RELATED_CELL = "#E8EBFD"
SELECTED_CELL = "#C5CEF9"


# Преобразует секунды в формат минут и секунд.
def format_time(seconds):
    return "{:02d}:{:02d}".format(*divmod(seconds, 60))


# Создаёт игровое поле, таймер и управление.
def show_game(window, difficulty, back):
    solution = create_board()
    fill_board(solution)
    board = [row[:] for row in solution]
    levels = {"Лёгкая": "легкая", "Средняя": "средняя", "Сложная": "сложная"}
    remove_numbers(board, levels[difficulty])
    game = Game(board, solution)

    for widget in window.winfo_children():
        if not isinstance(widget, tk.Menu):
            widget.destroy()

    frame = tk.Frame(window, bg="#F4F1E9")
    frame.pack(expand=True)

    tk.Label(
        frame,
        text="Судоку",
        font=("Arial", 30, "bold"),
        bg="#F4F1E9",
        fg="#202B49"
    ).pack(pady=(4, 6))

    tk.Label(
        frame,
        text=f"Сложность: {difficulty}",
        font=("Arial", 15),
        bg="#F4F1E9",
        fg="#202B49"
    ).pack(pady=3)

    counters = tk.Label(
        frame,
        font=("Arial", 13, "bold"),
        bg="#F4F1E9",
        fg="#202B49"
    )
    counters.pack(pady=3)

    board_frame = tk.Frame(frame, bg=BLOCK_LINE, padx=2, pady=2)
    board_frame.pack(pady=(10, 11))

    # Разрешает пустое поле или одну цифру от 1 до 9.
    def validate_number(value):
        return value == "" or (len(value) == 1 and value in DIGITS)

    # Сообщает о недопустимом вводе.
    def invalid_number():
        if not game.finished:
            notify("Неверный ввод", "Введи одну цифру от 1 до 9.")

    selected_cell = None
    positions = {}
    timer_job = None
    dialog = None

    # Показывает один диалог за раз.
    def notify(title, message, button_text="Понятно", on_close=None):
        nonlocal dialog
        if dialog is not None:
            return

        # После диалога выполняет действие или возвращает фокус.
        def dismiss():
            nonlocal dialog
            dialog = None
            if on_close is not None:
                on_close()
            else:
                selected_cell.focus_set()

        dialog = show_message(window, title, message, button_text, dismiss)

    # Обновляет показания таймера и счётчика ошибок.
    def update_counters():
        counters.config(
            text=f"Ошибки: {game.mistakes}/{MAX_MISTAKES}    "
                 f"Время: {format_time(game.elapsed())}"
        )

    # Планирует следующее обновление таймера.
    def tick():
        nonlocal timer_job
        update_counters()
        timer_job = frame.after(250, tick)

    # Отменяет запланированное обновление таймера.
    def stop_timer(event=None):
        nonlocal timer_job
        if timer_job is not None:
            frame.after_cancel(timer_job)
            timer_job = None

    # Отключает ввод, сохраняет статистику и показывает итог.
    def finish_game():
        stop_timer()
        for cell in positions:
            if cell.cget("state") == "normal":
                cell.config(state="readonly")
        keypad.disable()
        lost = game.mistakes == MAX_MISTAKES
        seconds = game.elapsed()
        saved = record_result(difficulty, None if lost else seconds)
        title = "Игра окончена" if lost else "Победа!"
        message = "Сделано три ошибки." if lost else "Поздравляем! Ты решил судоку!"
        message += f"\nВремя: {format_time(seconds)}"
        if not saved:
            message += "\nСтатистику сохранить не удалось."
        notify(title, message, "В главное меню", back)

    # Подсвечивает выбранную клетку, её линию и ошибки.
    def color_cells():
        selected_row, selected_col = positions[selected_cell]
        for cell, (row, col) in positions.items():
            value = game.board[row][col]
            if value and value != solution[row][col]:
                color = "#FFB5B5"
            elif cell is selected_cell:
                color = SELECTED_CELL
            elif row == selected_row or col == selected_col:
                color = RELATED_CELL
            else:
                color = "#FFFFFF"
            cell.config(bg=color, readonlybackground=color)

    # Запоминает выбранную клетку и обновляет подсветку.
    def select_cell(event):
        nonlocal selected_cell
        selected_cell = event.widget
        color_cells()

    # Передаёт ход в Game и обновляет экран.
    def write_number(cell, value):
        nonlocal selected_cell
        if game.finished or dialog is not None:
            return
        if cell is None or not game.editable(*positions[cell]):
            notify("Клетка закреплена", "Выбери клетку, которую можно изменить.")
            return
        if not validate_number(value):
            invalid_number()
            return

        selected_cell = cell
        correct = game.enter(*positions[cell], int(value) if value else 0)
        cell.delete(0, tk.END)
        if value:
            cell.insert(0, value)
        cell.focus_set()

        if correct:
            cell.config(state="readonly", fg=ACCENT_BLUE)
        elif value:
            cell.config(fg="#9A1515")
        else:
            cell.config(fg="#1E2944")

        color_cells()
        update_counters()
        if game.finished:
            finish_game()
        elif correct is False:
            notify("Неверная цифра", f"Ошибки: {game.mistakes}/{MAX_MISTAKES}.")

    # Распознаёт ввод цифр и команды удаления.
    def key_pressed(event):
        if event.keysym in ("BackSpace", "Delete"):
            write_number(event.widget, "")
            return "break"
        if event.char and event.char.isprintable():
            write_number(event.widget, event.char)
            return "break"

    # Берёт цифру из буфера обмена и передаёт её на проверку.
    def paste_number(event):
        try:
            value = event.widget.clipboard_get()
        except tk.TclError:
            invalid_number()
        else:
            if value:
                write_number(event.widget, value)
            else:
                invalid_number()
        return "break"

    validate = (board_frame.register(validate_number), "%P")
    invalid = board_frame.register(invalid_number)
    cell_font = ("Arial", 16, "bold")
    line_height = font.Font(root=window, font=cell_font).metrics("linespace")
    tile_size = max(45, line_height + 12)
    block_gap = 3

    for row in range(9):
        for col in range(9):
            tile = tk.Frame(
                board_frame, bg=GRID_LINE, width=tile_size, height=tile_size
            )
            tile.pack_propagate(False)
            tile.grid(
                row=row, column=col,
                padx=(block_gap if col in (3, 6) else 0, 0),
                pady=(block_gap if row in (3, 6) else 0, 0),
            )
            cell = tk.Entry(
                tile,
                font=cell_font,
                width=2,
                justify="center",
                bg="#FFFFFF",
                fg="#1E2944",
                relief="flat",
                bd=0,
                highlightthickness=0
            )
            cell.pack(
                fill="both", expand=True,
                padx=(0, int(col % 3 != 2)), pady=(0, int(row % 3 != 2)),
            )
            positions[cell] = (row, col)
            tile.bind("<Button-1>", lambda event, entry=cell: entry.focus_set())
            cell.bind("<FocusIn>", select_cell)
            cell.bind("<Button-1>", select_cell)

            if board[row][col]:
                cell.insert(0, str(board[row][col]))
                cell.config(state="readonly", readonlybackground="#FFFFFF")
            else:
                cell.config(
                    validate="key", validatecommand=validate,
                    invalidcommand=invalid
                )
                cell.bind("<KeyPress>", key_pressed)
                cell.bind("<<Paste>>", paste_number)
                cell.bind("<<PasteSelection>>", paste_number)

    keypad = NumberPad(
        frame, tile_size * 9 + block_gap * 2 + 4,
        lambda digit: write_number(selected_cell, digit),
    )
    keypad.pack(pady=(3, 4))

    tk.Button(
        frame,
        text="В меню",
        font=("Arial", 15),
        bg=ACCENT_BLUE,
        fg="#FFFFFF",
        relief="flat",
        command=back
    ).pack(pady=6)

    frame.bind("<Destroy>", stop_timer, add="+")
    selected_cell = next(cell for cell, (row, col) in positions.items() if not board[row][col])
    color_cells()
    selected_cell.focus_set()
    tick()
    scale_screen(frame)
