"""
파일 및 폴더 관리 모듈
게임 저장, 불러오기, 설정 관리 기능을 제공합니다.
"""
import json
import os
from pathlib import Path
from datetime import datetime


class FileManager:
    """파일 및 폴더 액세스를 관리하는 클래스"""

    def __init__(self, base_dir=None):
        """
        파일 매니저를 초기화합니다.

        Args:
            base_dir: 저장 파일의 기본 디렉토리 (None이면 현재 디렉토리 사용)
        """
        if base_dir is None:
            self.base_dir = Path.cwd() / "minesweeper_data"
        else:
            self.base_dir = Path(base_dir)

        self.saves_dir = self.base_dir / "saves"
        self.config_dir = self.base_dir / "config"

        self._create_directories()

    def _create_directories(self):
        """필요한 디렉토리를 생성합니다"""
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.saves_dir.mkdir(parents=True, exist_ok=True)
        self.config_dir.mkdir(parents=True, exist_ok=True)

    def save_game(self, game_state, filename=None):
        """
        게임 상태를 파일에 저장합니다.

        Args:
            game_state: 저장할 게임 상태 딕셔너리
            filename: 저장할 파일명 (None이면 자동 생성)

        Returns:
            저장된 파일의 전체 경로
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"save_{timestamp}.json"

        if not filename.endswith('.json'):
            filename += '.json'

        filepath = self.saves_dir / filename

        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(game_state, f, indent=2, ensure_ascii=False)
            return str(filepath)
        except Exception as e:
            raise IOError(f"게임 저장 실패: {e}")

    def load_game(self, filename):
        """
        저장된 게임을 불러옵니다.

        Args:
            filename: 불러올 파일명

        Returns:
            게임 상태 딕셔너리
        """
        if not filename.endswith('.json'):
            filename += '.json'

        filepath = self.saves_dir / filename

        if not filepath.exists():
            raise FileNotFoundError(f"저장 파일을 찾을 수 없습니다: {filename}")

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            raise IOError(f"게임 불러오기 실패: {e}")

    def list_saved_games(self):
        """
        저장된 게임 목록을 반환합니다.

        Returns:
            저장된 게임 파일명 리스트 (최신순)
        """
        saves = list(self.saves_dir.glob("*.json"))
        saves.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        return [save.name for save in saves]

    def delete_saved_game(self, filename):
        """
        저장된 게임을 삭제합니다.

        Args:
            filename: 삭제할 파일명

        Returns:
            성공 여부
        """
        if not filename.endswith('.json'):
            filename += '.json'

        filepath = self.saves_dir / filename

        if filepath.exists():
            filepath.unlink()
            return True
        return False

    def save_config(self, config_data, filename="config.json"):
        """
        게임 설정을 저장합니다.

        Args:
            config_data: 설정 데이터 딕셔너리
            filename: 설정 파일명

        Returns:
            저장된 파일의 전체 경로
        """
        if not filename.endswith('.json'):
            filename += '.json'

        filepath = self.config_dir / filename

        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, indent=2, ensure_ascii=False)
            return str(filepath)
        except Exception as e:
            raise IOError(f"설정 저장 실패: {e}")

    def load_config(self, filename="config.json"):
        """
        게임 설정을 불러옵니다.

        Args:
            filename: 설정 파일명

        Returns:
            설정 데이터 딕셔너리 (파일이 없으면 기본 설정 반환)
        """
        if not filename.endswith('.json'):
            filename += '.json'

        filepath = self.config_dir / filename

        if not filepath.exists():
            # 기본 설정 반환
            return {
                'rows': 10,
                'cols': 10,
                'mines': 10,
                'difficulty': 'medium'
            }

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            raise IOError(f"설정 불러오기 실패: {e}")

    def get_save_info(self, filename):
        """
        저장 파일의 정보를 반환합니다.

        Args:
            filename: 파일명

        Returns:
            파일 정보 딕셔너리 (크기, 수정 시간 등)
        """
        if not filename.endswith('.json'):
            filename += '.json'

        filepath = self.saves_dir / filename

        if not filepath.exists():
            return None

        stat = filepath.stat()
        return {
            'filename': filename,
            'size': stat.st_size,
            'modified': datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
            'path': str(filepath)
        }

    def export_save(self, filename, export_path):
        """
        저장 파일을 다른 위치로 복사합니다.

        Args:
            filename: 원본 파일명
            export_path: 내보낼 경로

        Returns:
            성공 여부
        """
        if not filename.endswith('.json'):
            filename += '.json'

        source = self.saves_dir / filename
        destination = Path(export_path)

        if not source.exists():
            raise FileNotFoundError(f"저장 파일을 찾을 수 없습니다: {filename}")

        try:
            import shutil
            shutil.copy2(source, destination)
            return True
        except Exception as e:
            raise IOError(f"파일 내보내기 실패: {e}")

    def import_save(self, import_path, filename=None):
        """
        외부 저장 파일을 불러옵니다.

        Args:
            import_path: 가져올 파일 경로
            filename: 저장할 파일명 (None이면 원본 파일명 사용)

        Returns:
            저장된 파일의 전체 경로
        """
        source = Path(import_path)

        if not source.exists():
            raise FileNotFoundError(f"파일을 찾을 수 없습니다: {import_path}")

        if filename is None:
            filename = source.name

        if not filename.endswith('.json'):
            filename += '.json'

        destination = self.saves_dir / filename

        try:
            import shutil
            shutil.copy2(source, destination)
            return str(destination)
        except Exception as e:
            raise IOError(f"파일 가져오기 실패: {e}")
