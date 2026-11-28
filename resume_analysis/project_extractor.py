
"""
ResumeIQ - Project and Achievement Extractor

Responsibilities:
1. Detect project and achievement sections.
2. Extract project names and descriptions.
3. Identify project technologies.
4. Extract responsibilities and outcomes.
5. Extract project URLs.
6. Remove duplicate standalone achievements.

The extractor preserves original resume evidence.
It does not invent candidate information.
"""

import re

from resume_analysis.schemas import Project


# =========================================================
# 1. SECTION HEADINGS
# =========================================================

PROJECT_HEADINGS = {
    "projects",
    "personal projects",
    "academic projects",
    "key projects",
    "selected projects",
    "project experience",
}

ACHIEVEMENT_HEADINGS = {
    "achievements",
    "key achievements",
    "accomplishments",
    "awards and achievements",
}

OTHER_SECTION_HEADINGS = {
    "experience",
    "work experience",
    "professional experience",
    "employment",
    "education",
    "skills",
    "technical skills",
    "certifications",
    "certificates",
    "languages",
    "summary",
    "professional summary",
    "profile",
    "contact",
    "interests",
    "publications",
    "references",
}


# =========================================================
# 2. TECHNOLOGY DICTIONARY
# =========================================================

# Dictionary keys are the canonical technology names.
# Values contain alternative names used in resumes.

PROJECT_TECHNOLOGIES = {
    "python": ["python"],
    "java": ["java"],
    "javascript": ["javascript", "js"],
    "sql": ["sql", "structured query language"],
    "postgresql": ["postgresql", "postgres"],
    "mysql": ["mysql"],
    "mongodb": ["mongodb"],
    "sqlite": ["sqlite"],
    "oracle database": ["oracle database"],
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "scikit-learn": ["scikit-learn", "scikit learn", "sklearn"],
    "tensorflow": ["tensorflow"],
    "pytorch": ["pytorch"],
    "machine learning": ["machine learning"],
    "deep learning": ["deep learning"],
    "power bi": ["power bi"],
    "tableau": ["tableau"],
    "streamlit": ["streamlit"],
    "fastapi": ["fastapi"],
    "flask": ["flask"],
    "django": ["django"],
    "spring boot": ["spring boot"],
    "react": ["react"],
    "html": ["html"],
    "css": ["css"],
    "docker": ["docker"],
    "kubernetes": ["kubernetes", "k8s"],
    "aws": ["aws", "amazon web services"],
    "azure": ["azure", "microsoft azure"],
    "git": ["git"],
    "github": ["github"],
    "faiss": ["faiss"],
    "langchain": ["langchain"],
    "rag": ["rag", "retrieval augmented generation"],
}


# =========================================================
# 3. REGULAR EXPRESSIONS AND CONSTANTS
# =========================================================

BULLET_PATTERN = re.compile(
    r"^\s*(?:[-*•▪◦]|\d+[.)])\s*"
)

URL_PATTERN = re.compile(
    r"(?:https?://|www\.)[^\s<>]+",
    re.IGNORECASE,
)

ACHIEVEMENT_VERBS = {
    "improved",
    "increased",
    "decreased",
    "reduced",
    "achieved",
    "delivered",
    "developed",
    "automated",
    "optimized",
    "implemented",
    "generated",
    "saved",
    "accelerated",
    "streamlined",
}


# =========================================================
# 4. TEXT CLEANING
# =========================================================

def clean_line(line: str) -> str:
    """Remove bullet markers and surrounding whitespace."""

    line = line.strip()
    line = BULLET_PATTERN.sub("", line)

    return line.strip()


def clean_lines(text: str) -> list[str]:
    """
    Preserve bullet markers during initial cleaning.

    The project parser needs them to distinguish
    project titles from bullet-point content.
    """

    return [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]


def normalize_heading(line: str) -> str:
    """Normalize a section heading for comparison."""

    line = line.strip().lower()
    line = re.sub(r"[:\-]+$", "", line)
    line = re.sub(r"\s+", " ", line)

    return line.strip()


# =========================================================
# 5. SECTION EXTRACTION
# =========================================================

def extract_relevant_sections(text: str) -> dict[str, list[str]]:
    """
    Extract project and achievement sections.

    Unrelated sections are excluded.
    """

    sections = {
        "projects": [],
        "achievements": [],
    }

    current_section = None

    for line in clean_lines(text):

        heading = normalize_heading(line)

        if heading in PROJECT_HEADINGS:
            current_section = "projects"
            continue

        if heading in ACHIEVEMENT_HEADINGS:
            current_section = "achievements"
            continue

        if heading in OTHER_SECTION_HEADINGS:
            current_section = None
            continue

        if current_section:
            sections[current_section].append(line)

    return sections


# =========================================================
# 6. TECHNOLOGY EXTRACTION
# =========================================================

def extract_project_technologies(text: str) -> list[str]:
    """
    Extract known technologies from project text.

    Uses alphanumeric boundaries so that:
    - SQL matches SQL.
    - PostgreSQL matches PostgreSQL.
    - sklearn matches Scikit-learn.
    - Python does not match Pythonic.

    Each canonical technology is returned only once.
    """

    found = []

    for technology, aliases in PROJECT_TECHNOLOGIES.items():

        for alias in aliases:

            pattern = (
                r"(?<![A-Za-z0-9])"
                + re.escape(alias)
                + r"(?![A-Za-z0-9])"
            )

            if re.search(pattern, text, re.IGNORECASE):
                found.append(technology)
                break

    return found


