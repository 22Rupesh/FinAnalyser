from app.services.pdf_parser import PDFParser


def test_chunk_text_groups_pages_in_order():
    pages = [{"page_number": i, "text": f"page {i}"} for i in range(1, 6)]

    chunks = PDFParser.chunk_text(pages, chunk_size=2)

    assert chunks == ["page 1\npage 2", "page 3\npage 4", "page 5"]


def test_chunk_text_respects_exact_and_large_chunk_sizes():
    pages = [{"page_number": 1, "text": "a"}, {"page_number": 2, "text": "b"}]

    assert PDFParser.chunk_text(pages, chunk_size=1) == ["a", "b"]
    assert PDFParser.chunk_text(pages, chunk_size=10) == ["a\nb"]


def test_chunk_text_of_empty_document_is_empty():
    assert PDFParser.chunk_text([]) == []
