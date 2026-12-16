
import logging
import uuid

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.models.document import Document
from app.models.document_chunk import DocumentChunk

from app.services.document_service import process_document
from app.services.chunking_service import create_chunks
from app.services.embedding_service import generate_embeddings


router = APIRouter(prefix="/api/documents", tags=["Documents"])

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@router.post("/upload")
def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    try:
        logger.info("Document upload started: %s", file.filename)

        # 1. Extract document text
        result = process_document(file)

        # 2. Generate UUID
        document_id = uuid.UUID(result["document_id"])

        # 3. Create chunks
        chunks = create_chunks(
            text=result["text"],
            document_id=str(document_id),
            filename=result["filename"],
            chunk_size=1000,
            overlap=150
        )

        # Generate embeddings for all chunks
        chunk_texts = [
            chunk["content"] for chunk in chunks
        ]

        embeddings = generate_embeddings(chunk_texts)

        if not chunks:
            raise ValueError("No readable text found in document")

        # 4. Create document record
        document = Document(
            id=document_id,
            filename=result["filename"],
            file_path=result["file_path"],
            status="processed"
        )

        db.add(document)
        db.flush()
        
        # 5. Create chunk records
        chunk_records = []

        for chunk, embedding in zip(chunks, embeddings):
            chunk_record = DocumentChunk(
                document_id=document_id,
                chunk_index=chunk["chunk_id"],
                content=chunk["content"],
                embedding=embedding,
                chunk_metadata={
                    "filename": chunk["filename"]
                }
            )

            # Append each chunk inside the loop
            chunk_records.append(chunk_record)

        # 6. Save all chunks
        db.add_all(chunk_records)


        # 7. Commit transaction
        db.commit()

        logger.info(
            "Document saved successfully: %s",
            result["filename"]
        )

        return {
            "success": True,
            "message": "Document uploaded and saved successfully",
            "data": {
                "document_id": str(document_id),
                "filename": result["filename"],
                "extracted_characters": len(result["text"]),
                "total_chunks": len(chunks),
                "database_status": "saved"
            }
        }

    except ValueError as error:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        db.rollback()
        logger.exception("Document upload failed")

        raise HTTPException(
            status_code=500,
            detail="Document processing failed"
        )
