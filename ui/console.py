from logic.board import check_win, create_board
from logic.generator import fill_board, remove_numbers


# Печатает поле с разделителями блоков.
def print_board(board):
    for i in range(9):
        if i % 3 == 0 and i != 0:
            print("---------------------")
        for j in range(9):
            if j % 3 == 0 and j != 0:
                print("|", end=" ")
            if board[i][j] == 0:
                print(".", end=" ")
            else:
                print(board[i][j], end=" ")
        print()


# Читает координаты и проверяет введённую цифру.
def player_move(board, initial_board, solution):
    try:
        row = int(input("Введите номер строки(1-9): ")) - 1
        col = int(input("Введите номер столбца(1-9): ")) - 1
        num = int(input("Введите число (1-9): "))
    except ValueError:
        print("Ошибка: нужно ввести целое число!")
        return

    if not (0 <= row < 9 and 0 <= col < 9):
        print("Ошибка: координаты должны быть от 1 до 9!")
        return

    if not (1 <= num <= 9):
        print("Ошибка: число должно быть от 1 до 9!")
        return

    if initial_board[row][col] != 0:
        print("Эту клетку нельзя изменять!")
        return

    if solution[row][col] != num:
        print("Неверное число!")
        return

    board[row][col] = num
    print("Число успешно добавлено!")


# Возвращает выбранный уровень сложности.
def choose_difficulty():
    print("Выберите сложность:")
    print("1. Легкая")
    print("2. Средняя")
    print("3. Сложная")

    choice = input("Ваш выбор: ")

    difficulties = {
        "1": "легкая",
        "2": "средняя",
        "3": "сложная"
    }

    return difficulties.get(choice)


# Стирает цифру в изменяемой клетке.
def clear_cell(board, initial_board):
    try:
        row = int(input("Введите строку (1-9): ")) - 1
        col = int(input("Введите столбец (1-9): ")) - 1
    except ValueError:
        print("Ошибка: нужно ввести целое число!")
        return

    if not (0 <= row < 9 and 0 <= col < 9):
        print("Неверные координаты!")
        return

    if initial_board[row][col] != 0:
        print("Нельзя стереть изначальное число!")
        return

    board[row][col] = 0
    print("Клетка очищена!")


# Обрабатывает команды консольной игры.
def play_game(board, initial_board, solution):
    while True:
        print("\n========== СУДОКУ ==========")
        print_board(board)
        print()
        print("1. Ввести число")
        print("2. Стереть число")
        print("3. Проверить решение")
        print("4. Выйти из игры")
        print()
        choice = input("Выберите действие: ")

        if choice == "1":
            player_move(board, initial_board, solution)

        elif choice == "2":
            clear_cell(board, initial_board)

        elif choice == "3":
            if check_win(board, solution):
                print("\nПоздравляем! Вы решили судоку!")
                break
            else:
                print("\nСудоку ещё не решено!")

        elif choice == "4":
            print("\nВы вышли из игры.")
            break

        else:
            print("\nНеверный пункт меню!")


if __name__ == "__main__":
    difficulty = choose_difficulty()
    if difficulty is None:
        print("Неверный пункт меню!")
    else:
        solution = create_board()
        fill_board(solution)
        initial_board = [row[:] for row in solution]
        remove_numbers(initial_board, difficulty)
        play_game([row[:] for row in initial_board], initial_board, solution)
