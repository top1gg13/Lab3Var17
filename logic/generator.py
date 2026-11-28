import random

from logic.board import is_valid
from logic.solver import count_solutions


# Строит полное поле случайным перебором с возвратом.
def fill_board(board):
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                numbers = list(range(1,10))
                random.shuffle(numbers)
                for num in numbers:
                    if is_valid(board, row, col, num):
                        board[row][col] = num
                        if fill_board(board):
                            return True
                        board[row][col] = 0
                return False
    return True


# Убирает цифры по сложности, сохраняя единственное решение.
def remove_numbers(board, difficulty):
    empty_cells = {
        "легкая": 30,
        "средняя": 40,
        "сложная": 50
    }

    count = empty_cells[difficulty]

    cells = [(i,j) for i in range(9) for j in range(9)]

    random.shuffle(cells)

    removed = 0

    for row, col in cells:
        if removed == count:
            break
        num = board[row][col]
        board[row][col] = 0

        if count_solutions(board) == 1:
            removed += 1
        else:
            board[row][col] = num