# =========================================================
# 7. URL EXTRACTION
# =========================================================

def extract_project_url(text: str) -> str | None:
    """Extract the first project URL."""

    match = URL_PATTERN.search(text)

    if not match:
        return None

    url = match.group(0).rstrip(".,;:)]}")

    if url.lower().startswith("www."):
        url = "https://" + url

    return url


# =========================================================
# 8. ACHIEVEMENT IDENTIFICATION
# =========================================================

def is_achievement(line: str) -> bool:
    """
    Identify outcome-oriented statements.

    A measurable result or achievement verb can
    indicate an outcome.

    This function does not invent measurements.
    """

    lowered = line.lower()

    # Percentage-based outcomes.
    if re.search(r"\d+(?:\.\d+)?\s*%", line):
        return True

    # Other measurable outcomes.
    if re.search(
        r"\b\d+(?:\.\d+)?\s*"
        r"(?:users|records|customers|hours|days)\b",
        lowered,
    ):
        return True

    # Outcome-oriented verbs.
    return any(
        re.search(
            r"\b" + re.escape(verb) + r"\b",
            lowered,
        )
        for verb in ACHIEVEMENT_VERBS
    )


# =========================================================
# 9. PROJECT BLOCK SPLITTING
# =========================================================

def split_project_blocks(lines: list[str]) -> list[list[str]]:
    """
    Divide project section content into individual blocks.

    Assumption:
    A new project starts with a non-bullet title line
    following bullet content from the previous project.
    """

    blocks = []
    current_block = []
    previous_was_bullet = False

    for line in lines:

        is_bullet = bool(BULLET_PATTERN.match(line))

        # A new non-bullet line after bullet content
        # is treated as the next project title.
        if (
            current_block
            and not is_bullet
            and previous_was_bullet
            and not URL_PATTERN.search(line)
        ):
            blocks.append(current_block)
            current_block = []

        current_block.append(line)
        previous_was_bullet = is_bullet

    if current_block:
        blocks.append(current_block)

    return blocks


# =========================================================
# 10. BUILD PROJECT OBJECT
# =========================================================

def build_project(block: list[str]) -> Project | None:
    """Convert a project text block into a Project model."""

    if not block:
        return None

    project_name = clean_line(block[0])

    if not project_name:
        return None

    evidence = "\n".join(block)

    project_url = extract_project_url(evidence)

    description_lines = []
    responsibilities = []
    outcomes = []

    for line in block[1:]:

        # Identify bullet status before cleaning.
        is_bullet = bool(BULLET_PATTERN.match(line))

        cleaned = clean_line(line)

        if not cleaned:
            continue

        # URLs are stored separately.
        if URL_PATTERN.search(cleaned):
            continue

        # Classify outcome-oriented statements.
        if is_achievement(cleaned):
            outcomes.append(cleaned)

        # Remaining bullet statements are responsibilities.
        elif is_bullet:
            responsibilities.append(cleaned)

        # Non-bullet lines are descriptions.
        else:
            description_lines.append(cleaned)

    description = " ".join(description_lines) or None

    technologies = extract_project_technologies(evidence)

    return Project(
        project_name=project_name,
        description=description,
        technologies=technologies,
        responsibilities=responsibilities,
        outcomes=outcomes,
        project_url=project_url,
        evidence=evidence,
    )


# =========================================================
# 11. MAIN PROJECT EXTRACTION
# =========================================================

def extract_projects(text: str) -> list[Project]:
    """Extract all projects from resume text."""

    sections = extract_relevant_sections(text)

    project_lines = sections["projects"]

    if not project_lines:
        return []

    blocks = split_project_blocks(project_lines)

    projects = []

    for block in blocks:

        project = build_project(block)

        if project is not None:
            projects.append(project)

    return projects


# =========================================================
# 12. STANDALONE ACHIEVEMENTS
# =========================================================

def extract_standalone_achievements(text: str) -> list[str]:
    """
    Extract achievements from an explicit achievements section.

    Removes exact duplicate statements while preserving
    their original order.
    """

    sections = extract_relevant_sections(text)

    achievements = []
    seen = set()

    for line in sections["achievements"]:

        cleaned = clean_line(line)

        if not cleaned:
            continue

        normalized = cleaned.casefold()

        if normalized not in seen:
            achievements.append(cleaned)
            seen.add(normalized)

    return achievements


# =========================================================
# 13. COMBINED EXTRACTION
# =========================================================

def extract_projects_and_achievements(
    text: str,
) -> tuple[list[Project], list[str]]:
    """
    Extract projects and standalone achievements.

    Exact project outcomes are excluded from the
    standalone achievement list to avoid duplication.
    """

    projects = extract_projects(text)

    achievements = extract_standalone_achievements(text)

    project_outcomes = {
        outcome.casefold()
        for project in projects
        for outcome in project.outcomes
    }

    unique_achievements = [
        achievement
        for achievement in achievements
        if achievement.casefold() not in project_outcomes
    ]

    return projects, unique_achievements
