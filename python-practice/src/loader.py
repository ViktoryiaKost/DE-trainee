import json
from datetime import datetime
from pathlib import Path

from src.database import BaseRepository


class DataLoader(BaseRepository):
    @staticmethod
    def _read_json(file_path: Path) -> list[dict]:
        with file_path.open("r", encoding="utf-8") as file:
            records = json.load(file)

        if not isinstance(records, list):
            raise ValueError(f"Expected a JSON array in file {file_path}")

        return records

    def load_rooms(self, file_path: Path) -> int:
        rooms = self._read_json(file_path)
        rows = [(room["id"], room["name"]) for room in rooms]

        query = """
            INSERT INTO rooms (id, name)
            VALUES (%s, %s)
            ON CONFLICT (id) DO UPDATE
            SET name = EXCLUDED.name
        """

        self._execute_many(query, rows)

        return len(rows)

    def load_students(self, file_path: Path) -> int:
        students = self._read_json(file_path)
        rows = [
            (
                student["id"],
                student["name"],
                datetime.fromisoformat(student["birthday"]).date(),
                student["sex"],
                student["room"],
            )
            for student in students
        ]

        query = """
            INSERT INTO students (id, name, birthday, sex, room_id)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (id) DO UPDATE
            SET name = EXCLUDED.name,
                birthday = EXCLUDED.birthday,
                sex = EXCLUDED.sex,
                room_id = EXCLUDED.room_id
        """

        self._execute_many(query, rows)

        return len(rows)
