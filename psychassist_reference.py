"""Versioned, source-linked psychiatry reference library.

Educational decision-support reference for adult psychiatry. Content is
curated summaries, not a substitute for local formularies, product labels,
specialist judgement or current regulatory requirements.
"""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

from psychassist_reference_data import DRUGS, PROTOCOLS, GUIDELINES

DB_PATH = Path(os.environ.get(
    "PSYCHASSIST_REFERENCE_DB",
    str(Path(__file__).with_name("psychassist_reference.sqlite3")),
))
CONTENT_VERSION = "2026.12.30-adult-psychiatry-v1"


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(DB_PATH))
    connection.row_factory = sqlite3.Row
    return connection


def ensure_reference_database():
    connection = connect()
    connection.executescript("""
        CREATE TABLE IF NOT EXISTS reference_meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS reference_drugs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            generic_name TEXT NOT NULL UNIQUE,
            drug_class TEXT NOT NULL,
            common_uses TEXT NOT NULL,
            cautions TEXT NOT NULL,
            monitoring TEXT NOT NULL,
            source_name TEXT NOT NULL,
            source_url TEXT NOT NULL,
            review_status TEXT NOT NULL DEFAULT 'Needs local formulary verification',
            content_version TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS treatment_protocols (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            condition TEXT NOT NULL UNIQUE,
            pathway TEXT NOT NULL,
            source_name TEXT NOT NULL,
            source_url TEXT NOT NULL,
            review_status TEXT NOT NULL DEFAULT 'Educational summary; clinician verification required',
            content_version TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS clinical_guidelines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL UNIQUE,
            publisher TEXT NOT NULL,
            publication_or_update_date TEXT NOT NULL,
            scope_note TEXT NOT NULL,
            source_url TEXT NOT NULL,
            review_status TEXT NOT NULL DEFAULT 'External source; check live version',
            content_version TEXT NOT NULL
        );
    """)
    for name, drug_class, uses, cautions, monitoring, source_name, source_url in DRUGS:
        connection.execute("""
            INSERT INTO reference_drugs
            (generic_name, drug_class, common_uses, cautions, monitoring,
             source_name, source_url, content_version)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(generic_name) DO UPDATE SET
              drug_class=excluded.drug_class, common_uses=excluded.common_uses,
              cautions=excluded.cautions, monitoring=excluded.monitoring,
              source_name=excluded.source_name, source_url=excluded.source_url,
              content_version=excluded.content_version
        """, (name, drug_class, uses, cautions, monitoring, source_name, source_url, CONTENT_VERSION))
    for condition, pathway, source_name, source_url in PROTOCOLS:
        connection.execute("""
            INSERT INTO treatment_protocols
            (condition, pathway, source_name, source_url, content_version)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(condition) DO UPDATE SET
              pathway=excluded.pathway, source_name=excluded.source_name,
              source_url=excluded.source_url, content_version=excluded.content_version
        """, (condition, pathway, source_name, source_url, CONTENT_VERSION))
    for title, publisher, update_date, scope_note, source_url in GUIDELINES:
        connection.execute("""
            INSERT INTO clinical_guidelines
            (title, publisher, publication_or_update_date, scope_note,
             source_url, content_version)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(title) DO UPDATE SET
              publisher=excluded.publisher,
              publication_or_update_date=excluded.publication_or_update_date,
              scope_note=excluded.scope_note, source_url=excluded.source_url,
              content_version=excluded.content_version
        """, (title, publisher, update_date, scope_note, source_url, CONTENT_VERSION))
    connection.execute(
        "INSERT INTO reference_meta(key, value) VALUES('content_version', ?) "
        "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
        (CONTENT_VERSION,),
    )
    connection.commit()
    connection.close()


def search_drugs(query="", drug_class="All"):
    connection = connect()
    sql = "SELECT * FROM reference_drugs WHERE 1=1"
    params = []
    if query.strip():
        sql += " AND (generic_name LIKE ? OR drug_class LIKE ? OR common_uses LIKE ? OR cautions LIKE ?)"
        pattern = "%" + query.strip() + "%"
        params.extend([pattern] * 4)
    if drug_class != "All":
        sql += " AND drug_class = ?"
        params.append(drug_class)
    sql += " ORDER BY generic_name"
    rows = connection.execute(sql, params).fetchall()
    connection.close()
    return rows


