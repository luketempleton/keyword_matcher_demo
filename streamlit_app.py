import streamlit as st

from .engine import load_dataset, load_themes_from_text_or_file, run_matching


def main():
    st.title("Opportunity Keyword Finder (Demo)")
    st.write(
        "Upload an opportunities dataset and a YAML file of themes to run fuzzy keyword matching."
    )

    with st.sidebar:
        st.header("Settings")
        strictness = st.selectbox("Matching strictness", ["Strict", "Medium", "Broad"], index=1)

    uploaded_file = st.file_uploader("Upload CSV or Excel dataset", type=["csv", "xlsx"])

    st.subheader("Themes (YAML)")
    yaml_text = st.text_area(
        "Paste YAML themes here (optional)",
        height=200,
        placeholder="Digital:\n  - 'cloud migration'\n  - 'data platform'\n\nSocial Impact:\n  - 'community'\n  - 'local suppliers'\n",
    )
    yaml_file = st.file_uploader("...or upload a YAML file", type=["yml", "yaml"])

    run_button = st.button("Run keyword search")

    if run_button:
        if uploaded_file is None:
            st.error("Please upload a dataset file first.")
            return

        try:
            df = load_dataset(uploaded_file)
        except Exception as e:
            st.error(f"Could not load dataset: {e}")
            return

        try:
            themes = load_themes_from_text_or_file(yaml_text, yaml_file)
        except Exception as e:
            st.error(f"Could not load themes: {e}")
            return

        with st.spinner("Running matching..."):
            matched_df, summary_by_theme, top_entities, excel_bytes, text_summary = run_matching(
                df, themes, strictness
            )

        st.success("Done!")

        st.subheader("Summary")
        st.text(text_summary)

        st.subheader("Matches by Theme")
        st.dataframe(summary_by_theme)

        st.subheader("Top Entities")
        st.dataframe(top_entities)

        st.subheader("Matched Opportunities (Preview)")
        st.dataframe(matched_df.head())

        st.download_button(
            label="Download Excel results",
            data=excel_bytes,
            file_name="keyword_matches.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

        st.download_button(
            label="Download text summary",
            data=text_summary,
            file_name="keyword_summary.txt",
            mime="text/plain",
        )


if __name__ == "__main__":
    main()
