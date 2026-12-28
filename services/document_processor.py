

from pathlib import Path

import pymupdf
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph


# --------------------------------------------------
# 1. FILE VALIDATION
# --------------------------------------------------

def validate_file(file_path: str) -> None:
    """
    Validate that the file exists and has a supported extension.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if not path.is_file():
        raise ValueError(f"Path is not a file: {file_path}")

    supported_extensions = {".pdf", ".docx", ".txt"}

    if path.suffix.lower() not in supported_extensions:
        raise ValueError(
            f"Unsupported file format: {path.suffix}. "
            f"Supported formats: {supported_extensions}"
        )


# --------------------------------------------------
# 2. EXTRACT TEXT FROM PDF
# --------------------------------------------------

def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text from a PDF document.
    """

    extracted_parts = []

    with pymupdf.open(file_path) as document:
        for page in document:
            page_text = page.get_text()

            if page_text.strip():
                extracted_parts.append(page_text)

    return "\n".join(extracted_parts)


# --------------------------------------------------
# 3. EXTRACT TEXT FROM DOCX
# --------------------------------------------------

def extract_text_from_docx(file_path: str) -> str:
    """
    Extract text from a Word document.

    Preserves the order of paragraphs and tables.
    """

    document = Document(file_path)
    extracted_parts = []

    for element in document.iter_inner_content():

        if isinstance(element, Paragraph):

            if element.text.strip():
                extracted_parts.append(element.text)

        elif isinstance(element, Table):

            extracted_parts.append("\n--- Table ---")

            for row in element.rows:
                row_text = " | ".join(
                    cell.text.strip() for cell in row.cells
                )
                extracted_parts.append(row_text)

            extracted_parts.append("--- End Table ---")

    return "\n".join(extracted_parts)


# --------------------------------------------------
# 4. EXTRACT TEXT FROM TXT
# --------------------------------------------------

def extract_text_from_txt(file_path: str) -> str:
    """
    Extract text from a plain text file.
    """

    with open(file_path, "r", encoding="utf-8") as file:
        extracted_text = file.read()

    return extracted_text


# --------------------------------------------------
# 5. UNIFIED TEXT EXTRACTION
# --------------------------------------------------

def extract_text_from_file(file_path: str) -> str:
    """
    Extract text from a supported file format.
    """

    validate_file(file_path)

    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":
        extracted_text = extract_text_from_pdf(file_path)

    elif extension == ".docx":
        extracted_text = extract_text_from_docx(file_path)

    elif extension == ".txt":
        extracted_text = extract_text_from_txt(file_path)

    else:
        raise ValueError(f"Unsupported file format: {extension}")

    validate_extracted_text(extracted_text)

    return extracted_text


# --------------------------------------------------
# 6. EXTRACTED TEXT VALIDATION
# --------------------------------------------------

def validate_extracted_text(text: str) -> None:
    """
    Validate that the extracted text contains useful content.
    """

    if not text or not text.strip():
        raise ValueError("No text could be extracted from the document.")

    if len(text.strip()) < 20:
        raise ValueError(
            "Extracted text is too short. "
            "The document may be empty or contain only images."
        )


# --------------------------------------------------
# 7. SPLIT TEXT INTO CHUNKS
# --------------------------------------------------

def split_text_into_chunks(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 150
) -> list[str]:
    """
    Split text into paragraph-aware chunks.

    Attempts to preserve complete paragraphs when creating overlap.
    Long paragraphs are split into smaller pieces.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid overlap value.")

    # Step 1: Identify non-empty paragraphs
    paragraphs = [
        paragraph.strip()
        for paragraph in text.splitlines()
        if paragraph.strip()
    ]

    chunks = []
    current_chunk = []

    for paragraph in paragraphs:

        # Handle paragraphs larger than the chunk size
        if len(paragraph) > chunk_size:

            if current_chunk:
                chunks.append("\n".join(current_chunk))
                current_chunk = []

            # Split the long paragraph into manageable pieces
            words = paragraph.split()
            current_piece = ""

            for word in words:

                candidate = (
                    f"{current_piece} {word}"
                    if current_piece
                    else word
                )

                if len(candidate) > chunk_size:

                    if current_piece:
                        chunks.append(current_piece)

                    # Handle a single word longer than chunk_size
                    if len(word) > chunk_size:
                        for start in range(0, len(word), chunk_size):
                            chunks.append(word[start:start + chunk_size])
                        current_piece = ""
                    else:
                        current_piece = word

                else:
                    current_piece = candidate

            if current_piece:
                chunks.append(current_piece)

            continue

        current_text = "\n".join(current_chunk)

        # Step 2: Check whether the paragraph fits
        if (
            current_chunk
            and len(current_text) + len(paragraph) + 1 > chunk_size
        ):

            chunks.append(current_text)

            # Step 3: Preserve complete trailing paragraphs for overlap
            overlap_paragraphs = []
            overlap_length = 0

            for previous_paragraph in reversed(current_chunk):

                additional_length = len(previous_paragraph)

                if overlap_paragraphs:
                    additional_length += 1  # Newline separator

                if overlap_length + additional_length > overlap:
                    break

                overlap_paragraphs.insert(0, previous_paragraph)
                overlap_length += additional_length

            current_chunk = overlap_paragraphs + [paragraph]

        else:
            current_chunk.append(paragraph)

    # Step 4: Add the final chunk
    if current_chunk:
        chunks.append("\n".join(current_chunk))

    return chunks

