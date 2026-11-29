
"""ResumeIQ - Live Resume Improvement Page."""

import streamlit as st

from ai_engine.improvement.improvement_engine import generate_improvements


def render_resume_improvements():
    st.title("Resume Improvements")

    st.write(
        "Generate evidence-based improvements tailored "
        "to your target job."
    )

    st.divider()

    profile = st.session_state.get("candidate_profile")

    if profile is None:
        st.warning("Please upload and process your resume first.")
        return

    job_result = st.session_state.get("job_analysis_result")
    job = getattr(job_result, "job", None) if job_result else None

    if job is None:
        st.info(
            "Run ATS Analysis first so improvements can be "
            "tailored to your target job."
        )
        return

    file_name = st.session_state.get(
        "resume_file_name", "resume"
    )

    if st.button(
        "Generate Resume Improvements",
        type="primary",
        use_container_width=True,
    ):
        try:
            with st.spinner("Generating evidence-based improvements..."):
                result = generate_improvements(
                    profile=profile,
                    file_name=file_name,
                    job=job,
                )

                st.session_state["improvement_result"] = result

        except Exception as error:
            st.error(f"Improvement generation failed: {error}")
            return

    result = st.session_state.get("improvement_result")

    if result is None:
        st.info(
            "Click the button above to generate your personalized "
            "resume improvements."
        )
        return

    if not result.success:
        st.error("Improvement generation was unsuccessful.")

        for error in result.errors:
            st.write(f"- {error}")

        return

    st.success("Resume improvements generated successfully!")

    st.subheader("Overall Summary")
    st.write(result.overall_summary)

    improvements = result.improvements

    if not improvements:
        st.info("No specific improvements were generated.")
    else:
        st.subheader("Suggested Improvements")

        for index, item in enumerate(improvements, 1):
            with st.container(border=True):
                st.markdown(f"### Suggestion {index}")

                st.caption(
                    f"Category: {item.improvement_type}"
                )

                st.markdown("**Original text**")
                st.write(item.original_text)

                st.markdown("**Improved version**")
                st.write(item.improved_text)

                st.markdown("**Reason for improvement**")
                st.write(item.reason)

    for warning in result.warnings:
        st.warning(warning)
