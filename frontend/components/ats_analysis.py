
"""ResumeIQ - Live ATS Analysis Component."""

import streamlit as st

from frontend.services.analysis_service import analyze_job_and_score


def to_dict(value):
    """Convert Pydantic models into dictionaries."""
    if hasattr(value, "model_dump"):
        return value.model_dump(mode="json")
    if isinstance(value, dict):
        return value
    return {}


def render_ats_analysis():
    st.title("ATS Resume Analysis")
    st.write(
        "Evaluate how closely your resume matches "
        "your target job description."
    )

    st.divider()

    # Read uploaded resume and saved job description.
    candidate_profile = st.session_state.get("candidate_profile")
    job_description = st.session_state.get("job_description", "")

    # Input validation.
    if candidate_profile is None:
        st.warning("Please upload and process your resume first.")
        return

    if not job_description or not job_description.strip():
        st.warning("Please add and save a job description first.")
        return

    st.success("Resume and job description are ready for analysis.")

    # Run real ATS scoring.
    if st.button("Run ATS Analysis", type="primary", use_container_width=True):
        try:
            with st.spinner("Analysing your resume against the job..."):
                results = analyze_job_and_score(
                    candidate_profile,
                    job_description,
                )

                st.session_state["job_analysis_result"] = (
                    results["job_result"]
                )
                st.session_state["ats_result"] = (
                    results["ats_result"]
                )

            st.success("ATS analysis completed successfully!")

        except Exception as error:
            st.error(f"ATS analysis failed: {error}")
            return

    # Retrieve actual scoring result.
    result = st.session_state.get("ats_result")

    if result is None:
        st.info("Click 'Run ATS Analysis' to calculate your actual ATS score.")
        return

    result = to_dict(result)

    st.divider()
    st.subheader("Overall ATS Compatibility")

    overall_score = float(result.get("overall_score", 0))

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Overall ATS Score", f"{overall_score:.1f}%")

    with col2:
        st.metric(
            "Skill Matches",
            sum(
                1 for item in result.get("skill_matches", [])
                if item.get("match_level") != "missing"
            ),
        )

    st.progress(max(0.0, min(overall_score / 100, 1.0)))

    # Category breakdown.
    st.divider()
    st.subheader("Score Breakdown")

    breakdown = result.get("score_breakdown", {})

    categories = [
        ("Required Skills", "required_skills"),
        ("Preferred Skills", "preferred_skills"),
        ("Experience", "experience"),
        ("Education", "education"),
        ("Certifications", "certifications"),
        ("Languages", "languages"),
    ]

    for title, key in categories:
        category = breakdown.get(key, {})
        score = category.get("score", 0)
        matched = category.get("matched_count", 0)
        total = category.get("total_count", 0)

        with st.container(border=True):
            st.markdown(f"**{title}**")
            st.progress(max(0.0, min(float(score) / 100, 1.0)))
            st.caption(
                f"{float(score):.1f}% | {matched} matched out of {total}"
            )

    # Strengths.
    st.divider()
    st.subheader("Your Strengths")

    strengths = result.get("strengths", [])

    if strengths:
        for strength in strengths:
            st.success(strength)
    else:
        st.info("No strengths were identified.")

    # Missing requirements.
    st.subheader("Missing Requirements")

    missing = result.get("missing_requirements", [])

    if missing:
        for requirement in missing:
            st.warning(requirement)
    else:
        st.success("No missing requirements were reported.")

    # Recommendations.
    st.divider()
    st.subheader("ATS Recommendations")

    recommendations = result.get("recommendations", [])

    if recommendations:
        for recommendation in recommendations:
            with st.container(border=True):
                st.markdown(f"**{recommendation.get('title', 'Recommendation')}**")
                st.write(recommendation.get("description", ""))
                st.caption(
                    f"Priority: {recommendation.get('priority', 'medium')}"
                )
    else:
        st.info("No recommendations available.")

    # Individual skill matches.
    st.divider()
    st.subheader("Skill Matching Details")

    skill_matches = result.get("skill_matches", [])

    if skill_matches:
        for match in skill_matches:
            level = match.get("match_level", "missing")
            icon = "✅" if level != "missing" else "❌"

            st.write(
                f"{icon} **{match.get('skill_name', 'Unknown')}** "
                f"— {level}"
            )
    else:
        st.info("No individual skill matches are available.")
