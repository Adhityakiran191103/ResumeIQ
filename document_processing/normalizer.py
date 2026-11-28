
# ==========================================================
# ResumeIQ - DOCUMENT NORMALIZATION ENGINE
# File: document_processing/normalizer.py
#
# PURPOSE:
# Clean extracted document text while preserving
# the original document structure.
# ==========================================================

import re
import unicodedata

from document_processing.schemas import ExtractedDocument


# ----------------------------------------------------------
# SECTION 1: Normalize individual text values
# ----------------------------------------------------------

def normalize_text(text: str) -> str:
    """
    Normalize extracted text.

    - Standardize Unicode characters.
    - Remove null characters.
    - Normalize line endings.
    - Remove unnecessary spaces.
    - Preserve meaningful paragraph breaks.
    """

    if not isinstance(text, str):
        return ""

    # Standardize Unicode representation
    text = unicodedata.normalize("NFKC", text)

    # Normalize line endings
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Remove null characters
    text = text.replace("\x00", "")

    # Remove unwanted control characters
    text = "".join(
        char for char in text
        if char in "\n\t" or not unicodedata.category(char).startswith("C")
    )

    # Replace tabs and repeated spaces
    text = re.sub(r"[ \t]+", " ", text)

    # Remove spaces at the beginning and end of lines
    lines = [
        line.strip()
        for line in text.split("\n")
    ]

    text = "\n".join(lines)

    # Reduce excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


# ----------------------------------------------------------
# SECTION 2: Normalize individual document blocks
# ----------------------------------------------------------

def normalize_blocks(document: ExtractedDocument):

    normalized_blocks = []

    for block in document.blocks:

        # Normalize block text
        normalized_text = normalize_text(block.text)

        # Normalize table cells when available
        normalized_table = None

        if block.table_rows is not None:

            normalized_table = [
                [
                    normalize_text(cell)
                    for cell in row
                ]
                for row in block.table_rows
            ]

        # Preserve all other structural information
        normalized_block = block.model_copy(
            update={
                "text": normalized_text,
                "table_rows": normalized_table
            }
        )

        normalized_blocks.append(normalized_block)

    return normalized_blocks


# ----------------------------------------------------------
# SECTION 3: Normalize complete extracted document
# ----------------------------------------------------------

def normalize_document(
    document: ExtractedDocument
) -> ExtractedDocument:

    """
    Normalize an extracted PDF or DOCX document.

    Returns a new validated ExtractedDocument.
    """

    # Normalize individual blocks
    normalized_blocks = normalize_blocks(document)

    # Normalize complete extracted text
    normalized_full_text = normalize_text(
        document.full_text
    )

    # Reconstruct full text if it was not provided
    if not normalized_full_text and normalized_blocks:

        normalized_full_text = "\n\n".join(
            block.text
            for block in normalized_blocks
            if block.text
        )

    # Normalize warnings
    normalized_warnings = [
        normalize_text(warning)
        for warning in document.warnings
    ]

    # Prepare normalized document data
    document_data = document.model_dump()

    document_data.update({
        "full_text": normalized_full_text,
        "blocks": [
            block.model_dump()
            for block in normalized_blocks
        ],
        "warnings": normalized_warnings
    })

    # Validate the final normalized structure
    return ExtractedDocument.model_validate(document_data)
