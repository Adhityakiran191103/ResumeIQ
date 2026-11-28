
# ==========================================================
# ResumeIQ - DOCX EXTRACTION ENGINE
# File: document_processing/docx_extractor.py
#
# PURPOSE:
# Extract structured content from Microsoft Word documents.
# Supports paragraphs, headings, tables, headers and footers.
# ==========================================================

from pathlib import Path

from docx import Document
from docx.oxml.text.paragraph import CT_P
from docx.oxml.table import CT_Tbl
from docx.text.paragraph import Paragraph
from docx.table import Table

from document_processing.schemas import (
    DocumentType,
    DocumentBlock,
    ExtractedDocument,
    DocumentProcessingResult,
)


# ----------------------------------------------------------
# SECTION 1: Extract paragraph information
# ----------------------------------------------------------

def extract_paragraph(paragraph, sequence_index):

    text = paragraph.text.strip()

    if not text:
        return None

    style_name = paragraph.style.name if paragraph.style else ""

    if style_name.lower().startswith(("heading", "title")):
        block_type = "heading"
    else:
        block_type = "paragraph"

    return DocumentBlock(
        block_type=block_type,
        text=text,
        sequence_index=sequence_index,
    )


# ----------------------------------------------------------
# SECTION 2: Extract table information
# ----------------------------------------------------------

def extract_table(table, sequence_index):

    table_rows = []

    for row in table.rows:

        row_data = []

        for cell in row.cells:
            cell_text = " ".join(
                paragraph.text.strip()
                for paragraph in cell.paragraphs
                if paragraph.text.strip()
            )

            row_data.append(cell_text)

        table_rows.append(row_data)

    table_text = "\n".join(
        " | ".join(row)
        for row in table_rows
    )

    if not table_text.strip():
        return None

    return DocumentBlock(
        block_type="table",
        text=table_text,
        sequence_index=sequence_index,
        table_rows=table_rows,
    )


# ----------------------------------------------------------
# SECTION 3: Extract headers and footers
# ----------------------------------------------------------

def extract_header_footer(container, block_type, blocks):

    for paragraph in container.paragraphs:

        text = paragraph.text.strip()

        if text:

            blocks.append(
                DocumentBlock(
                    block_type=block_type,
                    text=text,
                    sequence_index=len(blocks),
                )
            )

    for table in container.tables:

        table_block = extract_table(table, len(blocks))

        if table_block:

            # Preserve the header/footer classification
            table_block.block_type = block_type
            blocks.append(table_block)


# ----------------------------------------------------------
# SECTION 4: Main DOCX extraction function
# ----------------------------------------------------------

def extract_docx_text(file_path: str | Path) -> DocumentProcessingResult:

    file_path = Path(file_path)

    # Validate file existence
    if not file_path.exists():

        return DocumentProcessingResult(
            success=False,
            error=f"DOCX file not found: {file_path}",
            failed_stage="validation",
        )

    # Validate extension
    if file_path.suffix.lower() != ".docx":

        return DocumentProcessingResult(
            success=False,
            error="Unsupported document format. Expected .docx",
            failed_stage="validation",
        )

    try:

        # Open the Word document
        document = Document(str(file_path))

        blocks = []

        # --------------------------------------------------
        # SECTION 4A: Extract body content in document order
        # --------------------------------------------------

        for element in document.element.body.iterchildren():

            if isinstance(element, CT_P):

                paragraph = Paragraph(element, document)

                block = extract_paragraph(
                    paragraph,
                    len(blocks),
                )

                if block:
                    blocks.append(block)

            elif isinstance(element, CT_Tbl):

                table = Table(element, document)

                block = extract_table(
                    table,
                    len(blocks),
                )

                if block:
                    blocks.append(block)

        # --------------------------------------------------
        # SECTION 4B: Extract headers and footers
        # --------------------------------------------------

        for section in document.sections:

            extract_header_footer(
                section.header,
                "header",
                blocks,
            )

            extract_header_footer(
                section.footer,
                "footer",
                blocks,
            )

        # --------------------------------------------------
        # SECTION 4C: Extract document metadata
        # --------------------------------------------------

        properties = document.core_properties

        metadata = {
            "author": properties.author or "",
            "title": properties.title or "",
            "subject": properties.subject or "",
            "keywords": properties.keywords or "",
        }

        # DOCX page count is not reliably available through
        # python-docx, so we leave it as zero.

        full_text = "\n".join(
            block.text for block in blocks
        )

        warnings = [
            "DOCX page count is not available through "
            "python-docx."
        ]

        extraction_success = bool(full_text.strip())

        if not extraction_success:
            warnings.append(
                "No extractable text was found in the document."
            )

        # --------------------------------------------------
        # SECTION 4D: Build standardized output
        # --------------------------------------------------

        extracted_document = ExtractedDocument(

            file_name=file_path.name,

            document_type=DocumentType.DOCX,

            page_count=0,

            full_text=full_text,

            blocks=blocks,

            metadata=metadata,

            warnings=warnings,

            extraction_success=extraction_success,
        )

        return DocumentProcessingResult(
            success=True,
            document=extracted_document,
        )

    except Exception as error:

        return DocumentProcessingResult(
            success=False,
            error=f"Unable to extract DOCX content: {error}",
            failed_stage="extraction",
        )
