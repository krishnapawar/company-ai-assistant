from pathlib import Path
from pypdf import PdfReader, PdfWriter
from docx import Document
import uuid

UPLOAD_DIR = Path("app/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}

def process_document(file):
    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {extension}")
    
    document_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{document_id}{extension}"
    
    file_path.write_bytes(file.file.read())

    if extension == ".txt":
        text =  file_path.read_text(encoding="utf-8", errors="ignore")
    elif extension == ".docx":
        doc = Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs])
    elif extension == ".pdf":
        reader = PdfReader(file_path)
        text = "\n".join([page.extract_text() for page in reader.pages if page.extract_text() is not None])
    else:
        text = ""
    
    return {
        "document_id": document_id,
        "filename": file.filename,
        "file_path": str(file_path),
        "text": text
    }