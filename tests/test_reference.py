import sqlite3

import psychassist_reference as reference


def test_reference_database_seeds_and_is_searchable(tmp_path, monkeypatch):
    monkeypatch.setattr(reference, "DB_PATH", tmp_path / "reference.sqlite3")
    reference.ensure_reference_database()
    drugs = reference.search_drugs("lithium")
    assert drugs
    assert drugs[0]["generic_name"] == "Lithium"
    assert "renal" in drugs[0]["monitoring"].lower()
    assert reference.get_protocols("bipolar")
    assert reference.get_guidelines()


def test_reference_database_initialisation_is_idempotent(tmp_path, monkeypatch):
    monkeypatch.setattr(reference, "DB_PATH", tmp_path / "reference.sqlite3")
    reference.ensure_reference_database()
    reference.ensure_reference_database()
    connection = sqlite3.connect(str(reference.DB_PATH))
    count = connection.execute("SELECT COUNT(*) FROM reference_drugs").fetchone()[0]
    assert count == len(reference.DRUGS)
    connection.close()
