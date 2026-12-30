from psychassist_native_reference_data import DRUGS, PROTOCOLS, GUIDELINES

def test_native_reference_data_has_expected_sections():
    assert len(DRUGS) >= 24
    assert len(PROTOCOLS) >= 10
    assert len(GUIDELINES) >= 8

def test_drug_entries_have_source_and_url():
    assert all(len(row) >= 7 and row[0] and row[5] and row[6].startswith("https://") for row in DRUGS)

def test_protocol_entries_have_source_and_url():
    assert all(len(row) >= 4 and row[0] and row[2] and row[3].startswith("https://") for row in PROTOCOLS)

def test_guideline_entries_have_source_and_url():
    assert all(len(row) >= 5 and row[0] and row[4].startswith("https://") for row in GUIDELINES)
