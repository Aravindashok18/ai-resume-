import csv
import io
import sys
from pathlib import Path
from typing import List, Tuple

import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from resume_screening import ResumeMatcher  # noqa: E402
from resume_screening.parsers import extract_text_from_bytes  # noqa: E402


st.set_page_config(
    page_title="AI Resume Screening System",
    layout="wide",
)

st.title("AI Resume Screening System")
st.caption(
    "Explainable NLP matching for candidate review. Scores support human judgment; "
    "they should not be used as automatic hiring decisions."
)

with st.sidebar:
    st.header("How scoring works")
    st.markdown(
        """
        - **55%** TF-IDF text relevance
        - **35%** required skill coverage
        - **10%** experience alignment

        Personally identifying information is not used as a scoring feature.
        """
    )

job_description = st.text_area(
    "Job description",
    height=230,
    placeholder="Paste the responsibilities, required skills, and experience...",
)

input_mode = st.radio(
    "Resume input",
    ("Upload files", "Paste resume"),
    horizontal=True,
)

resumes: List[Tuple[str, str]] = []
if input_mode == "Upload files":
    uploaded_files = st.file_uploader(
        "Upload resumes",
        type=["txt", "md", "pdf", "docx"],
        accept_multiple_files=True,
    )
    for uploaded_file in uploaded_files:
        try:
            text = extract_text_from_bytes(uploaded_file.getvalue(), uploaded_file.name)
            if text:
                resumes.append((Path(uploaded_file.name).stem, text))
            else:
                st.warning("{} did not contain extractable text.".format(uploaded_file.name))
        except (RuntimeError, ValueError) as exc:
            st.error("{}: {}".format(uploaded_file.name, exc))
else:
    candidate_name = st.text_input("Candidate name", value="Candidate")
    resume_text = st.text_area(
        "Resume text",
        height=230,
        placeholder="Paste a resume here...",
    )
    if resume_text.strip():
        resumes.append((candidate_name.strip() or "Candidate", resume_text))

if st.button("Analyze candidates", type="primary", width="stretch"):
    if not job_description.strip():
        st.error("Add a job description before analyzing candidates.")
    elif not resumes:
        st.error("Add at least one resume.")
    else:
        with st.spinner("Comparing resumes with the role..."):
            results = ResumeMatcher().rank(job_description, resumes)
        st.session_state["screening_results"] = results

results = st.session_state.get("screening_results", [])
if results:
    st.subheader("Candidate ranking")
    ranking_rows = [
        {
            "Rank": index,
            "Candidate": result.candidate,
            "Overall score": result.score,
            "Recommendation": result.recommendation,
            "Text relevance": result.breakdown.text_relevance,
            "Skill coverage": result.breakdown.skill_coverage,
            "Experience alignment": result.breakdown.experience_alignment,
        }
        for index, result in enumerate(results, start=1)
    ]
    st.dataframe(ranking_rows, hide_index=True, width="stretch")

    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=ranking_rows[0].keys())
    writer.writeheader()
    writer.writerows(ranking_rows)
    st.download_button(
        "Download ranking as CSV",
        data=buffer.getvalue(),
        file_name="candidate_ranking.csv",
        mime="text/csv",
    )

    st.subheader("Candidate details")
    for result in results:
        with st.expander(
            "{} - {:.1f}% ({})".format(
                result.candidate, result.score, result.recommendation
            )
        ):
            first, second, third = st.columns(3)
            first.metric("Text relevance", "{:.1f}%".format(result.breakdown.text_relevance))
            second.metric("Skill coverage", "{:.1f}%".format(result.breakdown.skill_coverage))
            third.metric(
                "Experience alignment",
                "{:.1f}%".format(result.breakdown.experience_alignment),
            )
            st.markdown(
                "**Matched skills:** {}".format(
                    ", ".join(result.matched_skills) or "None detected"
                )
            )
            st.markdown(
                "**Missing job skills:** {}".format(
                    ", ".join(result.missing_skills) or "None"
                )
            )
            st.markdown(
                "**Keyword gaps:** {}".format(
                    ", ".join(result.keyword_gaps) or "None"
                )
            )
            if result.required_experience_years is not None:
                st.markdown(
                    "**Experience:** {} years detected / {} years requested".format(
                        result.detected_experience_years or 0,
                        result.required_experience_years,
                    )
                )
