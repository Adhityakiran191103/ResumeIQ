
"""
ResumeIQ - Job Description Component
------------------------------------

Responsibilities:
1. Collect job description details.
2. Validate user input.
3. Save job information in Streamlit session state.
4. Allow users to clear saved information.
5. Display validation and success messages.

Backend analysis will be connected in Phase 8.
"""

import streamlit as st


# ==========================================================
# 1. CONFIGURATION
# ==========================================================

MIN_DESCRIPTION_LENGTH = 50
MAX_DESCRIPTION_LENGTH = 20000


# ==========================================================
# 2. SESSION STATE INITIALIZATION
# ==========================================================

def initialize_job_description_state():
    """Initialize job-description-related session state."""

    defaults = {
        "job_title_input": "",
        "company_name_input": "",
        "job_location_input": "",
        "job_description_input": "",
        "job_title": "",
        "company_name": "",
        "job_location": "",
        "job_description": "",
        "job_description_saved": False,
        "job_description_error": "",
        "job_description_message": "",
    }

    for key, default_value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default_value


# ==========================================================
# 3. INPUT VALIDATION
# ==========================================================

def validate_job_description(description):
    """
    Validate the supplied job description.

    Returns:
        tuple[bool, str]: Validation status and message.
    """

    if not isinstance(description, str):
        return False, "Job description must be text."

    cleaned_description = description.strip()

    if not cleaned_description:
        return False, "Please enter a job description."

    if len(cleaned_description) < MIN_DESCRIPTION_LENGTH:
        return (
            False,
            f"Please enter at least {MIN_DESCRIPTION_LENGTH} characters."
        )

    if len(cleaned_description) > MAX_DESCRIPTION_LENGTH:
        return (
            False,
            f"Job description cannot exceed "
            f"{MAX_DESCRIPTION_LENGTH:,} characters."
        )

    return True, ""


# ==========================================================
# 4. SAVE JOB DESCRIPTION
# ==========================================================

def save_job_description():
    """Validate and save the job description."""

    description = st.session_state.get(
        "job_description_input", ""
    )

    is_valid, error_message = validate_job_description(
        description
    )

    if not is_valid:
        st.session_state.job_description_error = error_message
        st.session_state.job_description_message = ""
        return

    st.session_state.job_title = (
        st.session_state.get("job_title_input", "").strip()
    )

    st.session_state.company_name = (
        st.session_state.get("company_name_input", "").strip()
    )

    st.session_state.job_location = (
        st.session_state.get("job_location_input", "").strip()
    )

    st.session_state.job_description = description.strip()
    st.session_state.job_description_saved = True

    st.session_state.job_description_error = ""
    st.session_state.job_description_message = (
        "Job description saved successfully!"
    )


# ==========================================================
# 5. CLEAR JOB DESCRIPTION
# ==========================================================

def clear_job_description():
    """Clear the current job description and related fields."""

    st.session_state.job_title_input = ""
    st.session_state.company_name_input = ""
    st.session_state.job_location_input = ""
    st.session_state.job_description_input = ""

    st.session_state.job_title = ""
    st.session_state.company_name = ""
    st.session_state.job_location = ""
    st.session_state.job_description = ""

    st.session_state.job_description_saved = False
    st.session_state.job_description_error = ""
    st.session_state.job_description_message = ""


# ==========================================================
# 6. SAVED JOB DESCRIPTION PREVIEW
# ==========================================================

def render_saved_job_description():
    """Display the saved job description."""

    if not st.session_state.job_description_saved:
        return

    st.markdown("### Saved Job Description")

    job_title = st.session_state.job_title or "Not specified"
    company = st.session_state.company_name or "Not specified"
    location = st.session_state.job_location or "Not specified"

    col1, col2, col3 = st.columns(3)

    with col1:
        st.caption("Job Title")
        st.write(job_title)

    with col2:
        st.caption("Company")
        st.write(company)

    with col3:
        st.caption("Location")
        st.write(location)

    st.markdown("**Job Description**")

    st.text_area(
        "Saved description",
        value=st.session_state.job_description,
        height=200,
        disabled=True,
        label_visibility="collapsed",
        key="saved_job_description_preview",
    )

    st.success("Your job description is ready for analysis.")


# ==========================================================
# 7. MAIN JOB DESCRIPTION INTERFACE
# ==========================================================

def render_job_description():
    """Render the complete job description interface."""

    initialize_job_description_state()

    # ----------------------------------------------
    # Page heading
    # ----------------------------------------------

    st.title("Job Description 🎯")

    st.write(
        "Add the job description you want ResumeIQ to "
        "compare against your resume."
    )

    st.divider()

    # ----------------------------------------------
    # Job details
    # ----------------------------------------------

    st.markdown("### Job Information")

    col1, col2 = st.columns(2)

    with col1:
        st.text_input(
            "Job Title (Optional)",
            placeholder="Example: Data Engineer Intern",
            key="job_title_input",
        )

    with col2:
        st.text_input(
            "Company Name (Optional)",
            placeholder="Example: Company Name",
            key="company_name_input",
        )

    st.text_input(
        "Job Location (Optional)",
        placeholder="Example: Paris, France",
        key="job_location_input",
    )

    st.write("")

    # ----------------------------------------------
    # Job description editor
    # ----------------------------------------------

    st.markdown("### Job Description")

    st.caption(
        "Paste the complete job description below. "
        "Include responsibilities, qualifications and skills."
    )

    st.text_area(
        "Enter job description",
        placeholder=(
            "Paste the job description here...\n\n"
            "Example:\n"
            "We are looking for a Data Engineer Intern "
            "with knowledge of Python, SQL, ETL pipelines "
            "and cloud technologies..."
        ),
        height=300,
        max_chars=MAX_DESCRIPTION_LENGTH,
        key="job_description_input",
    )

    current_length = len(
        st.session_state.job_description_input
    )

    st.caption(
        f"{current_length:,} / {MAX_DESCRIPTION_LENGTH:,} characters"
    )

    # ----------------------------------------------
    # Validation messages
    # ----------------------------------------------

    if st.session_state.job_description_error:
        st.error(st.session_state.job_description_error)

    if st.session_state.job_description_message:
        st.success(st.session_state.job_description_message)

    # ----------------------------------------------
    # Save and clear buttons
    # ----------------------------------------------

    save_col, clear_col = st.columns(2)

    with save_col:
        st.button(
            "Save Job Description",
            key="save_job_description_button",
            type="primary",
            use_container_width=True,
            on_click=save_job_description,
        )

    with clear_col:
        st.button(
            "Clear All",
            key="clear_job_description_button",
            use_container_width=True,
            on_click=clear_job_description,
        )

    st.write("")

    # ----------------------------------------------
    # Saved information preview
    # ----------------------------------------------

    render_saved_job_description()

    # ----------------------------------------------
    # Backend integration information
    # ----------------------------------------------

    st.divider()

    st.info(
        "Your job description is currently saved in the "
        "application session. Job requirement extraction, "
        "skill identification and ATS comparison will be "
        "connected during Phase 8."
    )
