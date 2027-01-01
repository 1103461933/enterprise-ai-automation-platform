from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError


class PDFParsingError(Exception):
    """Raised when a PDF cannot be parsed."""


class EmptyPDFError(PDFParsingError):
    """Raised when a PDF contains no extractable text."""


@dataclass(frozen=True)
class PDFParsingResult:
    text: str
    page_count: int


class PDFParser:
    """Extract textual content from PDF documents."""

    def parse(self, file_path: str | Path) -> PDFParsingResult:
        path = Path(file_path)

        if not path.is_file():
            raise PDFParsingError("PDF file does not exist")

        try:
            reader = PdfReader(str(path), strict=True)

            if reader.is_encrypted:
                raise PDFParsingError("Encrypted PDF files are not supported")

            if not reader.pages:
                raise EmptyPDFError("PDF contains no pages")

            extracted_pages = []

            for page in reader.pages:
                page_text = page.extract_text()

                if page_text:
                    extracted_pages.append(page_text)

            text = "\n".join(extracted_pages).strip()

            if not text:
                raise EmptyPDFError("PDF contains no extractable text")

            return PDFParsingResult(
                text=text,
                page_count=len(reader.pages),
            )

        except PDFParsingError:
            raise
        except (PdfReadError, OSError, ValueError) as exc:
            raise PDFParsingError("Unable to parse PDF document") from exc
