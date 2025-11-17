"""
지뢰찾기 게임 (Minesweeper)
모듈화된 구조로 재작성된 버전

모듈 구성:
- game_logic.py: 게임 보드와 로직 관리
- game_ui.py: Tkinter 기반 사용자 인터페이스
- file_manager.py: 파일 및 폴더 액세스 관리 (저장/불러오기)

주요 기능:
- 게임 저장 및 불러오기
- 게임 설정 저장
- 파일 내보내기/가져오기
- 저장 파일 관리
"""
import tkinter as tk
from game_ui import MinesweeperUI
from file_manager import FileManager


def main():
    """메인 함수: 게임을 초기화하고 실행합니다"""
    root = tk.Tk()

    # 저장된 설정 불러오기
    file_manager = FileManager()
    try:
        config = file_manager.load_config()
        rows = config.get('rows', 10)
        cols = config.get('cols', 10)
        mines = config.get('mines', 10)
        time_limit = config.get('time_limit', 10)
    except Exception:
        # 기본 설정 사용
        rows, cols, mines, time_limit = 10, 10, 10, 10

    # 게임 UI 생성 및 실행
    MinesweeperUI(root, rows=rows, cols=cols, mines=mines, time_limit=time_limit)
    root.mainloop()


if __name__ == "__main__":
    main()