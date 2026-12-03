import argparse
from pathlib import Path

import psycopg
from src.database import Database
from src.exporters import JsonExporter, XmlExporter
from src.loader import DataLoader
from src.reports import ReportRepository


def input_file(value: str) -> Path:
    path = Path(value).expanduser()
    if not value.strip() or not path.is_file():
        raise argparse.ArgumentTypeError(f"File not found: {value}")
    return path


def prompt_for_file(label: str) -> Path:
    while True:
        value = input(f"{label} JSON file: ").strip()
        try:
            return input_file(value)
        except argparse.ArgumentTypeError as error:
            print(error)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Load student data and export room reports."
    )

    parser.add_argument(
        "--students",
        type=input_file,
        help="Students JSON file; prompted when loading data if omitted.",
    )
    parser.add_argument(
        "--rooms",
        type=input_file,
        help="Rooms JSON file; prompted when loading data if omitted.",
    )
    parser.add_argument(
        "--format",
        choices=("json", "xml"),
        default="json",
    )

    return parser.parse_args()


def main():
    args = parse_args()
    exporters = {
        "json": JsonExporter(),
        "xml": XmlExporter(),
    }

    exporter = exporters[args.format]

    with Database().connect() as connection:
        connection.autocommit = True
        loader = DataLoader(connection)
        reports = ReportRepository(connection)

        report_methods = {
            "2": reports.get_student_counts,
            "3": reports.get_avg_age,
            "4": reports.get_diff_age,
            "5": reports.get_diff_sex,
        }

        print("""
            1 — Load data
            2 — Student counts
            3 — Smallest average age
            4 — Largest age difference
            5 — Mixed-sex rooms
            0 — Exit

            Enter one or more actions separated by spaces.
            """)

        while True:
            try:
                actions = input("Actions: ").split()
            except (EOFError, KeyboardInterrupt):
                print("\nGoodbye!")
                break

            if actions == ["0"]:
                break

            valid_actions = {"1", *report_methods}

            if any(action not in valid_actions for action in actions):
                print("Unknown action. Use 1–5, or 0 to exit.")
                continue

            for action in actions:
                try:
                    if action == "1":
                        rooms_path = args.rooms or prompt_for_file("Rooms")
                        students_path = args.students or prompt_for_file("Students")

                    with connection.transaction():
                        if action == "1":
                            rooms_count = loader.load_rooms(rooms_path)
                            students_count = loader.load_students(students_path)
                        else:
                            result = report_methods[action]()

                    if action == "1":
                        print(f"Rooms processed: {rooms_count}")
                        print(f"Students processed: {students_count}")
                    else:
                        output_dir = Path(__file__).resolve().parents[1] / "output"
                        file_path = output_dir / f"report_{action}.{args.format}"
                        exporter.export(result, file_path)
                        print(f"Report saved: {file_path}")

                except (EOFError, KeyboardInterrupt):
                    print("\nGoodbye!")
                    return
                except (psycopg.Error, OSError, ValueError, KeyError) as error:
                    print(f"Action {action} failed: {error}")


if __name__ == "__main__":
    main()
