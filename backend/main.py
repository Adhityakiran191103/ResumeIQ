
# ==========================================================
# ResumeIQ - MAIN BACKEND APPLICATION
# File: backend/main.py
# Purpose: Create the FastAPI application and API endpoints.
# ==========================================================


# ----------------------------------------------------------
# SECTION 1: Import required libraries
# ----------------------------------------------------------

from fastapi import FastAPI
from datetime import datetime, timezone

# Import centralized application settings
from config.settings import settings


# ----------------------------------------------------------
# SECTION 2: Initialize the FastAPI application
# ----------------------------------------------------------

# FastAPI creates our backend application.
# The title and debug configuration come from settings.py.

app = FastAPI(
    title=settings.app_name,
    description="AI-powered Resume Intelligence and Optimization Platform",
    version="0.1.0",
    debug=settings.debug
)


# ----------------------------------------------------------
# SECTION 3: Create the root endpoint
# ----------------------------------------------------------

# GET / is the welcome endpoint.
# It confirms that our application is responding.

@app.get("/")
def root():

    return {
        "message": "Welcome to ResumeIQ!",
        "application": settings.app_name,
        "version": "0.1.0",
        "status": "running"
    }


# ----------------------------------------------------------
# SECTION 4: Create the health-check endpoint
# ----------------------------------------------------------

# GET /health checks whether the backend is operational.
# Monitoring tools and other services can use this endpoint.

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "application": settings.app_name,
        "environment": settings.app_env,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


# ----------------------------------------------------------
# SECTION 5: Application startup information
# ----------------------------------------------------------

# This endpoint configuration is intentionally lightweight.
# We will add resume-processing routes in later phases.
