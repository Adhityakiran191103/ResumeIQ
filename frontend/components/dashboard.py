
"""
ResumeIQ Dashboard Component

Renders the main dashboard using Streamlit HTML components.
"""

import streamlit as st
from textwrap import dedent


# ==========================================================
# 1. NAVIGATION CALLBACK
# ==========================================================

def navigate_to(page: str) -> None:
    """Navigate to the selected application page."""
    st.session_state.navigation = page


# ==========================================================
# 2. METRIC CARD
# ==========================================================

def render_metric_card(title, value, description, icon):
    """Render an HTML-based dashboard metric card."""

    html = dedent(f"""
        <div class="dashboard-card">
            <div class="card-top">
                <span>{icon}</span>
                <span class="metric-description">{description}</span>
            </div>

            <div class="metric-title">{title}</div>
            <div class="metric-value">{value}</div>
        </div>
    """)

    st.html(html)


# ==========================================================
# 3. WORKFLOW CARD
# ==========================================================

def render_workflow_card(
    number,
    icon,
    title,
    description,
    button_label,
    target_page,
    button_key,
):
    """Render a workflow card and its navigation button."""

    html = dedent(f"""
        <div class="workflow-card">
            <div class="workflow-icon">{icon}</div>
            <h3>{number}. {title}</h3>
            <p>{description}</p>
        </div>
    """)

    st.html(html)

    st.button(
        button_label,
        key=button_key,
        use_container_width=True,
        on_click=navigate_to,
        args=(target_page,),
    )


# ==========================================================
# 4. DASHBOARD METRICS
# ==========================================================

def render_dashboard_metrics():
    """Display the three dashboard overview metrics."""

    st.markdown("### Your Overview")

    resume_uploaded = st.session_state.get(
        "resume_uploaded", False
    )

    job_description = st.session_state.get(
        "job_description", ""
    )

    resume_status = "Uploaded" if resume_uploaded else "Not Uploaded"

    job_status = "Added" if job_description.strip() else "Not Added"

    col1, col2, col3 = st.columns(3)

    with col1:
        render_metric_card(
            "Resume Status",
            resume_status,
            "Document status",
            "📄",
        )

    with col2:
        render_metric_card(
            "ATS Score",
            "--",
            "Awaiting analysis",
            "📊",
        )

    with col3:
        render_metric_card(
            "Job Description",
            job_status,
            "Target role status",
            "🎯",
        )


# ==========================================================
# 5. OPTIMIZATION WORKFLOW
# ==========================================================

def render_optimization_workflow():
    """Display resume upload and job-description workflow cards."""

    st.markdown("### Your Optimization Workflow")

    col1, col2 = st.columns(2)

    with col1:
        render_workflow_card(
            number="01",
            icon="📄",
            title="Upload Your Resume",
            description=(
                "Upload your existing PDF or DOCX resume. "
                "ResumeIQ will prepare it for structured analysis."
            ),
            button_label="Upload Resume →",
            target_page="Upload Resume",
            button_key="dashboard_upload",
        )

    with col2:
        render_workflow_card(
            number="02",
            icon="🎯",
            title="Add Job Description",
            description=(
                "Provide the target job description. "
                "ResumeIQ will identify required skills, "
                "qualifications and experience."
            ),
            button_label="Add Job Description →",
            target_page="Job Description",
            button_key="dashboard_job",
        )


# ==========================================================
# 6. OPTIMIZATION STAGES
# ==========================================================

def render_optimization_steps():
    """Display the remaining resume optimization stages."""

    st.markdown("### What Happens Next?")

    steps = [
        ("03", "ATS Analysis",
         "Compare your resume with target job requirements."),

        ("04", "Recommendations",
         "Identify missing skills, keywords and qualifications."),

        ("05", "Resume Optimization",
         "Review, accept or reject suggested improvements."),

        ("06", "Export Resume",
         "Generate your optimized PDF or DOCX resume."),
    ]

    for number, title, description in steps:

        with st.container(border=True):

            col1, col2 = st.columns([1, 8])

            with col1:
                st.markdown(f"### {number}")

            with col2:
                st.markdown(f"**{title}**")
                st.caption(description)


# ==========================================================
# 7. MAIN DASHBOARD
# ==========================================================

def render_dashboard():
    """Render the complete ResumeIQ dashboard."""

    # Welcome section
    welcome_html = dedent("""
        <div class="dashboard-header">
            <h1>Welcome to ResumeIQ 👋</h1>
            <p>
                Your intelligent workspace for resume analysis,
                ATS optimization and career improvement.
            </p>
        </div>
    """)

    st.html(welcome_html)

    # Overview metrics
    render_dashboard_metrics()

    st.write("")

    # Main workflow
    render_optimization_workflow()

    st.write("")

    # Remaining stages
    render_optimization_steps()

    st.write("")

    # Information message
    st.info(
        "ResumeIQ is designed to process your resume locally. "
        "Actual ATS scores, skill matches and recommendations "
        "will appear after backend integration in Phase 8."
    )
