
"""ResumeIQ - Live Resume Export Page."""

import tempfile
from pathlib import Path

import streamlit as st

from ai_engine.improvement.docx_generator import generate_docx_resume
from ai_engine.improvement.pdf_generator import generate_pdf_resume


def render_export_resume():
    st.title("Export Optimized Resume")

    st.write(
        "Generate and download your improved resume "
        "in Word or PDF format."
    )

    st.divider()

    profile = st.session_state.get("candidate_profile")

    if profile is None:
        st.warning("Please upload and process your resume first.")
        return

    improvement_result = st.session_state.get("improvement_result")

    improvements = []

    if improvement_result is not None:
        improvements = getattr(
            improvement_result,
            "improvements",
            [],
        )

    if not improvements:
        st.info(
            "You can export your parsed resume profile. "
            "To include suggested changes, generate resume "
            "improvements first."
        )

    st.subheader("Your Export Options")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Word Document")
        st.caption("Editable Microsoft Word format.")

        if st.button("Generate DOCX", use_container_width=True):
            try:
                with st.spinner("Generating Word document..."):
                    with tempfile.TemporaryDirectory() as temp_dir:
                        output_path = Path(temp_dir) / "ResumeIQ_Resume.docx"

                        generate_docx_resume(
                            profile,
                            output_path,
                            improvements=improvements,
                        )

                        file_bytes = output_path.read_bytes()

                st.session_state["docx_export_bytes"] = file_bytes
                st.success("DOCX generated successfully!")

            except Exception as error:
                st.error(f"DOCX generation failed: {error}")

    with col2:
        st.markdown("### PDF Document")
        st.caption("Portable PDF format.")

        if st.button("Generate PDF", use_container_width=True):
            try:
                with st.spinner("Generating PDF document..."):
                    with tempfile.TemporaryDirectory() as temp_dir:
                        output_path = Path(temp_dir) / "ResumeIQ_Resume.pdf"

                        generate_pdf_resume(
                            profile,
                            output_path,
                            improvements=improvements,
                        )

                        file_bytes = output_path.read_bytes()

                st.session_state["pdf_export_bytes"] = file_bytes
                st.success("PDF generated successfully!")

            except Exception as error:
                st.error(f"PDF generation failed: {error}")

    st.divider()
    st.subheader("Download Your Resume")

    docx_bytes = st.session_state.get("docx_export_bytes")
    pdf_bytes = st.session_state.get("pdf_export_bytes")

    if docx_bytes:
        st.download_button(
            label="Download Word Resume",
            data=docx_bytes,
            file_name="ResumeIQ_Optimized_Resume.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            use_container_width=True,
        )

    if pdf_bytes:
        st.download_button(
            label="Download PDF Resume",
            data=pdf_bytes,
            file_name="ResumeIQ_Optimized_Resume.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

    if not docx_bytes and not pdf_bytes:
        st.info("Generate a document to enable its download.")
