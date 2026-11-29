
"""
ResumeIQ Resume Upload Component
---------------------------------

Responsibilities:
1. Accept PDF and DOCX resumes.
2. Validate uploaded documents.
3. Connect uploaded bytes to the resume processing service.
4. Display extracted candidate information.
5. Store processing results in Streamlit session state.
6. Provide extracted-text debugging for development.
"""

from io import BytesIO
from pathlib import Path
from zipfile import BadZipFile, ZipFile

import streamlit as st

from frontend.services.resume_service import process_uploaded_resume


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

ALLOWED_EXTENSIONS = {"pdf", "docx"}


# --------------------------------------------------
# FILE VALIDATION
# --------------------------------------------------

def validate_resume_file(uploaded_file):
    """
    Validate file extension, size and basic file structure.

    Returns:
        tuple[bool, str]: validation status and message.
    """

    if uploaded_file is None:
        return False, "Please upload a resume."

    file_name = uploaded_file.name

    extension = Path(file_name).suffix.lower().lstrip(".")

    if extension not in ALLOWED_EXTENSIONS:
        return False, "Only PDF and DOCX files are supported."

    file_bytes = uploaded_file.getvalue()

    if not file_bytes:
        return False, "The uploaded file is empty."

    if len(file_bytes) > MAX_FILE_SIZE:
        return False, "File size exceeds the 10 MB limit."

    # PDF signature validation
    if extension == "pdf":

        if not file_bytes.startswith(b"%PDF-"):
            return False, "The file does not have a valid PDF signature."

    # DOCX validation
    elif extension == "docx":

        try:
            with ZipFile(BytesIO(file_bytes)) as archive:

                required_files = {
                    "[Content_Types].xml",
                    "word/document.xml",
                }

                if not required_files.issubset(
                    set(archive.namelist())
                ):
                    return False, (
                        "The file is not a valid DOCX document."
                    )

        except (BadZipFile, OSError):

            return False, "The uploaded DOCX file is corrupted."

    return True, "Resume validated successfully."


# --------------------------------------------------
# SESSION STATE MANAGEMENT
# --------------------------------------------------

def clear_resume_processing_state():
    """
    Clear previously extracted resume information.
    """

    keys_to_clear = [
        "resume_processing_result",
        "resume_processing_error",
        "resume_processing_success",
        "candidate_profile",
        "extracted_resume_document",
        "resume_processing_warnings",
    ]

    for key in keys_to_clear:
        st.session_state.pop(key, None)


# --------------------------------------------------
# CANDIDATE PROFILE DISPLAY
# --------------------------------------------------

