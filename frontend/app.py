
"""ResumeIQ - Main Streamlit Application."""

import sys
from pathlib import Path

# Add the project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from frontend.styles.theme import apply_theme
from frontend.components.dashboard import render_dashboard
from frontend.components.resume_uploader import render_resume_uploader
from frontend.components.job_description import render_job_description
from frontend.components.ats_analysis import render_ats_analysis
from frontend.components.recommendations import render_recommendations
from frontend.components.resume_improvements import render_resume_improvements
from frontend.components.export_resume import render_export_resume


PAGES = [
    "Dashboard",
    "Upload Resume",
    "Job Description",
    "ATS Analysis",
    "Recommendations",
    "Resume Improvements",
    "Export Resume",
]


def initialize_app_state():
    """Initialize session state without overwriting existing values."""

    defaults = {
        "navigation": "Dashboard",
        "resume_uploaded": False,
        "candidate_profile": None,
        "job_description": "",
        "job_description_saved": False,
        "ats_result": None,
        "improvement_result": None,
        "export_requested": None,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_selected_page(page):
    """Render the selected application page."""

    if page == "Dashboard":
        render_dashboard()

    elif page == "Upload Resume":
        render_resume_uploader()

    elif page == "Job Description":
        render_job_description()

    elif page == "ATS Analysis":
        render_ats_analysis()

    elif page == "Recommendations":
        render_recommendations()

    elif page == "Resume Improvements":
        render_resume_improvements()

    elif page == "Export Resume":
        render_export_resume()


def main():
    st.set_page_config(
        page_title="ResumeIQ",
        page_icon="📄",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    initialize_app_state()
    apply_theme()

    with st.sidebar:
        st.markdown("# 📄 ResumeIQ")
        st.caption("AI-powered ATS Resume Optimizer")
        st.divider()

        st.radio(
            "NAVIGATION",
            PAGES,
            key="navigation",
        )

        st.divider()
        st.caption("ResumeIQ | Resume Optimization")

    render_selected_page(st.session_state.navigation)


if __name__ == "__main__":
    main()
