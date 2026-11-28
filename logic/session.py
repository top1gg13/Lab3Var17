import time

from logic.board import check_win


MAX_MISTAKES = 3


# Хранит поле, решение, ошибки и время одной партии.
class Game:
    # Сохраняет начальное поле и запускает отсчёт времени.
    def __init__(self, board, solution):
        self.board = board
        self.solution = solution
        self.mistakes = 0
        self.started_at = time.monotonic()
        self.finished_at = None

    # Проверяет, зафиксировано ли окончание партии.
    @property
    def finished(self):
        return self.finished_at is not None

    # Разрешает менять незакреплённую клетку до конца партии.
    def editable(self, row, col):
        return not self.finished and self.board[row][col] != self.solution[row][col]

    # Записывает ход и проверяет победу или третью ошибку.
    def enter(self, row, col, number):
        if not self.editable(row, col):
            return

        self.board[row][col] = number
        if number == 0:
            return

        correct = number == self.solution[row][col]
        if not correct:
            self.mistakes += 1
        if self.mistakes == MAX_MISTAKES or check_win(self.board, self.solution):
            self.finished_at = time.monotonic()
        return correct

    # Возвращает время партии в целых секундах.
    def elapsed(self):
        end = self.finished_at if self.finished else time.monotonic()
        return int(end - self.started_at)
