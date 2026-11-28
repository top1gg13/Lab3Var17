from logic.board import is_valid


# Возвращает 0, 1 или 2, если решений два и больше.
def count_solutions(board):
    solutions = [0]

    solve(board, solutions)

    return solutions[0]


# Перебирает пустые клетки и останавливается после второго решения.
def solve(board, solutions):
    if solutions[0] >= 2:
        return
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                for num in range(1,10):
                    if is_valid(board, row, col, num):
                        board[row][col] = num

                        solve(board, solutions)

                        board[row][col] = 0

                        if solutions[0] >= 2:
                            return
                return
    solutions[0] += 1
