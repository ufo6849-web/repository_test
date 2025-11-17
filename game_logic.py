"""
지뢰찾기 게임 로직 모듈
게임의 핵심 로직을 담당합니다.
"""
import random


class GameBoard:
    """게임 보드의 상태와 로직을 관리하는 클래스"""

    def __init__(self, rows=10, cols=10, mines=10):
        self.rows = rows
        self.cols = cols
        self.mines = mines
        self.revealed = [[False] * cols for _ in range(rows)]
        self.flagged = [[False] * cols for _ in range(rows)]
        self.board = [[0] * cols for _ in range(rows)]
        self.game_started = False
        self.game_over_flag = False

        self.place_mines()
        self.calculate_numbers()

    def place_mines(self):
        """보드에 무작위로 지뢰를 배치합니다"""
        count = 0
        while count < self.mines:
            r = random.randint(0, self.rows - 1)
            c = random.randint(0, self.cols - 1)
            if self.board[r][c] != -1:
                self.board[r][c] = -1
                count += 1

    def calculate_numbers(self):
        """각 셀 주변의 지뢰 개수를 계산합니다"""
        for i in range(self.rows):
            for j in range(self.cols):
                if self.board[i][j] != -1:
                    count = 0
                    for di in [-1, 0, 1]:
                        for dj in [-1, 0, 1]:
                            ni, nj = i + di, j + dj
                            if 0 <= ni < self.rows and 0 <= nj < self.cols:
                                if self.board[ni][nj] == -1:
                                    count += 1
                    self.board[i][j] = count

    def reveal_cell(self, r, c):
        """셀을 공개하고 빈 셀이면 주변도 공개합니다"""
        if r < 0 or r >= self.rows or c < 0 or c >= self.cols:
            return
        if self.revealed[r][c] or self.flagged[r][c]:
            return

        self.revealed[r][c] = True
        self.game_started = True

        # 빈 셀이면 주변도 재귀적으로 공개
        if self.board[r][c] == 0:
            for di in [-1, 0, 1]:
                for dj in [-1, 0, 1]:
                    ni, nj = r + di, c + dj
                    if 0 <= ni < self.rows and 0 <= nj < self.cols:
                        self.reveal_cell(ni, nj)

    def toggle_flag(self, r, c):
        """깃발을 설치하거나 제거합니다"""
        if not self.revealed[r][c]:
            self.flagged[r][c] = not self.flagged[r][c]
            return True
        return False

    def is_mine(self, r, c):
        """해당 위치가 지뢰인지 확인합니다"""
        return self.board[r][c] == -1

    def check_win(self):
        """승리 조건을 확인합니다"""
        for i in range(self.rows):
            for j in range(self.cols):
                if self.board[i][j] != -1 and not self.revealed[i][j]:
                    return False
        return True

    def reveal_all(self):
        """모든 셀을 공개합니다 (게임 종료 시)"""
        for i in range(self.rows):
            for j in range(self.cols):
                self.revealed[i][j] = True
        self.game_over_flag = True

    def get_cell_value(self, r, c):
        """셀의 값을 반환합니다"""
        return self.board[r][c]

    def is_revealed(self, r, c):
        """셀이 공개되었는지 확인합니다"""
        return self.revealed[r][c]

    def is_flagged(self, r, c):
        """셀에 깃발이 있는지 확인합니다"""
        return self.flagged[r][c]

    def get_state(self):
        """게임 상태를 딕셔너리로 반환합니다"""
        return {
            'rows': self.rows,
            'cols': self.cols,
            'mines': self.mines,
            'board': [row[:] for row in self.board],
            'revealed': [row[:] for row in self.revealed],
            'flagged': [row[:] for row in self.flagged],
            'game_started': self.game_started,
            'game_over': self.game_over_flag
        }

    def load_state(self, state):
        """저장된 상태를 불러옵니다"""
        self.rows = state['rows']
        self.cols = state['cols']
        self.mines = state['mines']
        self.board = [row[:] for row in state['board']]
        self.revealed = [row[:] for row in state['revealed']]
        self.flagged = [row[:] for row in state['flagged']]
        self.game_started = state.get('game_started', False)
        self.game_over_flag = state.get('game_over', False)