def get_protocols(query=""):
    connection = connect()
    if query.strip():
        pattern = "%" + query.strip() + "%"
        rows = connection.execute(
            "SELECT * FROM treatment_protocols WHERE condition LIKE ? OR pathway LIKE ? ORDER BY condition",
            (pattern, pattern),
        ).fetchall()
    else:
        rows = connection.execute("SELECT * FROM treatment_protocols ORDER BY condition").fetchall()
    connection.close()
    return rows


def get_guidelines():
    connection = connect()
    rows = connection.execute(
        "SELECT * FROM clinical_guidelines ORDER BY publisher, title"
    ).fetchall()
    connection.close()
    return rows


def render_reference_page(st):
    import pandas as pd

    ensure_reference_database()
    st.title("Psychiatry Drug & Treatment Reference")
    st.caption(
        "Adult psychiatry reference library • Bangladesh context • "
        "source-linked educational summaries • content version " + CONTENT_VERSION
    )
    st.warning(
        "Reference only—not a prescription generator. No patient-specific dose or regimen "
        "is generated. Verify every medicine against current Bangladesh registration, "
        "DGDA-approved product information, local formulary, interactions and specialist guidance. "
        "This initial release does not yet contain a verified Bangladesh dose formulary."
    )
    tab_drugs, tab_protocols, tab_guidelines, tab_updates = st.tabs(
        ["Drug index", "Treatment pathways", "Guidelines", "Coverage & limitations"]
    )
    with tab_drugs:
        query = st.text_input("Search generic name, class, indication or caution", key="ref_drug_search")
        classes = ["All"] + sorted({item[1] for item in DRUGS})
        chosen_class = st.selectbox("Drug class", classes, key="ref_drug_class")
        rows = search_drugs(query, chosen_class)
        st.caption(str(len(rows)) + " reference entries")
        for row in rows:
            with st.expander(row["generic_name"] + " — " + row["drug_class"]):
                st.markdown("**Common uses**")
                st.write(row["common_uses"])
                st.markdown("**Important cautions**")
                st.write(row["cautions"])
                st.markdown("**Monitoring prompts**")
                st.write(row["monitoring"])
                st.caption("Source: " + row["source_name"] + " • " + row["review_status"])
                st.markdown("[Open source guideline](" + row["source_url"] + ")")
    with tab_protocols:
        query = st.text_input("Search condition or pathway", key="ref_protocol_search")
        rows = get_protocols(query)
        for row in rows:
            with st.expander(row["condition"]):
                st.write(row["pathway"])
                st.caption(row["source_name"] + " • " + row["review_status"])
                st.markdown("[Open source guideline](" + row["source_url"] + ")")
    with tab_guidelines:
        rows = get_guidelines()
        table = pd.DataFrame([{
            "Guideline": row["title"],
            "Publisher": row["publisher"],
            "Publication/update": row["publication_or_update_date"],
            "Scope": row["scope_note"],
            "Status": row["review_status"],
            "Source": row["source_url"],
        } for row in rows])
        st.dataframe(table, use_container_width=True, hide_index=True)
        for row in rows:
            st.markdown("- [" + row["title"] + "](" + row["source_url"] + ")")
    with tab_updates:
        st.markdown(
            "**Initial adult psychiatry coverage**\n"
            "- Antidepressants: SSRIs, SNRIs, TCA, mirtazapine and bupropion.\n"
            "- Antipsychotics: first- and second-generation agents, including clozapine.\n"
            "- Mood stabilisers: lithium, valproate, carbamazepine and lamotrigine.\n"
            "- ADHD agents and selected benzodiazepines.\n"
            "- Pathways: depression, schizophrenia/first-episode psychosis, bipolar mania/depression, "
            "GAD, panic disorder, OCD, PTSD, ADHD and delirium."
        )
        st.markdown(
            "**Newer specialist agents**\nCariprazine, lumateperone, brexpiprazole, esketamine and zuranolone are listed with jurisdiction-specific indications and cautions from current US FDA product information. These entries are not evidence of Bangladesh registration, supply or routine guideline-first-line status.\n\n**Not yet included**\n"
            "- Verified Bangladesh-specific dose ranges, brand/registration status, prices or stock.\n"
            "- Paediatric, pregnancy/perinatal and geriatric-specific regimens.\n"
            "- Full interaction checker, renal/hepatic dose adjustment tables and pharmacogenomics.\n"
            "- ECT/ketamine/esketamine protocols, substance-use detoxification protocols and emergency order sets.\n"
            "- Automated guideline update monitoring."
        )
        st.info(
            "Dose fields are intentionally withheld until verified against current Bangladesh-approved "
            "product information and a local formulary. The reference library records sources and "
            "review status so that future updates can be audited."
        )
