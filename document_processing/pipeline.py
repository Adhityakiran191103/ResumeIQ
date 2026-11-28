
"""
ResumeIQ - UNIFIED DOCUMENT PROCESSING PIPELINE

File: document_processing/pipeline.py

PURPOSE:
Connect validation, extraction and normalization into
one consistent document-processing workflow.

SUPPORTED FORMATS:
- PDF
- DOCX

OUTPUT:
DocumentProcessingResult containing a standardized
ExtractedDocument when processing succeeds.
"""

from pathlib import Path

from document_processing.validators import validate_resume_file

from document_processing.pdf_extractor import (
    extract_pdf_text,
    PDFExtractionError,
)

from document_processing.docx_extractor import extract_docx_text

from document_processing.normalizer import normalize_document

from document_processing.schemas import (
    DocumentType,
    DocumentBlock,
    ExtractedDocument,
    DocumentProcessingResult,
)


# ----------------------------------------------------------
# SECTION 1: Convert PDF extraction output into our schema
# ----------------------------------------------------------

def convert_pdf_to_document(
    pdf_result,
    file_name: str,
) -> ExtractedDocument:
    """
    Convert the PDF extractor's dataclass output into
    our common Pydantic ExtractedDocument schema.

    Why is this necessary?

    The PDF extractor returns PDFExtractionResult,
    whereas the DOCX extractor already returns
    DocumentProcessingResult.

    This adapter makes both formats compatible.
    """

    blocks = []

    # Process each extracted PDF page in document order.
    for page in pdf_result.pages:

        page_text = page.text.strip()

        if not page_text:
            continue

        # Split page content into meaningful paragraphs.
        paragraphs = [
            paragraph.strip()
            for paragraph in page_text.split("\n\n")
            if paragraph.strip()
        ]

        # If no double-line paragraph breaks exist,
        # preserve the complete page as one block.
        if not paragraphs:
            paragraphs = [page_text]

        for paragraph in paragraphs:

            blocks.append(
                DocumentBlock(
                    block_type="paragraph",
                    text=paragraph,
                    sequence_index=len(blocks),
                    page_number=page.page_number,
                )
            )

    # Combine all extracted pages into one text field.
    full_text = "\n\n".join(
        page.text.strip()
        for page in pdf_result.pages
        if page.text.strip()
    )

    # Convert PyMuPDF metadata values into strings.
    metadata = {}

    for key, value in (pdf_result.metadata or {}).items():

        if value is not None:
            metadata[str(key)] = str(value)

    # Record extraction limitations.
    warnings = []

    if not pdf_result.has_extractable_text:
        warnings.append(
            "No extractable text was found in the PDF. "
            "The document may contain scanned images. "
            "OCR support is not currently implemented."
        )

    return ExtractedDocument(
        file_name=file_name,
        document_type=DocumentType.PDF,
        page_count=pdf_result.total_pages,
        full_text=full_text,
        blocks=blocks,
        metadata=metadata,
        warnings=warnings,
        extraction_success=pdf_result.has_extractable_text,
    )


# ----------------------------------------------------------
# SECTION 2: Main unified processing function
# ----------------------------------------------------------

def process_resume(
    file_path: str | Path,
) -> DocumentProcessingResult:
    """
    Process an uploaded PDF or DOCX resume.

    Workflow:
    1. Validate the uploaded file.
    2. Detect its document type.
    3. Extract its content.
    4. Convert extraction output into a common schema.
    5. Normalize the extracted document.
    6. Return a standardized processing result.

    The function returns controlled errors rather than
    allowing expected processing failures to crash callers.
    """

    path = Path(file_path)

    # ------------------------------------------------------
    # STEP 1: Validate the uploaded file
    # ------------------------------------------------------

    validation_result = validate_resume_file(path)

    if not validation_result.is_valid:

        return DocumentProcessingResult(
            success=False,
            error=validation_result.message,
            failed_stage="validation",
        )

    # ------------------------------------------------------
    # STEP 2: Route the file to the correct extractor
    # ------------------------------------------------------

    document_type = validation_result.document_type

    try:

        if document_type == "pdf":

            # Extract PDF pages using PyMuPDF.
            pdf_result = extract_pdf_text(path)

            # Adapt PDF output to our common Pydantic schema.
            extracted_document = convert_pdf_to_document(
                pdf_result=pdf_result,
                file_name=path.name,
            )

        elif document_type == "docx":

            # DOCX extractor already returns our common schema.
            docx_result = extract_docx_text(path)

            if not docx_result.success:

                return DocumentProcessingResult(
                    success=False,
                    error=docx_result.error,
                    failed_stage=docx_result.failed_stage or "extraction",
                )

            if docx_result.document is None:

                return DocumentProcessingResult(
                    success=False,
                    error="DOCX extraction returned no document.",
                    failed_stage="extraction",
                )

            extracted_document = docx_result.document

        else:

            # Defensive check in case a new format is added
            # to validation without pipeline support.
            return DocumentProcessingResult(
                success=False,
                error=f"Unsupported document type: {document_type}",
                failed_stage="routing",
            )

    except PDFExtractionError as error:

        return DocumentProcessingResult(
            success=False,
            error=str(error),
            failed_stage="extraction",
        )

    except Exception as error:

        return DocumentProcessingResult(
            success=False,
            error=f"Document extraction failed: {error}",
            failed_stage="extraction",
        )

    # ------------------------------------------------------
    # STEP 3: Normalize the common document representation
    # ------------------------------------------------------

    try:

        normalized_document = normalize_document(
            extracted_document
        )

    except Exception as error:

        return DocumentProcessingResult(
            success=False,
            error=f"Document normalization failed: {error}",
            failed_stage="normalization",
        )

    # ------------------------------------------------------
    # STEP 4: Return the standardized processing result
    # ------------------------------------------------------

    return DocumentProcessingResult(
        success=True,
        document=normalized_document,
    )
