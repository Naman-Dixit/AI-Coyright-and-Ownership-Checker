import json
import pandas as pd
import plotly.express as px
import streamlit as st

from modules.analyzer import assess_submission
from modules.database import (
    initialize_database, save_assessment, get_assessments,
    get_assessment_by_id, delete_assessment
)
from modules.report_generator import create_pdf

st.set_page_config(
    page_title="AI Copyright & Ownership Checker",
    page_icon="©️",
    layout="wide",
    initial_sidebar_state="expanded"
)
initialize_database()

# Light styling with a clean dashboard layout.
st.markdown("""
<style>
.block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
.hero {
  padding: 1.35rem 1.5rem; border-radius: 16px;
  background: linear-gradient(120deg, #142b4a, #245b79);
  color: white; margin-bottom: 1.2rem;
}
.hero p {color: #e6eef5; margin-bottom: 0;}
.small-muted {color: #64748b; font-size: 0.9rem;}
div[data-testid="stMetric"] {
  border: 1px solid rgba(128,128,128,.2);
  padding: 12px; border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("© AICOC")
st.sidebar.caption("AI Copyright & Ownership Checker")
page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "New assessment", "Assessment history", "About & legal notes"]
)
st.sidebar.divider()
st.sidebar.caption("Local-first educational prototype • No external AI API")

def show_result(result, assessment_id=None):
    st.subheader("Assessment result")
    st.caption("Attention level is a triage indicator, not a legal risk probability.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Attention level", result["attention"])
    c2.metric("Review points", result["score"])
    c3.metric("Content type", result["content_type"])

    st.markdown("### Findings")
    for item in result["findings"]:
        level = item["level"]
        if level == "High attention":
            st.warning(f'**{item["area"]} — {level}**\n\n{item["detail"]}')
        elif level == "Review":
            st.info(f'**{item["area"]} — {level}**\n\n{item["detail"]}')
        else:
            st.success(f'**{item["area"]} — {level}**\n\n{item["detail"]}')

    st.markdown("### Ownership considerations")
    st.write(result["ownership_note"])

    st.markdown("### Suggested next steps")
    for recommendation in result["recommendations"]:
        st.markdown(f"- {recommendation}")

    st.markdown("### Your submitted information")
    st.json(result["input_summary"])

    pdf_bytes = create_pdf(result)
    filename = "copyright_assessment_report.pdf"
    st.download_button(
        "Download PDF report",
        data=pdf_bytes,
        file_name=filename,
        mime="application/pdf",
        use_container_width=False
    )
    st.caption(result["disclaimer"])

if page == "Dashboard":
    st.markdown("""
    <div class="hero">
      <h1>AI Copyright & Ownership Checker</h1>
      <p>Understand copyright considerations in AI-assisted and AI-generated content.</p>
    </div>
    """, unsafe_allow_html=True)

    records = get_assessments()
    total = len(records)
    high = sum(1 for x in records if x["attention"] == "High attention")
    review = sum(1 for x in records if x["attention"] == "Needs review")
    lower = sum(1 for x in records if x["attention"] == "Lower attention")

    a, b, c, d = st.columns(4)
    a.metric("Total assessments", total)
    b.metric("High attention", high)
    c.metric("Needs review", review)
    d.metric("Lower attention", lower)

    left, right = st.columns(2)
    with left:
        st.subheader("Assessment distribution")
        if records:
            df = pd.DataFrame(records)
            fig = px.pie(df, names="attention", hole=0.55)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No assessments yet. Create your first assessment.")
    with right:
        st.subheader("Content categories")
        if records:
            df = pd.DataFrame(records)
            counts = df["content_type"].value_counts().reset_index()
            counts.columns = ["Content type", "Count"]
            fig = px.bar(counts, x="Content type", y="Count")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Your content-type analytics will appear here.")

    st.subheader("Recent assessments")
    if records:
        st.dataframe(
            pd.DataFrame(records)[["id", "created_at", "title", "content_type", "attention"]],
            use_container_width=True, hide_index=True
        )
    else:
        st.write("Use **New assessment** in the sidebar to get started.")

elif page == "New assessment":
    st.title("New copyright assessment")
    st.write("Answer the questions as accurately as possible. The result depends on the information you provide.")

    with st.form("assessment_form"):
        st.subheader("A. Content details")
        title = st.text_input("Content title", placeholder="e.g. AI-generated product poster")
        creator = st.text_input("Creator / submitter name (optional)")
        content_type = st.selectbox("What type of content is it?", ["Text", "Image", "Music", "Video", "Other"])
        jurisdiction = st.selectbox("Which jurisdiction should the report discuss?", ["India", "United States", "Other / not specified"])

        st.subheader("B. How was it created?")
        ai_involvement = st.selectbox(
            "How was AI involved?",
            ["Fully AI-generated", "AI-assisted", "No AI used", "Not sure"]
        )
        ai_tool = st.text_input("AI tool used (optional)", placeholder="e.g. ChatGPT, an image generator, or none")
        human_contribution = st.selectbox(
            "What human creative contribution was made?",
            [
                "No meaningful human editing",
                "Minor corrections",
                "Some editing",
                "Substantial original editing",
                "Original elements and substantial editing",
                "Not sure"
            ]
        )
        human_details = st.text_area(
            "Describe your own creative contribution (optional)",
            placeholder="Explain what you wrote, changed, selected, arranged or created yourself."
        )

        st.subheader("C. Sources, permissions and licences")
        third_party = st.selectbox(
            "Does the content include or rely on third-party material?",
            ["No", "Yes", "Not sure"]
        )
        source_details = st.text_area(
            "Describe the source material (optional)",
            placeholder="List source titles, creators, URLs or other details. Do not upload private material."
        )
        permission = st.selectbox(
            "If third-party material is involved, have you obtained permission or identified another lawful basis?",
            ["Not applicable / no third-party material", "Yes", "No", "Not sure"]
        )
        licence = st.selectbox(
            "Have you checked the AI tool's terms and relevant content licences?",
            ["Checked; no restriction identified", "Restrictions apply", "Not checked", "Not applicable"]
        )
        commercial = st.radio("Will you use or distribute this commercially?", ["No", "Yes"], horizontal=True)
        source_recorded = st.checkbox("I have recorded the original sources and creators where known.")
        tool_terms_checked = st.checkbox("I have checked the current terms of the AI tool.")

        submitted = st.form_submit_button("Analyze copyright considerations", use_container_width=True)

    if submitted:
        if not title.strip():
            st.error("Please enter a content title.")
        else:
            normalized_permission = permission
            if permission == "Not applicable / no third-party material":
                normalized_permission = "Yes"
            normalized_licence = licence
            if licence == "Checked; no restriction identified":
                normalized_licence = "Checked"
            if licence == "Not applicable":
                normalized_licence = "Checked"

            data = {
                "title": title.strip(),
                "creator": creator.strip() or "Not provided",
                "content_type": content_type,
                "jurisdiction": jurisdiction,
                "ai_involvement": ai_involvement,
                "ai_tool": ai_tool,
                "human_contribution": human_contribution,
                "human_details": human_details,
                "third_party_material": third_party,
                "source_details": source_details,
                "permission_status": normalized_permission,
                "licence_status": normalized_licence,
                "commercial_use": commercial,
                "source_recorded": source_recorded,
                "tool_terms_checked": tool_terms_checked
            }
            result = assess_submission(data)
            new_id = save_assessment(result)
            st.session_state["latest_result"] = result
            st.session_state["latest_id"] = new_id
            st.success(f"Assessment completed and saved locally. Reference ID: {new_id}")

    if "latest_result" in st.session_state:
        show_result(st.session_state["latest_result"], st.session_state.get("latest_id"))

elif page == "Assessment history":
    st.title("Assessment history")
    records = get_assessments()
    if not records:
        st.info("No saved assessments yet.")
    else:
        df = pd.DataFrame(records)
        st.dataframe(
            df[["id", "created_at", "title", "content_type", "attention", "score"]],
            use_container_width=True, hide_index=True
        )
        selected_id = st.selectbox("Select an assessment to view", [r["id"] for r in records])
        selected = get_assessment_by_id(int(selected_id))
        if selected:
            show_result(selected, selected_id)
        st.divider()
        with st.expander("Delete an assessment"):
            delete_id = st.selectbox("Assessment ID to delete", [r["id"] for r in records], key="delete_id")
            if st.button("Delete selected assessment"):
                delete_assessment(int(delete_id))
                st.success("Assessment deleted. Refresh the page to update the list.")

elif page == "About & legal notes":
    st.title("About this project")
    st.write("""
    AI Copyright & Ownership Checker is an educational prototype that helps users
    organise information about AI-generated and AI-assisted content. It applies
    transparent rules to user answers and creates a review checklist.
    """)
    st.subheader("What this system can do")
    st.markdown("""
    - Collect structured information about the content creation process.
    - Highlight missing permissions, uncertain sources and unchecked terms.
    - Explain selected jurisdiction notes.
    - Keep a local history and generate PDF summaries.
    """)
    st.subheader("What this system cannot do")
    st.markdown("""
    - It cannot identify the actual copyright owner.
    - It cannot determine whether a work infringes another work.
    - It cannot inspect an image, audio file or text for copied material.
    - It cannot replace advice from a qualified copyright professional.
    - Its attention score is not a probability of infringement.
    """)
    st.subheader("Legal reference notes")
    st.markdown("""
    **India:** Section 2(d)(vi) of the Copyright Act, 1957 refers to the person
    who causes a computer-generated literary, dramatic, musical or artistic work
    to be created. Its application to particular generative-AI arrangements may
    require interpretation.

    **United States:** The U.S. Copyright Office's 2025 report discusses the
    need for sufficient human-authored expressive elements in AI outputs and
    states that prompts alone are not sufficient under its approach.

    **Licences:** Licence terms can impose conditions such as attribution,
    non-commercial use or share-alike requirements. Read the actual licence.
    """)
    st.subheader("Project references")
    st.markdown("""
    - [India Code — Copyright Act, 1957](https://www.indiacode.nic.in/indiacode/handle/123456789/1367)
    - [Copyright Office, Government of India — Copyright Act](https://copyright.gov.in/Copyright_Act_1957/chapter_i.html)
    - [U.S. Copyright Office — AI report, Part 2 (2025)](https://www.copyright.gov/newsnet/2025/1060.html)
    - [Creative Commons — Attribution 4.0](https://creativecommons.org/licenses/by/4.0/)
    """)
    st.warning(
        "Educational prototype only. The assessment is based on user-provided answers, "
        "is not legal advice, and does not determine copyright ownership or infringement."
    )
