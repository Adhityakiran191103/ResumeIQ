
"""
ResumeIQ - SKILL KNOWLEDGE DICTIONARY

File: resume_analysis/skill_dictionary.py

PURPOSE:
Maintain standardized skill names, categories
and common aliases.

Example:
Postgres -> PostgreSQL
Scikit Learn -> Scikit-learn

This dictionary will grow as ResumeIQ develops.
"""

from resume_analysis.schemas import SkillCategory


# ==========================================================
# SECTION 1: SKILL DEFINITIONS
# ==========================================================

# Each entry contains:
# - normalized_name: Standard skill name
# - category: SkillCategory enum
# - aliases: Alternative spellings or abbreviations

SKILL_DICTIONARY = [

    # ------------------------------------------------------
    # PROGRAMMING LANGUAGES
    # ------------------------------------------------------

    {
        "normalized_name": "Python",
        "category": SkillCategory.PROGRAMMING,
        "aliases": ["python", "py"],
    },

    {
        "normalized_name": "Java",
        "category": SkillCategory.PROGRAMMING,
        "aliases": ["java"],
    },

    {
        "normalized_name": "JavaScript",
        "category": SkillCategory.PROGRAMMING,
        "aliases": ["javascript", "js"],
    },

    {
        "normalized_name": "C++",
        "category": SkillCategory.PROGRAMMING,
        "aliases": ["c++"],
    },

    {
        "normalized_name": "C#",
        "category": SkillCategory.PROGRAMMING,
        "aliases": ["c#"],
    },

    {
        "normalized_name": "R",
        "category": SkillCategory.PROGRAMMING,
        "aliases": ["r programming"],
    },

    # ------------------------------------------------------
    # DATABASES
    # ------------------------------------------------------

    {
        "normalized_name": "SQL",
        "category": SkillCategory.DATABASE,
        "aliases": ["sql"],
    },

    {
        "normalized_name": "PostgreSQL",
        "category": SkillCategory.DATABASE,
        "aliases": ["postgresql", "postgres", "postgre sql"],
    },

    {
        "normalized_name": "MySQL",
        "category": SkillCategory.DATABASE,
        "aliases": ["mysql", "my sql"],
    },

    {
        "normalized_name": "MongoDB",
        "category": SkillCategory.DATABASE,
        "aliases": ["mongodb", "mongo db"],
    },

    {
        "normalized_name": "SQLite",
        "category": SkillCategory.DATABASE,
        "aliases": ["sqlite"],
    },

    {
        "normalized_name": "Oracle Database",
        "category": SkillCategory.DATABASE,
        "aliases": ["oracle database", "oracle db"],
    },

    # ------------------------------------------------------
    # CLOUD
    # ------------------------------------------------------

    {
        "normalized_name": "AWS",
        "category": SkillCategory.CLOUD,
        "aliases": [
            "aws",
            "amazon web services",
        ],
    },

    {
        "normalized_name": "Microsoft Azure",
        "category": SkillCategory.CLOUD,
        "aliases": [
            "azure",
            "microsoft azure",
        ],
    },

    {
        "normalized_name": "Google Cloud",
        "category": SkillCategory.CLOUD,
        "aliases": [
            "google cloud",
            "gcp",
        ],
    },

    # ------------------------------------------------------
    # DATA ANALYTICS
    # ------------------------------------------------------

    {
        "normalized_name": "Power BI",
        "category": SkillCategory.DATA_ANALYTICS,
        "aliases": ["power bi", "powerbi"],
    },

    {
        "normalized_name": "Pandas",
        "category": SkillCategory.DATA_ANALYTICS,
        "aliases": ["pandas"],
    },

    {
        "normalized_name": "NumPy",
        "category": SkillCategory.DATA_ANALYTICS,
        "aliases": ["numpy"],
    },

    {
        "normalized_name": "Excel",
        "category": SkillCategory.DATA_ANALYTICS,
        "aliases": ["excel", "microsoft excel"],
    },

    # ------------------------------------------------------
    # MACHINE LEARNING AND AI
    # ------------------------------------------------------

    {
        "normalized_name": "Machine Learning",
        "category": SkillCategory.MACHINE_LEARNING,
        "aliases": [
            "machine learning",
            "ml",
        ],
    },

    {
        "normalized_name": "Deep Learning",
        "category": SkillCategory.MACHINE_LEARNING,
        "aliases": [
            "deep learning",
            "dl",
        ],
    },

    {
        "normalized_name": "TensorFlow",
        "category": SkillCategory.MACHINE_LEARNING,
        "aliases": ["tensorflow"],
    },

    {
        "normalized_name": "PyTorch",
        "category": SkillCategory.MACHINE_LEARNING,
        "aliases": ["pytorch", "py torch"],
    },

    {
        "normalized_name": "Scikit-learn",
        "category": SkillCategory.MACHINE_LEARNING,
        "aliases": [
            "scikit-learn",
            "scikit learn",
            "sklearn",
        ],
    },

    # ------------------------------------------------------
    # WEB DEVELOPMENT
    # ------------------------------------------------------

    {
        "normalized_name": "HTML",
        "category": SkillCategory.WEB_DEVELOPMENT,
        "aliases": ["html", "html5"],
    },

    {
        "normalized_name": "CSS",
        "category": SkillCategory.WEB_DEVELOPMENT,
        "aliases": ["css", "css3"],
    },

    {
        "normalized_name": "React",
        "category": SkillCategory.WEB_DEVELOPMENT,
        "aliases": ["react", "react.js", "reactjs"],
    },

    {
        "normalized_name": "Spring Boot",
        "category": SkillCategory.WEB_DEVELOPMENT,
        "aliases": ["spring boot", "springboot"],
    },

    # ------------------------------------------------------
    # DEVOPS
    # ------------------------------------------------------

    {
        "normalized_name": "Docker",
        "category": SkillCategory.DEVOPS,
        "aliases": ["docker"],
    },

    {
        "normalized_name": "Kubernetes",
        "category": SkillCategory.DEVOPS,
        "aliases": ["kubernetes", "k8s"],
    },

    {
        "normalized_name": "Git",
        "category": SkillCategory.TOOLS,
        "aliases": ["git"],
    },

    {
        "normalized_name": "GitHub",
        "category": SkillCategory.TOOLS,
        "aliases": ["github"],
    },
]
