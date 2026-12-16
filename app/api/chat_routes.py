
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.schemas.chat_schema import ChatRequest
from app.services.rag_service import ask_question
from uuid import UUID

from app.models.conversation import Conversation
from app.models.chat_message import ChatMessage

from app.services.chat_service import (
    create_conversation,
    save_message
)

router = APIRouter(
    prefix="/api/chat",
    tags=["Chat"]
)


@router.post("/ask")
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    try:
        # 1. Get existing or create new conversation
        if request.conversation_id:
            from app.models.conversation import Conversation

            conversation = db.query(Conversation).filter(
                Conversation.id == request.conversation_id
            ).first()

            if not conversation:
                raise HTTPException(
                    status_code=404,
                    detail="Conversation not found"
                )
        else:
            conversation = create_conversation(
                db=db,
                title=request.question[:100]
            )

        # 2. Save user message
        save_message(
            db=db,
            conversation_id=conversation.id,
            role="user",
            content=request.question
        )

        # 3. Generate RAG answer
        result = ask_question(
            db=db,
            question=request.question,
            conversation_id=conversation.id
        )

        # 4. Save assistant response
        save_message(
            db=db,
            conversation_id=conversation.id,
            role="assistant",
            content=result["answer"]
        )

        return {
            "success": True,
            "conversation_id": str(conversation.id),
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to generate answer"
        )




@router.get("/conversations")
def list_conversations(
    db: Session = Depends(get_db)
):
    conversations = (
        db.query(Conversation)
        .order_by(Conversation.created_at.desc())
        .all()
    )

    return {
        "success": True,
        "data": [
            {
                "id": str(conversation.id),
                "title": conversation.title,
                "created_at": conversation.created_at
            }
            for conversation in conversations
        ]
    }


@router.get("/conversations/{conversation_id}")
def get_conversation(
    conversation_id: UUID,
    db: Session = Depends(get_db)
):
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id
    ).first()

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    messages = (
        db.query(ChatMessage)
        .filter(
            ChatMessage.conversation_id == conversation_id
        )
        .order_by(ChatMessage.id.asc())
        .all()
    )

    return {
        "success": True,
        "data": {
            "conversation_id": str(conversation.id),
            "title": conversation.title,
            "messages": [
                {
                    "id": message.id,
                    "role": message.role,
                    "content": message.content,
                    "created_at": message.created_at
                }
                for message in messages
            ]
        }
    }


@router.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: UUID,
    db: Session = Depends(get_db)
):
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id
    ).first()

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    db.delete(conversation)
    db.commit()

    return {
        "success": True,
        "message": "Conversation deleted successfully"
    }
