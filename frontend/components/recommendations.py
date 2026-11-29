
"""ResumeIQ - Live ATS Recommendations Page."""

import streamlit as st


def to_dict(value):
    """Convert Pydantic models into dictionaries."""
    if hasattr(value, "model_dump"):
        return value.model_dump(mode="json")
    if isinstance(value, dict):
        return value
    return {}


def render_recommendations():
    st.title("ATS Recommendations")

    st.write(
        "Actionable recommendations based on your actual "
        "resume-to-job compatibility analysis."
    )

    st.divider()

    result = st.session_state.get("ats_result")

    if result is None:
        st.info(
            "Run ATS Analysis first to generate "
            "personalized recommendations."
        )
        return

    result = to_dict(result)
    recommendations = result.get("recommendations", [])

    # Display overall score.
    score = float(result.get("overall_score", 0))

    st.metric("Current ATS Score", f"{score:.1f}%")

    st.divider()
    st.subheader("Your Personalized Recommendations")

    if not recommendations:
        st.success("No recommendations were generated.")
        return

    st.caption(
        f"{len(recommendations)} recommendations generated "
        "from your ATS analysis."
    )

    priority_order = {
        "high": 0,
        "medium": 1,
        "low": 2,
    }

    recommendations = sorted(
        recommendations,
        key=lambda item: priority_order.get(
            str(item.get("priority", "medium")).lower(),
            1,
        ),
    )

    for index, recommendation in enumerate(recommendations, 1):
        title = recommendation.get(
            "title", f"Recommendation {index}"
        )
        description = recommendation.get("description", "")
        priority = str(
            recommendation.get("priority", "medium")
        ).lower()
        related = recommendation.get("related_requirement")
        evidence = recommendation.get("evidence")

        with st.container(border=True):
            st.subheader(f"{index}. {title}")

            if priority == "high":
                st.error("HIGH PRIORITY")
            elif priority == "medium":
                st.warning("MEDIUM PRIORITY")
            else:
                st.info("LOW PRIORITY")

            st.write(description)

            if related:
                st.caption(f"Related requirement: {related}")

            if evidence:
                st.markdown("**Supporting evidence**")
                st.write(evidence)

    st.divider()

    st.subheader("Next Step")
    st.write(
        "Review these recommendations before making changes "
        "to your resume. Do not add skills or experience "
        "that you cannot demonstrate."
    )
