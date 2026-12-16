
from sqlalchemy.orm import Session

from app.services.search_service import semantic_search
from app.services.gemini_service import generate_answer
from app.services.chat_service import get_conversation_messages


def ask_question(
    db: Session,
    question: str,
    conversation_id=None
):
    # 1. Retrieve previous conversation messages
    history = []

    if conversation_id:
        messages = get_conversation_messages(
            db=db,
            conversation_id=conversation_id
        )

        # Exclude the latest user question if already saved
        history = messages[:-1]

    # 2. Build conversation context
    conversation_context = ""

    for message in history[-6:]:
        conversation_context += (
            f"\n{message.role.upper()}: {message.content}"
        )

    # 3. Search relevant document chunks
    results = semantic_search(
        db=db,
        question=question,
        limit=5
    )

    if not results:
        return {
            "answer": "No relevant information found.",
            "sources": []
        }

    # 4. Combine retrieved document context
    document_context = "\n\n".join(
        result["content"] for result in results
    )

    # 5. Combine both contexts
    final_context = f"""
PREVIOUS CONVERSATION:
{conversation_context}

DOCUMENT CONTEXT:
{document_context}
"""

    # 6. Generate answer
    answer = generate_answer(
        question=question,
        context=final_context
    )

    return {
        "answer": answer,
        "sources": [
            {
                "document_id": result["document_id"],
                "chunk_id": result["chunk_id"],
                "similarity": result["similarity"]
            }
            for result in results
        ]
    }
