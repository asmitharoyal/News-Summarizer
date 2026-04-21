from pathlib import Path

import fitz  # pyright: ignore[reportMissingImports]


def get_pdf_page_count(file_path: Path) -> int:
    with fitz.open(file_path) as doc:
        return len(doc)


def extract_text_from_pdf(file_path: Path, start_page: int, end_page: int) -> str:
    if start_page < 1:
        raise ValueError("start_page must be >= 1")
    if end_page < start_page:
        raise ValueError("end_page must be >= start_page")

    with fitz.open(file_path) as doc:
        total_pages = len(doc)

        if start_page > total_pages:
            raise ValueError("start_page is greater than total pages in PDF")
        if end_page > total_pages:
            raise ValueError("end_page is greater than total pages in PDF")

        chunks = []
        for page_index in range(start_page - 1, end_page):
            page_text = doc[page_index].get_text("text").strip()
            if page_text:
                chunks.append(f"[Page {page_index + 1}]\n{page_text}")

    return "\n\n".join(chunks)
