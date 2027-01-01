from pypdf import PdfWriter
import pytest

from application.services.pdf_parser import (
    EmptyPDFError,
    PDFParser,
    PDFParsingError,
)


def create_pdf(path, encrypted=False):
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)

    if encrypted:
        writer.encrypt("test-password")

    with path.open("wb") as file:
        writer.write(file)


def test_parser_rejects_missing_file(tmp_path):
    parser = PDFParser()

    with pytest.raises(PDFParsingError, match="does not exist"):
        parser.parse(tmp_path / "missing.pdf")


def test_parser_rejects_corrupted_pdf(tmp_path):
    pdf_path = tmp_path / "corrupted.pdf"
    pdf_path.write_bytes(b"This is not a valid PDF")

    parser = PDFParser()

    with pytest.raises(PDFParsingError, match="Unable to parse"):
        parser.parse(pdf_path)


def test_parser_rejects_pdf_without_extractable_text(tmp_path):
    pdf_path = tmp_path / "blank.pdf"
    create_pdf(pdf_path)

    parser = PDFParser()

    with pytest.raises(EmptyPDFError, match="no extractable text"):
        parser.parse(pdf_path)


def test_parser_rejects_encrypted_pdf(tmp_path):
    pdf_path = tmp_path / "encrypted.pdf"
    create_pdf(pdf_path, encrypted=True)

    parser = PDFParser()

    with pytest.raises(PDFParsingError, match="Encrypted PDF"):
        parser.parse(pdf_path)

def test_parser_extracts_text_from_pdf(tmp_path, monkeypatch):
    from types import SimpleNamespace

    import application.services.pdf_parser as pdf_module

    pdf_path = tmp_path / "invoice.pdf"
    pdf_path.write_bytes(b"synthetic PDF fixture")

    fake_reader = SimpleNamespace(
        is_encrypted=False,
        pages=[
            SimpleNamespace(extract_text=lambda: "Invoice Number: INV-001"),
            SimpleNamespace(extract_text=lambda: "Supplier: ACME Technologies"),
        ],
    )

    monkeypatch.setattr(
        pdf_module,
        "PdfReader",
        lambda *args, **kwargs: fake_reader,
    )

    result = PDFParser().parse(pdf_path)

    assert result.page_count == 2
    assert "Invoice Number: INV-001" in result.text
    assert "Supplier: ACME Technologies" in result.text