def render_candidate_profile(profile):
    """
    Display the structured candidate profile.
    """

    st.divider()

    st.subheader("Extracted Candidate Profile")

    # Contact information
    contact = profile.contact

    col1, col2 = st.columns(2)

    with col1:

        st.write("**Full Name**")
        st.write(contact.full_name or "Not identified")

        st.write("**Email**")
        st.write(contact.email or "Not identified")

        st.write("**Phone**")
        st.write(contact.phone or "Not identified")

    with col2:

        st.write("**Location**")
        st.write(contact.location or "Not identified")

        st.write("**LinkedIn**")
        st.write(contact.linkedin_url or "Not identified")

        st.write("**GitHub**")
        st.write(contact.github_url or "Not identified")

    # Professional summary
    if profile.professional_summary:

        st.markdown("### Professional Summary")

        st.write(profile.professional_summary)

    # Skills
    st.markdown("### Skills")

    if profile.skills:

        skill_names = [
            skill.normalized_name
            for skill in profile.skills
        ]

        st.write(", ".join(skill_names))

    else:

        st.info("No recognized skills were extracted.")

    # Work experience
    st.markdown("### Work Experience")

    if profile.experience:

        for experience in profile.experience:

            title = (
                experience.job_title
                or "Job title not identified"
            )

            company = (
                experience.company
                or "Company not identified"
            )

            with st.expander(f"{title} — {company}"):

                st.write(
                    f"**Location:** "
                    f"{experience.location or 'Not identified'}"
                )

                st.write(
                    f"**Duration:** "
                    f"{experience.start_date or 'Unknown'} - "
                    f"{experience.end_date or 'Present'}"
                )

                if experience.responsibilities:

                    st.write("**Responsibilities**")

                    for responsibility in experience.responsibilities:
                        st.write(f"- {responsibility}")

                if experience.achievements:

                    st.write("**Achievements**")

                    for achievement in experience.achievements:
                        st.write(f"- {achievement}")

                if experience.technologies:

                    st.write("**Technologies**")

                    st.write(
                        ", ".join(experience.technologies)
                    )

    else:

        st.info("No work experience records were extracted.")

    # Education
    st.markdown("### Education")

    if profile.education:

        for education in profile.education:

            st.write(
                f"**{education.degree or 'Degree not identified'}**"
            )

            st.write(
                education.institution
                or "Institution not identified"
            )

            if education.field_of_study:

                st.write(
                    f"Field: {education.field_of_study}"
                )

            if education.start_date or education.end_date:

                st.write(
                    f"Duration: {education.start_date or 'Unknown'}"
                    f" - {education.end_date or 'Unknown'}"
                )

    else:

        st.info("No education records were extracted.")

    # Projects
    st.markdown("### Projects")

    if profile.projects:

        for project in profile.projects:

            with st.expander(
                project.project_name or "Unnamed project"
            ):

                st.write(
                    project.description
                    or "No description available."
                )

                if project.technologies:

                    st.write(
                        "**Technologies:** "
                        + ", ".join(project.technologies)
                    )

                if project.project_url:

                    st.write(
                        f"**Project URL:** {project.project_url}"
                    )

                if project.outcomes:

                    st.write("**Outcomes**")

                    for outcome in project.outcomes:
                        st.write(f"- {outcome}")

    else:

        st.info("No project records were extracted.")

    # Certifications
    if profile.certifications:

        st.markdown("### Certifications")

        for certification in profile.certifications:

            st.write(
                f"- {certification.certification_name}"
            )

    # Languages
    if profile.languages:

        st.markdown("### Languages")

        st.write(", ".join(profile.languages))

    # Achievements
    if profile.achievements:

        st.markdown("### Additional Achievements")

        for achievement in profile.achievements:

            st.write(f"- {achievement}")


# --------------------------------------------------
# PROCESSING RESULT DISPLAY
# --------------------------------------------------

def render_processing_result():
    """
    Display previously stored processing results.
    """

    if not st.session_state.get(
        "resume_processing_success",
        False,
    ):
        return

    result = st.session_state.get(
        "resume_processing_result"
    )

    if not result:
        return

    st.success("Resume successfully processed!")

    # Display extraction warnings
    warnings = st.session_state.get(
        "resume_processing_warnings",
        [],
    )

    if warnings:

        with st.expander("Processing Warnings"):

            for warning in warnings:
                st.warning(warning)

    # Display candidate profile
    profile = st.session_state.get(
        "candidate_profile"
    )

    if profile is not None:

        render_candidate_profile(profile)

    # --------------------------------------------------
    # DEVELOPER DEBUG: EXTRACTED RESUME TEXT
    # --------------------------------------------------

    document = st.session_state.get(
        "extracted_resume_document"
    )

    if document is not None:

        with st.expander(
            "Developer Debug: Extracted Resume Text"
        ):

            st.caption(
                "This is the normalized text extracted by "
                "the Phase 2 document-processing pipeline."
            )

            st.text_area(
                "Extracted document content",
                value=document.full_text,
                height=400,
                disabled=True,
                key="debug_extracted_resume_text",
            )


# --------------------------------------------------
# MAIN UPLOAD INTERFACE
# --------------------------------------------------

