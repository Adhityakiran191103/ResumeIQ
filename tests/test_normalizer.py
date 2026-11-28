
# ==========================================================
# ResumeIQ - DOCUMENT NORMALIZATION TESTS
# File: tests/test_normalizer.py
#
# PURPOSE:
# Verify that the normalization engine correctly cleans
# extracted text while preserving document structure.
# ==========================================================

import pytest

from document_processing.schemas import (
    DocumentType,
    DocumentBlock,
    ExtractedDocument
)

from document_processing.normalizer import (
    normalize_text,
    normalize_document
)


# ----------------------------------------------------------
# HELPER: Create a sample extracted document
# ----------------------------------------------------------

def create_sample_document():

    return ExtractedDocument(
        file_name="sample_resume.pdf",
        document_type=DocumentType.PDF,
        page_count=2,
        full_text="ADHITYA    KIRAN\n\nPython     SQL",
        blocks=[
            DocumentBlock(
                block_type="heading",
                text="ADHITYA    KIRAN",
                sequence_index=0,
                page_number=1
            ),
            DocumentBlock(
                block_type="paragraph",
                text="Python     SQL",
                sequence_index=1,
                page_number=1
            )
        ],
        metadata={"author": "Adhitya"},
        warnings=[],
        extraction_success=True
    )


# ----------------------------------------------------------
# TEST 1: Normalize repeated spaces
# ----------------------------------------------------------

def test_normalize_repeated_spaces():

    result = normalize_text(
        "Python     SQL       Machine Learning"
    )

    assert result == "Python SQL Machine Learning"


# ----------------------------------------------------------
# TEST 2: Normalize tabs
# ----------------------------------------------------------

def test_normalize_tabs():

    result = normalize_text(
        "Python\t\tSQL\t\tMachine Learning"
    )

    assert result == "Python SQL Machine Learning"


# ----------------------------------------------------------
# TEST 3: Normalize excessive blank lines
# ----------------------------------------------------------

def test_normalize_excessive_blank_lines():

    result = normalize_text(
        "Python\n\n\n\nSQL"
    )

    assert result == "Python\n\nSQL"


# ----------------------------------------------------------
# TEST 4: Normalize Unicode characters
# ----------------------------------------------------------

def test_normalize_unicode():

    result = normalize_text(
        "Ｐｙｔｈｏｎ"
    )

    assert result == "Python"


# ----------------------------------------------------------
# TEST 5: Remove null characters
# ----------------------------------------------------------

def test_remove_null_characters():

    result = normalize_text(
        "Python\x00SQL"
    )

    assert result == "PythonSQL"


# ----------------------------------------------------------
# TEST 6: Preserve meaningful paragraph breaks
# ----------------------------------------------------------

def test_preserve_paragraph_breaks():

    result = normalize_text(
        "Professional Summary\n\nWork Experience"
    )

    assert result == "Professional Summary\n\nWork Experience"


# ----------------------------------------------------------
# TEST 7: Normalize complete document blocks
# ----------------------------------------------------------

def test_normalize_document_blocks():

    document = create_sample_document()

    result = normalize_document(document)

    assert result.blocks[0].text == "ADHITYA KIRAN"

    assert result.blocks[1].text == "Python SQL"

    assert result.blocks[0].sequence_index == 0

    assert result.blocks[1].sequence_index == 1

    assert result.blocks[0].page_number == 1


# ----------------------------------------------------------
# TEST 8: Normalize table cells
# ----------------------------------------------------------

def test_normalize_table_cells():

    document = create_sample_document()

    document.blocks.append(
        DocumentBlock(
            block_type="table",
            text="Technical Skills",
            sequence_index=2,
            table_rows=[
                ["Python     SQL", "Machine    Learning"]
            ]
        )
    )

    result = normalize_document(document)

    assert result.blocks[2].table_rows == [
        ["Python SQL", "Machine Learning"]
    ]


# ----------------------------------------------------------
# TEST 9: Reconstruct missing full text
# ----------------------------------------------------------

def test_reconstruct_full_text():

    document = create_sample_document()

    document.full_text = ""

    result = normalize_document(document)

    assert result.full_text == (
        "ADHITYA KIRAN\n\nPython SQL"
    )


# ----------------------------------------------------------
# TEST 10: Preserve document metadata
# ----------------------------------------------------------

def test_preserve_document_metadata():

    document = create_sample_document()

    result = normalize_document(document)

    assert result.file_name == "sample_resume.pdf"

    assert result.document_type == DocumentType.PDF

    assert result.page_count == 2

    assert result.metadata["author"] == "Adhitya"

    assert result.extraction_success is True


# ----------------------------------------------------------
# TEST 11: Normalize warnings
# ----------------------------------------------------------

def test_normalize_warnings():

    document = create_sample_document()

    document.warnings = [
        "  Some     text   warning  "
    ]

    result = normalize_document(document)

    assert result.warnings == [
        "Some text warning"
    ]


# ----------------------------------------------------------
# TEST 12: Handle empty text
# ----------------------------------------------------------

def test_normalize_empty_text():

    result = normalize_text("")

    assert result == ""


# ==========================================================
# END OF NORMALIZATION TESTS
# ==========================================================
