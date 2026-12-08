from fastapi import APIRouter, Depends
from sqlmodel import Session, select, func, col
from datetime import datetime, timedelta, UTC
from typing import List

from app.utils.security import get_password_hash, verify_password, create_access_token, get_current_user, get_current_admin
from app.core.database import get_db
from app.models.user import User
from app.models.records import Record, RecordLike, RecordCollect, RecordImage
from app.schemas.user import RegisterSchema, LoginSchema, UserResponse, AdminUserResponse, UpdateProfileSchema, UpdatePasswordSchema
from app.schemas.records import RecordResponse, UserProfileResponse
from app.utils.response import success_response, error_response

router = APIRouter(prefix="/api/v1", tags=["认证与用户"])


@router.post("/auth/register")
def register(data: RegisterSchema, db: Session = Depends(get_db)):
    if db.exec(select(User).where(User.username == data.username)).first():
        return error_response(message="用户名已存在", code=409)
    if db.exec(select(User).where(User.nickname == data.nickname)).first():
        return error_response(message="昵称已存在", code=409)
    new_user = User(username=data.username, nickname=data.nickname,
                    password_hash=get_password_hash(data.password))
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return success_response(message="注册成功", data={"user_id": new_user.id})


@router.post("/auth/login")
def login(data: LoginSchema, db: Session = Depends(get_db)):
    user = db.exec(select(User).where(User.username == data.username)).first()
    if not user or not verify_password(data.password, user.password_hash):
        return error_response(message="用户名或密码错误", code=401)

    # 🌟 核心：判断封禁状态并返回具体时间
    if user.status != 1:
        if user.ban_until:
            ban_time_str = user.ban_until.strftime('%Y-%m-%d %H:%M')
            return error_response(message=f"账号已被封禁，解封时间为：{ban_time_str}", code=403)
        else:
            return error_response(message="账号已被永久封禁，请联系管理员", code=403)

    token = create_access_token(data={"sub": str(user.id)})
    user.current_token = token
    db.add(user)
    db.commit()
    return success_response(message="登录成功", data={"token": token, "user_id": user.id, "username": user.username, "nickname": user.nickname})


@router.post("/auth/logout")
def logout(current_user_id: int = Depends(get_current_user), db: Session = Depends(get_db)):
    user = db.get(User, current_user_id)
    if user:
        user.current_token = None
        db.add(user)
        db.commit()
    return success_response(message="已退出登录", data=None)


@router.get("/users/profile")
def get_user_profile(current_user_id: int = Depends(get_current_user), db: Session = Depends(get_db)):
    user = db.get(User, current_user_id)
    if not user:
        return error_response(message="用户不存在", code=404)
    publish_count = db.exec(select(func.count(col(Record.id))).where(
        col(Record.user_id) == current_user_id)).one()
    total_likes = db.exec(select(func.sum(col(Record.like_count))).where(
        col(Record.user_id) == current_user_id)).one()
    total_collects = db.exec(select(func.count(col(RecordCollect.id))).where(
        col(RecordCollect.user_id) == current_user_id)).one()
    profile_data = UserProfileResponse(
        id=user.id, username=user.username, nickname=user.nickname, avatar=user.avatar, bio=user.bio,
        role=user.role, publish_count=publish_count or 0, like_count=total_likes or 0, collect_count=total_collects or 0
    )
    return success_response(message="查询成功", data=profile_data.model_dump() if hasattr(profile_data, "model_dump") else profile_data.dict())


@router.put("/users/profile")
def update_user_profile(data: UpdateProfileSchema, current_user_id: int = Depends(get_current_user), db: Session = Depends(get_db)):
    user = db.get(User, current_user_id)
    if not user:
        return error_response(message="用户不存在", code=404)
    if data.nickname and data.nickname != user.nickname:
        if db.exec(select(User).where(User.nickname == data.nickname)).first():
            return error_response(message="该昵称已被他人占用", code=409)
        user.nickname = data.nickname
    if data.bio is not None:
        user.bio = data.bio
    if data.avatar is not None:
        user.avatar = data.avatar
    db.add(user)
    db.commit()
    db.refresh(user)
    return success_response(message="资料更新成功", data=None)