def render_resume_uploader():
    """
    Render the complete ResumeIQ upload and processing page.
    """

    st.title("📄 Upload Your Resume")

    st.write(
        "Upload your resume to extract candidate information "
        "and prepare it for ATS analysis."
    )

    st.info(
        "Supported formats: PDF and DOCX | "
        "Maximum file size: 10 MB"
    )

    st.markdown("### Select your resume")

    uploaded_file = st.file_uploader(
        "Choose a PDF or DOCX file",
        type=["pdf", "docx"],
        accept_multiple_files=False,
        help="Upload one resume file, up to 10 MB.",
        key="resume_file_uploader",
    )

    # --------------------------------------------------
    # NO FILE UPLOADED
    # --------------------------------------------------

    if uploaded_file is None:

        if st.session_state.get("resume_uploaded", False):

            st.success(
                "Previously uploaded: "
                + st.session_state.get(
                    "resume_file_name",
                    "Resume",
                )
            )

            render_processing_result()

        else:

            st.caption(
                "Upload a PDF or DOCX file to get started."
            )

        return

    # --------------------------------------------------
    # VALIDATE UPLOADED FILE
    # --------------------------------------------------

    is_valid, message = validate_resume_file(
        uploaded_file
    )

    if not is_valid:

        st.error(message)

        st.session_state.resume_uploaded = False

        st.session_state.pop(
            "resume_file_name",
            None,
        )

        st.session_state.pop(
            "resume_file_bytes",
            None,
        )

        clear_resume_processing_state()

        return

    file_bytes = uploaded_file.getvalue()

    file_name = uploaded_file.name

    # --------------------------------------------------
    # HANDLE NEW OR CHANGED UPLOAD
    # --------------------------------------------------

    previous_name = st.session_state.get(
        "resume_file_name"
    )

    previous_bytes = st.session_state.get(
        "resume_file_bytes"
    )

    if (
        previous_name != file_name
        or previous_bytes != file_bytes
    ):

        clear_resume_processing_state()

    # Store uploaded file in session state
    st.session_state.resume_uploaded = True

    st.session_state.resume_file_name = file_name

    st.session_state.resume_file_bytes = file_bytes

    # --------------------------------------------------
    # DISPLAY UPLOAD DETAILS
    # --------------------------------------------------

    st.success(message)

    file_extension = Path(
        file_name
    ).suffix.upper()

    file_size_kb = len(file_bytes) / 1024

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "File Name",
            file_name,
        )

    with col2:

        st.metric(
            "File Format",
            file_extension,
        )

    with col3:

        st.metric(
            "File Size",
            f"{file_size_kb:.2f} KB",
        )

    st.divider()

    # --------------------------------------------------
    # PROCESS RESUME
    # --------------------------------------------------

    if st.button(
        "Process Resume",
        key="process_resume_button",
        type="primary",
        use_container_width=True,
    ):

        with st.spinner(
            "Extracting document content and analyzing "
            "your resume..."
        ):

            result = process_uploaded_resume(
                file_name=file_name,
                file_bytes=file_bytes,
            )

        # Store complete processing result
        st.session_state.resume_processing_result = result

        st.session_state.resume_processing_success = (
            result["success"]
        )

        if result["success"]:

            st.session_state.candidate_profile = (
                result["profile"]
            )

            st.session_state.extracted_resume_document = (
                result["document"]
            )

            st.session_state.resume_processing_warnings = (
                result.get("warnings", [])
            )

            st.session_state.pop(
                "resume_processing_error",
                None,
            )

        else:

            st.session_state.resume_processing_error = (
                result.get(
                    "error",
                    "Resume processing failed.",
                )
            )

            st.session_state.pop(
                "candidate_profile",
                None,
            )

            st.session_state.pop(
                "extracted_resume_document",
                None,
            )

        st.rerun()

    # --------------------------------------------------
    # DISPLAY PROCESSING ERRORS
    # --------------------------------------------------

    if st.session_state.get(
        "resume_processing_error"
    ):

        st.error(
            st.session_state.resume_processing_error
        )

    # --------------------------------------------------
    # DISPLAY SUCCESSFUL PROCESSING RESULTS
    # --------------------------------------------------

    render_processing_result()

    # --------------------------------------------------
    # REMOVE UPLOADED RESUME
    # --------------------------------------------------

    if st.button(
        "Remove Uploaded Resume",
        key="remove_resume",
        use_container_width=True,
    ):

        st.session_state.resume_uploaded = False

        st.session_state.pop(
            "resume_file_name",
            None,
        )

        st.session_state.pop(
            "resume_file_bytes",
            None,
        )

        clear_resume_processing_state()

        st.rerun()
