# Возвращает пустое поле 9 × 9.
def create_board():
    board = []
    for i in range(9):
        row = []
        for j in range(9):
            row.append(0)
        board.append(row)
    return board


# Проверяет строку, столбец и блок перед установкой цифры.
def is_valid(board, row, col, num):
    for j in range(9):
        if board[row][j] == num:
            return False
    for i in range(9):
        if board[i][col] == num:
            return False

    start_row = (row // 3) * 3
    start_col = (col // 3) * 3

    for i in range(start_row, start_row + 3):
        for j in range(start_col, start_col + 3):
            if board[i][j] == num:
                return False

    return True


# Сравнивает игровое поле с готовым решением.
def check_win(board, solution):
    return board == solution
