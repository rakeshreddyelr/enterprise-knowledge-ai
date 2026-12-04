import json
import uuid

from sqlalchemy.orm import Session

from app.db.models import Conversation, ChatMessage


def get_or_create_conversation(
    db: Session,
    session_id: str | None = None
):

    if session_id:

        conversation = (
            db.query(Conversation)
            .filter(
                Conversation.session_id == session_id
            )
            .first()
        )

        if conversation:
            return conversation

    conversation = Conversation(
        session_id=session_id or str(uuid.uuid4())
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation


def save_message(
    db: Session,
    conversation_id: int,
    role: str,
    content: str,
    sources: list | None = None
):

    message = ChatMessage(

        conversation_id=conversation_id,

        role=role,

        content=content,

        sources=json.dumps(sources or [])

    )

    db.add(message)
    db.commit()

    return message


def get_conversation_history(
    db: Session,
    session_id: str
):

    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.session_id == session_id
        )
        .first()
    )

    if not conversation:
        return None

    messages = (
        db.query(ChatMessage)
        .filter(
            ChatMessage.conversation_id == conversation.id
        )
        .order_by(ChatMessage.created_at, ChatMessage.id)
        .all()
    )

    return {

        "session_id": conversation.session_id,

        "messages": [
            {
                "role": message.role,
                "content": message.content,
                "sources": json.loads(message.sources or "[]"),
                "created_at": (
                    message.created_at.isoformat()
                    if message.created_at else None
                )
            }
            for message in messages
        ]

    }