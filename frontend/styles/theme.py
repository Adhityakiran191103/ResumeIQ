
"""
ResumeIQ visual theme.

Centralizes the application's CSS styling.
"""


CUSTOM_CSS = """
<style>

/* Main application background */

.stApp {
    background-color: #F5F7FB;
}

/* Main content spacing */

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1450px;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 1px solid #E5EAF2;
}

/* Dashboard heading */

.dashboard-header h1 {
    color: #17365D;
    font-size: 34px;
    font-weight: 800;
    margin-bottom: 5px;
}

.dashboard-header p {
    color: #64748B;
    font-size: 15px;
    margin-bottom: 28px;
}

/* Metric cards */

.dashboard-card {
    background: #FFFFFF;
    border: 1px solid #E5EAF2;
    border-radius: 13px;
    padding: 22px;
    min-height: 145px;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
}

.card-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 23px;
    margin-bottom: 15px;
}

.metric-description {
    font-size: 11px;
    color: #64748B;
}

.metric-title {
    color: #64748B;
    font-size: 13px;
    font-weight: 500;
}

.metric-value {
    color: #17365D;
    font-size: 25px;
    font-weight: 750;
    margin-top: 5px;
}

/* Workflow cards */

.workflow-card {
    background: #FFFFFF;
    border: 1px solid #E5EAF2;
    border-radius: 13px;
    padding: 22px;
    min-height: 190px;
}

.workflow-icon {
    font-size: 28px;
}

.workflow-card h3 {
    color: #17365D;
    font-size: 18px;
    margin-top: 10px;
}

.workflow-card p {
    color: #64748B;
    font-size: 13px;
    line-height: 1.7;
}

/* Buttons */

.stButton > button {
    border-radius: 8px;
    min-height: 42px;
    font-weight: 600;
}

/* Section headings */

h2, h3 {
    color: #17365D;
}

/* Responsive layout */

@media (max-width: 768px) {

    .dashboard-header h1 {
        font-size: 26px;
    }

    .dashboard-card {
        margin-bottom: 12px;
    }

}

</style>
"""


def apply_theme():
    """Apply the shared ResumeIQ CSS theme."""

    import streamlit as st

    st.markdown(
        CUSTOM_CSS,
        unsafe_allow_html=True,
    )
