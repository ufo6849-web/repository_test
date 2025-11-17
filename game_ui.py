"""
지뢰찾기 게임 UI 모듈
Tkinter를 사용한 사용자 인터페이스를 담당합니다.
"""
import tkinter as tk
from tkinter import messagebox, filedialog, simpledialog
from game_logic import GameBoard
from file_manager import FileManager


class MinesweeperUI:
    """지뢰찾기 게임의 UI를 관리하는 클래스"""

    def __init__(self, root, rows=10, cols=10, mines=10, time_limit=10):
        self.root = root
        self.rows = rows
        self.cols = cols
        self.mines = mines
        self.time_limit = time_limit
        self.game_board = GameBoard(rows, cols, mines, time_limit)
        self.file_manager = FileManager()
        self.buttons = []
        self.timer_id = None  # 타이머 업데이트용 ID

        self.root.title("지뢰찾기 - Minesweeper")
        self._create_menu()
        self._create_game_ui()
        self._start_timer_update()

    def _create_menu(self):
        """메뉴바를 생성합니다"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # 게임 메뉴
        game_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="게임", menu=game_menu)
        game_menu.add_command(label="새 게임", command=self.new_game)
        game_menu.add_separator()
        game_menu.add_command(label="저장", command=self.save_game)
        game_menu.add_command(label="불러오기", command=self.load_game)
        game_menu.add_command(label="저장 파일 관리", command=self.manage_saves)
        game_menu.add_separator()
        game_menu.add_command(label="설정", command=self.show_settings)
        game_menu.add_separator()
        game_menu.add_command(label="종료", command=self.root.quit)

        # 도움말 메뉴
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="도움말", menu=help_menu)
        help_menu.add_command(label="게임 방법", command=self.show_help)
        help_menu.add_command(label="정보", command=self.show_about)

    def _create_game_ui(self):
        """게임 보드 UI를 생성합니다"""
        # 기존 버튼 제거
        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Frame) or isinstance(widget, tk.Button):
                widget.destroy()

        # 게임 프레임 생성
        game_frame = tk.Frame(self.root)
        game_frame.pack(padx=10, pady=10)

        self.buttons = [[None] * self.cols for _ in range(self.rows)]

        for i in range(self.rows):
            for j in range(self.cols):
                btn = tk.Button(
                    game_frame,
                    width=3,
                    height=1,
                    font=('Arial', 10, 'bold'),
                    command=lambda r=i, c=j: self._on_left_click(r, c)
                )
                btn.bind("<Button-3>", lambda e, r=i, c=j: self._on_right_click(r, c))
                btn.grid(row=i, column=j, padx=1, pady=1)
                self.buttons[i][j] = btn

        # 상태바 생성
        self._create_status_bar()

    def _create_status_bar(self):
        """상태바를 생성합니다"""
        self.status_frame = tk.Frame(self.root)
        self.status_frame.pack(fill=tk.X, padx=10, pady=5)

        self.status_label = tk.Label(
            self.status_frame,
            text=f"지뢰: {self.mines} | 크기: {self.rows}x{self.cols}",
            anchor=tk.W
        )
        self.status_label.pack(side=tk.LEFT)

        # 타이머 레이블 추가
        self.timer_label = tk.Label(
            self.status_frame,
            text=f"⏱ 남은 시간: {self.time_limit}초",
            font=('Arial', 12, 'bold'),
            fg='red',
            anchor=tk.E
        )
        self.timer_label.pack(side=tk.RIGHT, padx=10)

    def _start_timer_update(self):
        """타이머 UI 업데이트를 시작합니다"""
        self._update_timer()

    def _update_timer(self):
        """타이머를 업데이트하고 표시합니다"""
        if self.game_board.game_over_flag:
            return

        remaining = self.game_board.get_remaining_time()

        # 타이머 색상 변경 (시간에 따라)
        if remaining <= 3:
            color = 'red'
            self.timer_label.config(font=('Arial', 14, 'bold'))
        elif remaining <= 5:
            color = 'orange'
        else:
            color = 'green'

        self.timer_label.config(
            text=f"⏱ 남은 시간: {remaining:.1f}초",
            fg=color
        )

        # 시간 초과 체크
        if self.game_board.is_time_expired() and self.game_board.game_started:
            self.game_board.timer_expired = True
            self._game_over_time_expired()
            return

        # 100ms마다 업데이트
        self.timer_id = self.root.after(100, self._update_timer)

    def _game_over_time_expired(self):
        """시간 초과로 게임 오버 처리"""
        self.game_board.reveal_all()
        self._update_ui()
        messagebox.showwarning("시간 초과!", "⏱ 시간이 초과되었습니다!\n폭탄 제거에 실패했습니다.")

    def _stop_timer(self):
        """타이머를 중지합니다"""
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

    def _on_left_click(self, r, c):
        """왼쪽 클릭 이벤트 처리"""
        if self.game_board.game_over_flag:
            return

        if self.game_board.is_flagged(r, c):
            return

        if self.game_board.is_mine(r, c):
            self._game_over(False)
            return

        self.game_board.reveal_cell(r, c)
        self._update_ui()

        if self.game_board.check_win():
            self._game_over(True)

    def _on_right_click(self, r, c):
        """오른쪽 클릭 이벤트 처리 (깃발 설치)"""
        if self.game_board.game_over_flag:
            return

        self.game_board.toggle_flag(r, c)
        self._update_button(r, c)

    def _update_button(self, r, c):
        """특정 버튼의 상태를 업데이트합니다"""
        btn = self.buttons[r][c]

        if self.game_board.is_flagged(r, c):
            btn.config(text="🚩", bg="yellow", state="normal")
        elif self.game_board.is_revealed(r, c):
            value = self.game_board.get_cell_value(r, c)
            if value == -1:
                btn.config(text="💣", bg="red", state="disabled")
            elif value == 0:
                btn.config(text="", bg="lightgray", state="disabled")
            else:
                colors = {
                    1: "blue", 2: "green", 3: "red",
                    4: "darkblue", 5: "darkred", 6: "cyan",
                    7: "black", 8: "gray"
                }
                btn.config(
                    text=str(value),
                    fg=colors.get(value, "black"),
                    bg="lightgray",
                    state="disabled"
                )
        else:
            btn.config(text="", bg="SystemButtonFace", state="normal")

    def _update_ui(self):
        """전체 UI를 업데이트합니다"""
        for i in range(self.rows):
            for j in range(self.cols):
                self._update_button(i, j)

    def _game_over(self, won):
        """게임 종료 처리"""
        self._stop_timer()  # 타이머 중지
        self.game_board.reveal_all()
        self._update_ui()

        if won:
            elapsed = self.game_board.get_elapsed_time()
            msg = f"축하합니다! 승리하셨습니다!\n소요 시간: {elapsed:.1f}초"
        else:
            msg = "지뢰를 밟았습니다. 패배!"
        title = "승리!" if won else "패배!"
        messagebox.showinfo(title, msg)

    def new_game(self):
        """새 게임을 시작합니다"""
        self._stop_timer()  # 기존 타이머 중지
        self.game_board = GameBoard(self.rows, self.cols, self.mines, self.time_limit)
        self._update_ui()
        self._start_timer_update()  # 타이머 재시작

    def save_game(self):
        """게임을 저장합니다"""
        filename = simpledialog.askstring("게임 저장", "저장 파일명을 입력하세요:")
        if filename:
            try:
                state = self.game_board.get_state()
                path = self.file_manager.save_game(state, filename)
                messagebox.showinfo("저장 완료", f"게임이 저장되었습니다.\n{path}")
            except Exception as e:
                messagebox.showerror("저장 실패", str(e))

    def load_game(self):
        """게임을 불러옵니다"""
        saves = self.file_manager.list_saved_games()
        if not saves:
            messagebox.showinfo("알림", "저장된 게임이 없습니다.")
            return

        # 저장 파일 선택 다이얼로그
        dialog = tk.Toplevel(self.root)
        dialog.title("게임 불러오기")
        dialog.geometry("400x300")

        tk.Label(dialog, text="불러올 게임을 선택하세요:", font=('Arial', 10)).pack(pady=10)

        listbox = tk.Listbox(dialog, width=50, height=10)
        listbox.pack(padx=10, pady=10)

        for save in saves:
            listbox.insert(tk.END, save)

        def on_load():
            selection = listbox.curselection()
            if selection:
                filename = listbox.get(selection[0])
                try:
                    self._stop_timer()  # 기존 타이머 중지
                    state = self.file_manager.load_game(filename)
                    self.game_board.load_state(state)
                    self.rows = state['rows']
                    self.cols = state['cols']
                    self.mines = state['mines']
                    self.time_limit = state.get('time_limit', 10)
                    self._create_game_ui()
                    self._update_ui()
                    self._start_timer_update()  # 타이머 재시작
                    dialog.destroy()
                    messagebox.showinfo("불러오기 완료", "게임을 불러왔습니다.")
                except Exception as e:
                    messagebox.showerror("불러오기 실패", str(e))

        tk.Button(dialog, text="불러오기", command=on_load).pack(pady=5)
        tk.Button(dialog, text="취소", command=dialog.destroy).pack()

    def manage_saves(self):
        """저장 파일을 관리합니다"""
        saves = self.file_manager.list_saved_games()
        if not saves:
            messagebox.showinfo("알림", "저장된 게임이 없습니다.")
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("저장 파일 관리")
        dialog.geometry("500x400")

        tk.Label(dialog, text="저장 파일 목록:", font=('Arial', 10, 'bold')).pack(pady=10)

        frame = tk.Frame(dialog)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        listbox = tk.Listbox(frame, width=60, height=15)
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(frame, orient=tk.VERTICAL, command=listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        listbox.config(yscrollcommand=scrollbar.set)

        for save in saves:
            info = self.file_manager.get_save_info(save)
            listbox.insert(tk.END, f"{save} - {info['modified']}")

        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=10)

        def on_delete():
            selection = listbox.curselection()
            if selection:
                filename = saves[selection[0]]
                if messagebox.askyesno("확인", f"{filename}을(를) 삭제하시겠습니까?"):
                    self.file_manager.delete_saved_game(filename)
                    dialog.destroy()
                    self.manage_saves()

        def on_export():
            selection = listbox.curselection()
            if selection:
                filename = saves[selection[0]]
                export_path = filedialog.asksaveasfilename(
                    defaultextension=".json",
                    filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
                )
                if export_path:
                    try:
                        self.file_manager.export_save(filename, export_path)
                        messagebox.showinfo("내보내기 완료", "파일을 내보냈습니다.")
                    except Exception as e:
                        messagebox.showerror("내보내기 실패", str(e))

        tk.Button(button_frame, text="삭제", command=on_delete, width=10).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="내보내기", command=on_export, width=10).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="닫기", command=dialog.destroy, width=10).pack(side=tk.LEFT, padx=5)

    def show_settings(self):
        """게임 설정 다이얼로그를 표시합니다"""
        dialog = tk.Toplevel(self.root)
        dialog.title("게임 설정")
        dialog.geometry("300x300")

        tk.Label(dialog, text="게임 설정", font=('Arial', 12, 'bold')).pack(pady=10)

        settings_frame = tk.Frame(dialog)
        settings_frame.pack(pady=10)

        tk.Label(settings_frame, text="행 (Rows):").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        rows_entry = tk.Entry(settings_frame, width=10)
        rows_entry.insert(0, str(self.rows))
        rows_entry.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(settings_frame, text="열 (Cols):").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        cols_entry = tk.Entry(settings_frame, width=10)
        cols_entry.insert(0, str(self.cols))
        cols_entry.grid(row=1, column=1, padx=10, pady=5)

        tk.Label(settings_frame, text="지뢰 (Mines):").grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        mines_entry = tk.Entry(settings_frame, width=10)
        mines_entry.insert(0, str(self.mines))
        mines_entry.grid(row=2, column=1, padx=10, pady=5)

        tk.Label(settings_frame, text="제한시간 (초):").grid(row=3, column=0, sticky=tk.W, padx=10, pady=5)
        time_entry = tk.Entry(settings_frame, width=10)
        time_entry.insert(0, str(self.time_limit))
        time_entry.grid(row=3, column=1, padx=10, pady=5)

        def apply_settings():
            try:
                rows = int(rows_entry.get())
                cols = int(cols_entry.get())
                mines = int(mines_entry.get())
                time_limit = int(time_entry.get())

                if rows < 5 or rows > 30 or cols < 5 or cols > 30:
                    messagebox.showerror("오류", "행과 열은 5~30 사이여야 합니다.")
                    return

                if mines < 1 or mines >= rows * cols:
                    messagebox.showerror("오류", "지뢰 개수가 올바르지 않습니다.")
                    return

                if time_limit < 5 or time_limit > 300:
                    messagebox.showerror("오류", "제한시간은 5~300초 사이여야 합니다.")
                    return

                self.rows = rows
                self.cols = cols
                self.mines = mines
                self.time_limit = time_limit

                # 설정 저장
                config = {'rows': rows, 'cols': cols, 'mines': mines, 'time_limit': time_limit}
                self.file_manager.save_config(config)

                # 새 게임 시작
                self._stop_timer()
                self.game_board = GameBoard(rows, cols, mines, time_limit)
                self._create_game_ui()
                self._start_timer_update()

                dialog.destroy()
                messagebox.showinfo("설정 완료", "설정이 적용되었습니다.")
            except ValueError:
                messagebox.showerror("오류", "올바른 숫자를 입력하세요.")

        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="적용", command=apply_settings, width=10).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="취소", command=dialog.destroy, width=10).pack(side=tk.LEFT, padx=5)

    def show_help(self):
        """게임 방법을 표시합니다"""
        help_text = """
지뢰찾기 게임 방법:

1. 왼쪽 클릭: 셀 공개
2. 오른쪽 클릭: 깃발 설치/제거
3. 숫자: 주변 8칸의 지뢰 개수
4. 모든 지뢰가 아닌 칸을 공개하면 승리!

메뉴:
- 새 게임: 게임 재시작
- 저장: 현재 게임 저장
- 불러오기: 저장된 게임 불러오기
- 설정: 게임 난이도 조정
        """
        messagebox.showinfo("게임 방법", help_text.strip())

    def show_about(self):
        """프로그램 정보를 표시합니다"""
        about_text = """
지뢰찾기 (Minesweeper)
버전 2.0

모듈화된 구조:
- game_logic.py: 게임 로직
- game_ui.py: 사용자 인터페이스
- file_manager.py: 파일/폴더 관리

파이썬으로 제작되었습니다.
        """
        messagebox.showinfo("정보", about_text.strip())
