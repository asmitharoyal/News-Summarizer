from pathlib import Path
from typing import BinaryIO


def save_uploaded_pdf(uploaded_file: BinaryIO, upload_dir: Path) -> Path:
    upload_dir.mkdir(parents=True, exist_ok=True)

    raw_name = getattr(uploaded_file, "name", "uploaded.pdf")
    safe_name = Path(raw_name).name
    if not safe_name.lower().endswith(".pdf"):
        safe_name = f"{safe_name}.pdf"

    destination = upload_dir / safe_name
    with destination.open("wb") as output_file:
        output_file.write(uploaded_file.getbuffer())

    return destination


def list_uploaded_pdfs(upload_dir: Path) -> list[Path]:
    if not upload_dir.exists():
        return []

    files = [file_path for file_path in upload_dir.iterdir() if file_path.is_file() and file_path.suffix.lower() == ".pdf"]
    return sorted(files, key=lambda file_path: file_path.name.lower())

def delete_pdf(file_path: Path) -> bool:
    if file_path.is_file():
        file_path.unlink()
        return True
    return False
