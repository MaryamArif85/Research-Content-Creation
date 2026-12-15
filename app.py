import streamlit as st
from src.crew import run_content_pipeline

st.set_page_config(
    page_title="CrewAI Content Research & Generation Platform",
    page_icon="✍️",
    layout="wide",
)

st.title("CrewAI Content Research & Generation Platform")
st.caption(
    "5-Agent Pipeline: Research → Content Strategist → Content Writer → Editor & Fact-Checker → SEO"
)

if "topic_input" not in st.session_state:
    st.session_state.topic_input = "Impact of Artificial Intelligence in Healthcare"

col_sample, _ = st.columns([1, 3])
with col_sample:
    if st.button("Use Sample Topic"):
        st.session_state.topic_input = "Impact of Artificial Intelligence in Healthcare"

topic = st.text_input(
    "Enter a Topic",
    key="topic_input",
    placeholder="e.g., Impact of Artificial Intelligence in Healthcare",
)

run_clicked = st.button("Generate Content Report", type="primary")

if run_clicked:
    if not topic.strip():
        st.error("Please enter a valid topic before running the pipeline.")
    else:
        with st.spinner("Running 5 agents (Research, Strategy, Writing, Editing, SEO)..."):
            try:
                results = run_content_pipeline(topic.strip())
                st.session_state["pipeline_results"] = results
            except Exception as exc:
                st.error(f"Pipeline failed: {exc}")

if "pipeline_results" in st.session_state:
    res = st.session_state["pipeline_results"]
    st.success(f"Completed report for: **{res['topic']}**")

    st.download_button(
        label="Download Final Report (.md)",
        data=res["final_output"],
        file_name="final_report.md",
        mime="text/markdown",
    )

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "SEO & Final Report",
            "Edited Article & Fact-Check",
            "Strategy & Outline",
            "Research Brief",
        ]
    )

    with tab1:
        st.markdown(res["seo_and_report"])

    with tab2:
        st.markdown(res["edited_article"])

    with tab3:
        st.markdown(res["strategy"])

    with tab4:
        st.markdown(res["research"])