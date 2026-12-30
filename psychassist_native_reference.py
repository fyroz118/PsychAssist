"""Streamlit UI for the medication, treatment-pathway and guideline reference."""
from __future__ import annotations

def render_reference_page(st, pd, drug_rows, protocol_rows, guideline_rows):
    st.title("Drug, Treatment & Guideline Reference")
    st.caption("Clinician-facing reference material. Not a prescribing instruction or substitute for current local guidance.")
    st.warning(
        "Verify Bangladesh registration, formulation, availability, product information, "
        "patient-specific contraindications and current national rules before prescribing. "
        "No dose or titration schedule is supplied by this reference."
    )
    tabs = st.tabs(["Medicines", "Treatment pathways", "Guidelines"])
    with tabs[0]:
        q = st.text_input("Search generic name, class, indication, caution or monitoring", key="native_ref_drug_search").strip().lower()
        rows = [r for r in drug_rows if not q or q in " ".join(map(str, r)).lower()]
        st.caption(f"{len(rows)} of {len(drug_rows)} medicine entries")
        for r in rows:
            name, cls, indications, cautions, monitoring, source, url = r[:7]
            with st.expander(f"{name} · {cls}"):
                st.markdown(f"**Indications:** {indications}")
                st.markdown(f"**Important cautions:** {cautions}")
                st.markdown(f"**Monitoring considerations:** {monitoring}")
                st.markdown(f"**Evidence/source:** {source}")
                if url:
                    st.markdown(f"[Open source]({url})")
                st.caption("Bangladesh registration and availability have not been independently verified in this entry.")
    with tabs[1]:
        q = st.text_input("Search condition or pathway", key="native_ref_protocol_search").strip().lower()
        rows = [r for r in protocol_rows if not q or q in " ".join(map(str, r)).lower()]
        st.caption(f"{len(rows)} of {len(protocol_rows)} treatment pathways")
        for r in rows:
            condition, summary, source, url = r[:4]
            with st.expander(condition):
                st.write(summary)
                st.markdown(f"**Source:** {source}")
                if url:
                    st.markdown(f"[Open guideline]({url})")
    with tabs[2]:
        q = st.text_input("Search guideline, organisation or topic", key="native_ref_guideline_search").strip().lower()
        rows = [r for r in guideline_rows if not q or q in " ".join(map(str, r)).lower()]
        if rows:
            frame = pd.DataFrame(rows, columns=["Guideline", "Organisation", "Reviewed / publication date", "Scope and notes", "URL"])
            st.dataframe(frame.drop(columns=["URL"]), use_container_width=True, hide_index=True)
            for r in rows:
                st.markdown(f"- **{r[0]}** — [Open source]({r[4]})")
        else:
            st.info("No matching guideline.")
    st.info(
        "Reference dates and external recommendations require periodic verification. "
        "Some entries cite international guidelines; these are not automatically Bangladesh national protocols."
    )
