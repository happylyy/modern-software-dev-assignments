from pathlib import Path

from ..app import db


def test_list_all_tables(monkeypatch, tmp_path, capsys):
    test_data_dir: Path = tmp_path / "data"
    test_db_path: Path = test_data_dir / "app.db"

    monkeypatch.setattr(db, "DATA_DIR", test_data_dir)
    monkeypatch.setattr(db, "DB_PATH", test_db_path)

    db.init_db()
    db.insert_note("seed note")

    with db.get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        )
        table_names = [row[0] for row in cursor.fetchall()]

    print("all db tables:", table_names)
    captured = capsys.readouterr()

    assert "notes" in table_names
    assert "action_items" in table_names
    assert "sqlite_sequence" in table_names
    assert "all db tables:" in captured.out
