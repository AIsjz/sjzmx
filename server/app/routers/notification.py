from fastapi import APIRouter, Depends
from sqlmodel import Session, select, desc, col
from app.core.database import get_db
from app.models.user import User
from app.models.notification import Notification
from app.schemas.notification import NotificationResponse
from app.utils.security import get_current_user
from app.utils.response import success_response

router = APIRouter(prefix="/api/notifications", tags=["消息通知"])


@router.get("/")
def get_notifications(current_user_id: int = Depends(get_current_user), db: Session = Depends(get_db)):
    notifications = db.exec(
        select(Notification).where(Notification.user_id ==
                                   current_user_id).order_by(desc(Notification.create_time))
    ).all()

    if not notifications:
        return success_response(message="暂无消息", data=[])

    sender_ids = list(set([n.sender_id for n in notifications if n.sender_id]))
    senders = db.exec(select(User).where(
        col(User.id).in_(sender_ids))).all() if sender_ids else []
    sender_dict = {u.id: u for u in senders}

    result = []
    for n in notifications:
        sender = sender_dict.get(n.sender_id) if n.sender_id else None
        result.append(NotificationResponse(
            id=n.id,
            sender_name=sender.nickname if sender else "系统通知",
            sender_avatar=sender.avatar if sender else None,
            type=n.type,
            content=n.content,
            record_id=n.record_id,
            is_read=n.is_read,
            create_time=n.create_time
        ))
    return success_response(message="成功", data=result)


@router.get("/unread")
def get_unread_count(current_user_id: int = Depends(get_current_user), db: Session = Depends(get_db)):
    count = db.exec(
        select(Notification).where(Notification.user_id ==
                                   current_user_id, Notification.is_read == False)
    ).all()
    return success_response(message="成功", data={"count": len(count)})


@router.put("/read")
def mark_all_read(current_user_id: int = Depends(get_current_user), db: Session = Depends(get_db)):
    unread = db.exec(select(Notification).where(
        Notification.user_id == current_user_id, Notification.is_read == False)).all()
    for n in unread:
        n.is_read = True
        db.add(n)
    db.commit()
    return success_response(message="已全部标记为已读", data=None)
