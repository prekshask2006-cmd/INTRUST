
from io import BytesIO
from pathlib import Path
import math

import fitz
import pytesseract
from PIL import (
    Image,
    ImageOps,
    ImageEnhance,
    ImageFilter,
    UnidentifiedImageError
)

from backend.app.services.text_analyzer import analyze_offer_text


MAX_FILE_SIZE = 8 * 1024 * 1024
MAX_PDF_PAGES = 20
MAX_IMAGE_PIXELS = 20_000_000
MAX_ANALYSIS_TEXT = 10_000

Image.MAX_IMAGE_PIXELS = MAX_IMAGE_PIXELS

ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}

OCR_CONFIG = "--oem 3 --psm 6"


def unavailable(message):
    return {
        "status": "unavailable",
        "analysis_type": "document",
        "summary": message,
        "risk_score": None,
        "risk_level": "unknown",
        "findings": [],
        "recommendations": [],
        "extraction": {
            "status": "unavailable"
        }
    }


def validate_document(file_bytes, filename):
    """Validate document size, extension and actual file signature."""

    if not isinstance(file_bytes, bytes) or not file_bytes:
        return None, "The uploaded file is empty."

    if len(file_bytes) > MAX_FILE_SIZE:
        return None, "File size exceeds the 8 MB limit."

    extension = Path(filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        return None, "Only PDF, JPG and PNG files are supported."

    if extension == ".pdf":
        if not file_bytes.startswith(b"%PDF-"):
            return None, "The file is not a valid PDF document."
        return "pdf", None

    if extension in {".jpg", ".jpeg"}:
        if not file_bytes.startswith(b"\xff\xd8\xff"):
            return None, "The file does not contain a valid JPEG image."
        return "image", None

    if extension == ".png":
        if not file_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
            return None, "The file does not contain a valid PNG image."
        return "image", None

    return None, "Unsupported document format."


def prepare_ocr_image(image):
    """
    Improve image readability before OCR.

    Enlarges small text, converts to grayscale,
    improves contrast and creates a thresholded version.
    """

    image = ImageOps.exif_transpose(image)

    width, height = image.size

    if width <= 0 or height <= 0:
        raise ValueError("Invalid image dimensions.")

    if width * height > MAX_IMAGE_PIXELS:
        raise ValueError("Image dimensions exceed the permitted limit.")

    image = image.convert("RGB")

    # Enlarge small images to improve character recognition.
    scale = 2 if width < 1600 else 1

    # Never exceed the configured pixel limit.
    if width * height * (scale ** 2) > MAX_IMAGE_PIXELS:
        scale = math.sqrt(MAX_IMAGE_PIXELS / (width * height))

    if scale > 1:
        new_size = (
            max(1, int(width * scale)),
            max(1, int(height * scale))
        )

        image = image.resize(
            new_size,
            Image.Resampling.LANCZOS
        )

    # Convert to grayscale.
    grayscale = ImageOps.grayscale(image)

    # Improve contrast and sharpen text edges.
    grayscale = ImageOps.autocontrast(grayscale)
    grayscale = ImageEnhance.Contrast(grayscale).enhance(1.5)
    grayscale = grayscale.filter(
        ImageFilter.UnsharpMask(radius=1, percent=150, threshold=3)
    )

    # Create a high-contrast black-and-white version.
    thresholded = grayscale.point(
        lambda pixel: 255 if pixel > 170 else 0
    )

    return grayscale, thresholded


def run_ocr(image):
    """Run OCR on enhanced and thresholded image versions."""

    grayscale, thresholded = prepare_ocr_image(image)

    first_result = pytesseract.image_to_string(
        grayscale,
        lang="eng",
        config=OCR_CONFIG,
        timeout=20
    ).strip()

    second_result = pytesseract.image_to_string(
        thresholded,
        lang="eng",
        config=OCR_CONFIG,
        timeout=20
    ).strip()

    # Use the result containing more readable text.
    if len(second_result) > len(first_result):
        return second_result

    return first_result


def extract_image_text(file_bytes):
    """Extract text from JPG or PNG images using enhanced OCR."""

    with Image.open(BytesIO(file_bytes)) as image:

        width, height = image.size

        if width * height > MAX_IMAGE_PIXELS:
            raise ValueError("Image dimensions exceed the permitted limit.")

        image.load()

        return run_ocr(image)


def extract_pdf_text(file_bytes):
    """Extract selectable PDF text and OCR scanned pages."""

    extracted_pages = []
    ocr_pages = 0

    with fitz.open(stream=file_bytes, filetype="pdf") as document:

        if document.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")

        if document.page_count == 0:
            raise ValueError("The PDF contains no pages.")

        if document.page_count > MAX_PDF_PAGES:
            raise ValueError(
                f"PDF exceeds the {MAX_PDF_PAGES}-page limit."
            )

        for page in document:
            page_text = page.get_text("text").strip()

            # OCR pages with little or no selectable text.
            if len(page_text) < 40:

                page_width = page.rect.width
                page_height = page.rect.height

                if page_width <= 0 or page_height <= 0:
                    raise ValueError("Invalid PDF page dimensions.")

                # Keep rendered page within the pixel limit.
                scale = min(
                    2.0,
                    math.sqrt(
                        MAX_IMAGE_PIXELS /
                        (page_width * page_height)
                    )
                )

                if scale < 0.1:
                    raise ValueError("PDF page dimensions are too large.")

                pixmap = page.get_pixmap(
                    matrix=fitz.Matrix(scale, scale),
                    alpha=False
                )

                image_bytes = pixmap.tobytes("png")

                with Image.open(BytesIO(image_bytes)) as image:
                    page_text = run_ocr(image).strip()

                ocr_pages += 1

            if page_text:
                extracted_pages.append(page_text)

    return "\n".join(extracted_pages), ocr_pages


def analyze_document(
    file_bytes: bytes,
    filename: str,
    claimed_company: str | None = None
) -> dict:
    """
    Validate a document, extract its text and analyze
    internship/job offer scam indicators.
    """

    document_type, validation_error = validate_document(
        file_bytes,
        filename
    )

    if validation_error:
        return unavailable(validation_error)

    try:
        if document_type == "pdf":
            extracted_text, ocr_pages = extract_pdf_text(file_bytes)

            extraction_method = (
                "pdf_text_and_ocr"
                if ocr_pages > 0
                else "pdf_text_extraction"
            )

        else:
            extracted_text = extract_image_text(file_bytes)
            ocr_pages = 1
            extraction_method = "image_ocr"

    except pytesseract.TesseractNotFoundError:
        return unavailable("OCR software is unavailable.")

    except RuntimeError:
        return unavailable("Document OCR timed out.")

    except (
        ValueError,
        UnidentifiedImageError,
        Image.DecompressionBombError
    ):
        return unavailable("The document could not be processed safely.")

    except Exception:
        return unavailable("Document extraction failed.")

    extracted_text = extracted_text.strip()

    if len(extracted_text) < 30:
        return {
            "status": "unavailable",
            "analysis_type": "document",
            "summary": (
                "Not enough readable text was found in the document. "
                "Try uploading a clearer document."
            ),
            "risk_score": None,
            "risk_level": "unknown",
            "findings": [],
            "recommendations": [
                "Upload a clearer scan or a document with selectable text."
            ],
            "extraction": {
                "status": "insufficient_text",
                "method": extraction_method,
                "character_count": len(extracted_text),
                "ocr_pages": ocr_pages
            }
        }

    was_truncated = len(extracted_text) > MAX_ANALYSIS_TEXT
    analysis_text = extracted_text[:MAX_ANALYSIS_TEXT]

    # Reuse the existing deterministic text analyzer.
    result = analyze_offer_text(
        text=analysis_text,
        claimed_company=claimed_company
    )

    result["analysis_type"] = "document"
    result["filename"] = Path(filename).name

    result["extraction"] = {
        "status": "success",
        "method": extraction_method,
        "character_count": len(extracted_text),
        "analyzed_character_count": len(analysis_text),
        "ocr_pages": ocr_pages,
        "truncated": was_truncated
    }

    if was_truncated:
        result["recommendations"] = list(
            result.get("recommendations", [])
        ) + [
            "The document was longer than the analysis limit. "
            "Only the first 10,000 extracted characters were analyzed."
        ]

    result["disclaimer"] = (
        "This report identifies risk indicators in the document. "
        "It does not guarantee that an offer is genuine or fraudulent."
    )

    return result
