from typing import List, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth import get_optional_user
from app.database import get_db
from app.models import ChatHistory, User
from app.schemas import ChatMessageOut, ChatRequest
from app.services.agents import run_multi_agent_chat

router = APIRouter(prefix="/api/chat", tags=["AI Chatbot"])


@router.post("")
async def send_chat_message(
    payload: ChatRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    uid = current_user.id if current_user else None

    # Fetch recent session messages for conversation memory & preference carry-over
    q = db.query(ChatHistory).filter(ChatHistory.session_id == payload.session_id)
    if uid is not None:
        q = q.filter((ChatHistory.user_id == uid) | (ChatHistory.user_id.is_(None)))
    recent = q.order_by(ChatHistory.id.desc()).limit(10).all()
    recent.reverse()

    last_prefs = {}
    for item in reversed(recent):
        if item.preferences_snapshot:
            last_prefs = dict(item.preferences_snapshot)
            break

    history_list = [{"role": m.role, "message": m.message} for m in recent]

    user_row = ChatHistory(
        user_id=uid,
        session_id=payload.session_id,
        role="user",
        language=payload.language,
        message=payload.message.strip(),
        preferences_snapshot=last_prefs,
    )
    db.add(user_row)
    db.flush()

    ai_result = await run_multi_agent_chat(
        db=db,
        message=payload.message.strip(),
        language=payload.language,
        preferences_memory=last_prefs,
        recent_history=history_list,
    )

    assistant_row = ChatHistory(
        user_id=uid,
        session_id=payload.session_id,
        role="assistant",
        language=payload.language,
        message=ai_result["reply"],
        agent_trace=ai_result["agent_trace"],
        sources=ai_result["sources"],
        preferences_snapshot=ai_result["preferences_snapshot"],
    )
    db.add(assistant_row)
    db.commit()
    db.refresh(assistant_row)

    return {
        "id": assistant_row.id,
        "session_id": payload.session_id,
        "role": "assistant",
        "language": payload.language,
        "message": ai_result["reply"],
        "ai_mode": ai_result["ai_mode"],
        "agent_trace": ai_result["agent_trace"],
        "sources": ai_result["sources"],
        "preferences_snapshot": ai_result["preferences_snapshot"],
        "created_at": assistant_row.created_at,
    }


@router.get("/{session_id}", response_model=List[ChatMessageOut])
def get_chat_history(
    session_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    q = db.query(ChatHistory).filter(ChatHistory.session_id == session_id)
    if current_user:
        q = q.filter((ChatHistory.user_id == current_user.id) | (ChatHistory.user_id.is_(None)))
    return q.order_by(ChatHistory.id.asc()).all()


@router.delete("/{session_id}")
def clear_chat_history(
    session_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    q = db.query(ChatHistory).filter(ChatHistory.session_id == session_id)
    if current_user:
        q = q.filter((ChatHistory.user_id == current_user.id) | (ChatHistory.user_id.is_(None)))
    deleted = q.delete(synchronize_session=False)
    db.commit()
    return {"cleared": deleted}
