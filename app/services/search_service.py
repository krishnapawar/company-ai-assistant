
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.services.embedding_service import generate_embeddings


def semantic_search(
    db: Session,
    question: str,
    limit: int = 5
):
    # 1. Convert question into embedding
    query_embedding = generate_embeddings([question])[0]

    # 2. Search similar chunks using cosine distance
    sql = text("""
        SELECT
            id,
            document_id,
            chunk_index,
            content,
            metadata,
            1 - (embedding <=> CAST(:embedding AS vector)) AS similarity
        FROM document_chunks
        WHERE embedding IS NOT NULL
        ORDER BY embedding <=> CAST(:embedding AS vector)
        LIMIT :limit
    """)

    # 3. Execute database query
    results = db.execute(
        sql,
        {
            "embedding": str(query_embedding),
            "limit": limit
        }
    )

    # 4. Return matching chunks
    return [
        {
            "chunk_id": row.chunk_index,
            "document_id": str(row.document_id),
            "content": row.content,
            "similarity": round(float(row.similarity), 4)
        }
        for row in results
    ]
