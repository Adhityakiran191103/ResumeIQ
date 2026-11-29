
"""
ResumeIQ Resume Processing Service
-----------------------------------

Connects:
1. Uploaded resume bytes
2. Phase 2 document-processing pipeline
3. Phase 3 unified resume analyzer

The uploaded file is temporarily written to disk because
the existing document-processing pipeline accepts a file path.
"""

from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from document_processing.pipeline import process_resume
from resume_analysis.analyzer import analyze_resume_file_text


def process_uploaded_resume(
    file_name: str,
    file_bytes: bytes,
    default_region: str | None = None,
) -> dict[str, Any]:
    """
    Process an uploaded PDF or DOCX resume.

    Returns a dictionary containing:
    - success
    - file_name
    - document
    - profile
    - warnings
    - error (if unsuccessful)
    - failed_stage (if unsuccessful)
    """

    # 1. Validate uploaded data.
    if not file_name or not isinstance(file_name, str):
        return {
            "success": False,
            "error": "A valid filename is required.",
            "failed_stage": "input_validation",
        }

    if not isinstance(file_bytes, bytes) or not file_bytes:
        return {
            "success": False,
            "error": "Uploaded file is empty or invalid.",
            "failed_stage": "input_validation",
        }

    safe_file_name = Path(file_name).name
    extension = Path(safe_file_name).suffix.lower()

    if extension not in {".pdf", ".docx"}:
        return {
            "success": False,
            "error": "Only PDF and DOCX files are supported.",
            "failed_stage": "input_validation",
        }

    try:
        # 2. Create a temporary file because process_resume()
        #    accepts a filesystem path rather than uploaded bytes.
        with TemporaryDirectory(prefix="resumeiq_") as temp_dir:
            resume_path = Path(temp_dir) / safe_file_name
            resume_path.write_bytes(file_bytes)

            # 3. Phase 2: extract and normalize document content.
            processing_result = process_resume(resume_path)

            if not processing_result.success:
                return {
                    "success": False,
                    "file_name": safe_file_name,
                    "error": processing_result.error
                    or "Document processing failed.",
                    "failed_stage": processing_result.failed_stage
                    or "document_processing",
                    "warnings": (
                        processing_result.document.warnings
                        if processing_result.document
                        else []
                    ),
                }

            document = processing_result.document

            if document is None or not document.full_text.strip():
                return {
                    "success": False,
                    "file_name": safe_file_name,
                    "error": "No readable text was extracted from the resume.",
                    "failed_stage": "document_extraction",
                    "warnings": (
                        document.warnings if document else []
                    ),
                }

            # 4. Phase 3: analyze the extracted plain text.
            analysis_result = analyze_resume_file_text(
                file_name=safe_file_name,
                extracted_text=document.full_text,
                default_region=default_region,
            )

            if not analysis_result.success or analysis_result.profile is None:
                return {
                    "success": False,
                    "file_name": safe_file_name,
                    "error": "; ".join(analysis_result.errors)
                    or "Resume analysis failed.",
                    "failed_stage": "resume_analysis",
                    "warnings": (
                        document.warnings + analysis_result.warnings
                    ),
                }

            # 5. Return structured results.
            return {
                "success": True,
                "file_name": safe_file_name,
                "document": document,
                "profile": analysis_result.profile,
                "warnings": (
                    document.warnings + analysis_result.warnings
                ),
            }

    except OSError as error:
        return {
            "success": False,
            "file_name": safe_file_name,
            "error": f"Temporary file operation failed: {error}",
            "failed_stage": "temporary_file",
        }

    except Exception as error:
        return {
            "success": False,
            "file_name": safe_file_name,
            "error": f"Resume processing failed: {type(error).__name__}: {error}",
            "failed_stage": "unexpected_error",
        }