@router.put("/users/password")
def update_password(data: UpdatePasswordSchema, current_user_id: int = Depends(get_current_user), db: Session = Depends(get_db)):
    user = db.get(User, current_user_id)
    if not user:
        return error_response(message="用户不存在", code=404)
    if not verify_password(data.old_password, user.password_hash):
        return error_response(message="原密码错误", code=400)
    user.password_hash = get_password_hash(data.new_password)
    user.current_token = None
    db.add(user)
    db.commit()
    return success_response(message="密码修改成功，请重新登录", data=None)


def build_responses(records, current_user_id, db):
    if not records:
        return []
    record_ids = [r.id for r in records]
    user_ids = list(set([r.user_id for r in records]))
    users = db.exec(select(User).where(col(User.id).in_(user_ids))).all()
    user_dict = {u.id: u for u in users}
    images = db.exec(select(RecordImage).where(
        col(RecordImage.record_id).in_(record_ids))).all()
    image_dict = {}
    for img in images:
        image_dict.setdefault(img.record_id, []).append(img.image_url)
    user_likes = db.exec(select(col(RecordLike.record_id)).where(col(
        RecordLike.record_id).in_(record_ids), RecordLike.user_id == current_user_id)).all()
    liked_ids = set(user_likes)
    user_collects = db.exec(select(col(RecordCollect.record_id)).where(col(
        RecordCollect.record_id).in_(record_ids), RecordCollect.user_id == current_user_id)).all()
    collected_ids = set(user_collects)

    res = []
    for r in records:
        author = user_dict.get(r.user_id)
        res.append(RecordResponse(
            id=r.id, username=author.nickname if author else "未知", avatar=author.avatar if author else None,
            create_time=r.create_time, mode_name=r.map_name, status=r.status, title=r.title, description=r.description,
            images=image_dict.get(r.id, []), likes_count=r.like_count, comments_count=r.comment_count,
            is_liked=r.id in liked_ids, is_collected=r.id in collected_ids, is_mine=(r.user_id == current_user_id)
        ))
    return res


@router.get("/users/my-records")
def get_my_records(current_user_id: int = Depends(get_current_user), db: Session = Depends(get_db)):
    records = db.exec(select(Record).where(
        Record.user_id == current_user_id).order_by(Record.create_time.desc())).all()
    return success_response(message="成功", data=build_responses(records, current_user_id, db))


@router.get("/users/my-likes")
def get_my_likes(current_user_id: int = Depends(get_current_user), db: Session = Depends(get_db)):
    likes = db.exec(select(RecordLike.record_id).where(
        RecordLike.user_id == current_user_id)).all()
    records = db.exec(select(Record).where(col(Record.id).in_(likes)).order_by(
        Record.create_time.desc())).all() if likes else []
    return success_response(message="成功", data=build_responses(records, current_user_id, db))


@router.get("/users/my-collects")
def get_my_collects(current_user_id: int = Depends(get_current_user), db: Session = Depends(get_db)):
    collects = db.exec(select(RecordCollect.record_id).where(
        RecordCollect.user_id == current_user_id)).all()
    records = db.exec(select(Record).where(col(Record.id).in_(collects)).order_by(
        Record.create_time.desc())).all() if collects else []
    return success_response(message="成功", data=build_responses(records, current_user_id, db))


@router.get("/admin/users")
def get_all_users(db: Session = Depends(get_db), current_admin_id: int = Depends(get_current_admin)):
    users = db.exec(select(User).order_by(User.id.desc())).all()
    result = []
    for u in users:
        result.append(AdminUserResponse(
            id=u.id, username=u.username, nickname=u.nickname, avatar=u.avatar,
            role=u.role, status=u.status, ban_until=u.ban_until, create_time=u.create_time
        ))
    return success_response(message="查询成功", data=result)


@router.put("/admin/users/{user_id}/ban")
def ban_user(user_id: int, days: int, db: Session = Depends(get_db), current_admin_id: int = Depends(get_current_admin)):
    if user_id == current_admin_id:
        return error_response(message="不能操作自己", code=400)
    user = db.get(User, user_id)
    if not user:
        return error_response(message="用户不存在", code=404)

    if days == -1:
        user.status = 1
        user.ban_until = None
        msg = "已解除封禁"
    elif days == 0:
        user.status = 0
        user.ban_until = None
        msg = "已永久封禁"
    else:
        user.status = 0
        user.ban_until = datetime.now(UTC) + timedelta(days=days)
        msg = f"已封禁 {days} 天"

    db.add(user)
    db.commit()
    return success_response(message=msg, data=None)
