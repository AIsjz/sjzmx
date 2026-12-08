from fastapi import APIRouter, Depends, Query, File, UploadFile
from sqlmodel import Session, select, desc, col
from typing import Optional
import shutil
import uuid
import os
from app.core.database import get_db
from app.models.user import User
from app.models.records import Record, RecordImage, RecordLike, RecordCollect, MapCategory, Comment
from app.models.notification import Notification
from app.schemas.records import RecordCreate, RecordResponse, CommentCreate, CommentResponse, CategoryCreate, CategoryResponse
from app.utils.security import get_current_user, get_current_admin
from app.utils.response import success_response, error_response

router = APIRouter(prefix="/api/records", tags=["战绩"])


@router.post("/{record_id}/comment")
def add_comment(record_id: int, data: CommentCreate, db: Session = Depends(get_db), current_user_id: int = Depends(get_current_user)):
    record = db.get(Record, record_id)
    if not record:
        return error_response(message="战绩不存在", code=404)
    if not data.content.strip():
        return error_response(message="评论不能为空", code=400)

    new_comment = Comment(
        record_id=record_id,
        user_id=current_user_id,
        content=data.content,
        parent_id=data.parent_id,
        reply_to_user_id=data.reply_to_user_id
    )
    db.add(new_comment)
    record.comment_count += 1
    db.add(record)

    if data.parent_id:
        if data.reply_to_user_id and data.reply_to_user_id != current_user_id:
            db.add(Notification(
                user_id=data.reply_to_user_id,
                sender_id=current_user_id,
                type="comment",
                content=f"回复了你的评论：{data.content[:10]}...",
                record_id=record_id
            ))
    else:
        if record.user_id != current_user_id:
            db.add(Notification(
                user_id=record.user_id,
                sender_id=current_user_id,
                type="comment",
                content=f"评论了你：{data.content[:10]}...",
                record_id=record_id
            ))

    db.commit()
    return success_response(message="评论成功", data=None)


@router.get("/{record_id}/comments")
def get_comments(record_id: int, db: Session = Depends(get_db), current_user_id: int = Depends(get_current_user)):
    comments = db.exec(
        select(Comment)
        .where(Comment.record_id == record_id)
        .order_by(Comment.create_time.asc())
    ).all()
    if not comments:
        return success_response(message="暂无评论", data=[])

    user_ids = set()
    for c in comments:
        user_ids.add(c.user_id)
        if c.reply_to_user_id:
            user_ids.add(c.reply_to_user_id)
    users = db.exec(select(User).where(col(User.id).in_(list(user_ids)))).all()
    user_dict = {u.id: u for u in users}

    result = []
    for c in comments:
        author = user_dict.get(c.user_id)
        reply_to_user = user_dict.get(
            c.reply_to_user_id) if c.reply_to_user_id else None
        result.append(CommentResponse(
            id=c.id,
            username=author.nickname if author else "未知",
            avatar=author.avatar if author else None,
            content=c.content,
            create_time=c.create_time,
            is_mine=(c.user_id == current_user_id),
            parent_id=c.parent_id,
            reply_to_name=reply_to_user.nickname if reply_to_user else None
        ))
    return success_response(message="查询成功", data=result)


@router.delete("/{record_id}/comments/{comment_id}")
def delete_comment(record_id: int, comment_id: int, db: Session = Depends(get_db), current_user_id: int = Depends(get_current_user)):
    comment = db.get(Comment, comment_id)
    if not comment or comment.record_id != record_id:
        return error_response(message="评论不存在", code=404)
    if comment.user_id != current_user_id:
        return error_response(message="无权删除他人评论", code=403)

    # 递归删除这条评论下所有子回复
    def del_subs(cid: int):
        children = db.exec(select(Comment).where(
            Comment.parent_id == cid)).all()
        for child in children:
            del_subs(child.id)
            db.delete(child)
    del_subs(comment.id)

    db.delete(comment)
    record = db.get(Record, record_id)
    if record:
        all_left = db.exec(select(Comment).where(
            Comment.record_id == record_id)).count()
        record.comment_count = all_left
        db.add(record)
    db.commit()
    return success_response(message="删除成功", data=None)


@router.get("/maps")
def get_maps(db: Session = Depends(get_db), current_user_id: int = Depends(get_current_user)):
    maps = db.exec(select(MapCategory).order_by(
        col(MapCategory.sort_order))).all()
    return success_response(message="查询成功", data=[{"text": m.name, "value": m.name} for m in maps])


@router.post("/upload")
async def upload_image(file: UploadFile = File(...), current_user_id: int = Depends(get_current_user)):
    os.makedirs("static", exist_ok=True)
    original_filename = file.filename or "unknown.jpg"
    ext = original_filename.split(
        ".")[-1] if "." in original_filename else "jpg"
    filename = f"{uuid.uuid4().hex}.{ext}"
    file_path = f"static/{filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return success_response(message="上传成功", data={"url": f"/static/{filename}"})


@router.post("/")
def create_record(record_in: RecordCreate, db: Session = Depends(get_db), current_user_id: int = Depends(get_current_user)):
    new_record = Record(
        user_id=current_user_id,
        title=record_in.title,
        map_name=record_in.mode_name,
        operator_name=record_in.operator_name,
        description=record_in.description,
        status=0
    )
    db.add(new_record)
    db.flush()

    if record_in.images:
        for i, url in enumerate(record_in.images):
            db.add(RecordImage(record_id=new_record.id,
                   image_url=url, sort_order=i))
    db.commit()
    db.refresh(new_record)
    return success_response(message="发布成功，等待审核", data={"id": new_record.id})


@router.get("/")
def get_records(page: int = Query(1, ge=1), size: int = Query(10, ge=1, le=50), mode_name: Optional[str] = None, db: Session = Depends(get_db), current_user_id: int = Depends(get_current_user)):
    stmt = select(Record).where(Record.status == 1)
    if mode_name and mode_name not in ["all", "全部"]:
        stmt = stmt.where(Record.map_name == mode_name)
    stmt = stmt.order_by(desc(Record.create_time)).offset(
        (page - 1) * size).limit(size)
    records = db.exec(stmt).all()
    if not records:
        return success_response(message="成功", data=[])

    record_ids = [r.id for r in records]
    user_ids = list(set([r.user_id for r in records]))
    users = db.exec(select(User).where(col(User.id).in_(user_ids))).all()
    user_dict = {u.id: u for u in users}

    images = db.exec(select(RecordImage).where(
        col(RecordImage.record_id).in_(record_ids))).all()
    image_dict = {}
    for img in images:
        image_dict.setdefault(img.record_id, []).append(img.image_url)

    user_likes = db.exec(select(col(RecordLike.record_id)).where(
        col(RecordLike.record_id).in_(
            record_ids), RecordLike.user_id == current_user_id
    )).all()
    liked_ids = set(user_likes)

    user_collects = db.exec(select(col(RecordCollect.record_id)).where(
        col(RecordCollect.record_id).in_(
            record_ids), RecordCollect.user_id == current_user_id
    )).all()
    collected_ids = set(user_collects)

    result = []
    for r in records:
        author = user_dict.get(r.user_id)
        result.append(RecordResponse(
            id=r.id,
            username=author.nickname if author else "未知",
            avatar=author.avatar if author else None,
            create_time=r.create_time,
            mode_name=r.map_name,
            status=r.status,
            title=r.title,
            description=r.description,
            images=image_dict.get(r.id, []),
            likes_count=r.like_count,
            comments_count=r.comment_count,
            is_liked=r.id in liked_ids,
            is_collected=r.id in collected_ids,
            is_mine=(r.user_id == current_user_id)
        ))
    return success_response(message="成功", data=result)


@router.get("/{record_id}")
def get_record_detail(record_id: int, db: Session = Depends(get_db), current_user_id: int = Depends(get_current_user)):
    record = db.get(Record, record_id)
    if not record:
        return error_response(message="战绩不存在", code=404)
    author = db.get(User, record.user_id)
    images = db.exec(
        select(RecordImage)
        .where(RecordImage.record_id == record_id)
        .order_by(col(RecordImage.sort_order))
    ).all()
    image_list = [img.image_url for img in images]

    is_liked = db.exec(
        select(RecordLike)
        .where(RecordLike.record_id == record_id, RecordLike.user_id == current_user_id)
    ).first() is not None
    is_collected = db.exec(
        select(RecordCollect)
        .where(RecordCollect.record_id == record_id, RecordCollect.user_id == current_user_id)
    ).first() is not None

    result = RecordResponse(
        id=record.id,
        username=author.nickname if author else "未知",
        avatar=author.avatar if author else None,
        create_time=record.create_time,
        mode_name=record.map_name,
        status=record.status,
        title=record.title,
        description=record.description,
        images=image_list,
        likes_count=record.like_count,
        comments_count=record.comment_count,
        is_liked=is_liked,
        is_collected=is_collected,
        is_mine=(record.user_id == current_user_id)
    )
    return success_response(message="查询成功", data=result)


@router.delete("/{record_id}")
def delete_record(record_id: int, db: Session = Depends(get_db), current_user_id: int = Depends(get_current_user)):
    record = db.get(Record, record_id)
    if not record:
        return error_response(message="战绩不存在", code=404)
    if record.user_id != current_user_id:
        return error_response(message="无权删除他人战绩", code=403)

    db.exec(select(RecordImage).where(
        RecordImage.record_id == record_id)).all()
    for img in db.exec(select(RecordImage).where(RecordImage.record_id == record_id)).all():
        db.delete(img)
    for like in db.exec(select(RecordLike).where(RecordLike.record_id == record_id)).all():
        db.delete(like)
    for collect in db.exec(select(RecordCollect).where(RecordCollect.record_id == record_id)).all():
        db.delete(collect)
    for comment in db.exec(select(Comment).where(Comment.record_id == record_id)).all():
        db.delete(comment)

    db.delete(record)
    db.commit()
    return success_response(message="删除成功", data=None)


@router.post("/{record_id}/like")
def toggle_like(record_id: int, db: Session = Depends(get_db), current_user_id: int = Depends(get_current_user)):
    record = db.get(Record, record_id)
    if not record:
        return error_response(message="战绩不存在", code=404)
    existing = db.exec(
        select(RecordLike)
        .where(RecordLike.record_id == record_id, RecordLike.user_id == current_user_id)
    ).first()
    if existing:
        db.delete(existing)
        record.like_count = max(0, record.like_count - 1)
        db.add(record)
        db.commit()
        return success_response(message="取消点赞", data={"is_liked": False})
    else:
        db.add(RecordLike(record_id=record_id, user_id=current_user_id))
        record.like_count += 1
        db.add(record)
        if record.user_id != current_user_id:
            db.add(Notification(
                user_id=record.user_id,
                sender_id=current_user_id,
                type="like",
                content="点赞了你的战绩",
                record_id=record_id
            ))
        db.commit()
        return success_response(message="点赞成功", data={"is_liked": True})


@router.post("/{record_id}/collect")
def toggle_collect(record_id: int, db: Session = Depends(get_db), current_user_id: int = Depends(get_current_user)):
    record = db.get(Record, record_id)
    if not record:
        return error_response(message="战绩不存在", code=404)
    existing = db.exec(
        select(RecordCollect)
        .where(RecordCollect.record_id == record_id, RecordCollect.user_id == current_user_id)
    ).first()
    if existing:
        db.delete(existing)
        db.commit()
        return success_response(message="取消收藏", data={"is_collected": False})
    else:
        db.add(RecordCollect(record_id=record_id, user_id=current_user_id))
        db.commit()
        return success_response(message="收藏成功", data={"is_collected": True})


@router.get("/admin/pending")
def get_pending_records(db: Session = Depends(get_db), current_admin_id: int = Depends(get_current_admin)):
    records = db.exec(select(Record).where(
        Record.status == 0).order_by(desc(Record.create_time))).all()
    if not records:
        return success_response(message="暂无待审核战绩", data=[])

    record_ids = [r.id for r in records]
    user_ids = list(set([r.user_id for r in records]))
    users = db.exec(select(User).where(col(User.id).in_(user_ids))).all()
    user_dict = {u.id: u for u in users}

    images = db.exec(select(RecordImage).where(
        col(RecordImage.record_id).in_(record_ids))).all()
    image_dict = {}
    for img in images:
        image_dict.setdefault(img.record_id, []).append(img.image_url)

    result = []
    for r in records:
        author = user_dict.get(r.user_id)
        result.append(RecordResponse(
            id=r.id,
            username=author.nickname if author else "未知",
            avatar=author.avatar if author else None,
            create_time=r.create_time,
            mode_name=r.map_name,
            status=r.status,
            title=r.title,
            description=r.description,
            images=image_dict.get(r.id, []),
            likes_count=r.like_count,
            comments_count=r.comment_count,
            is_liked=False,
            is_collected=False,
            is_mine=False
        ))
    return success_response(message="查询成功", data=result)


@router.post("/admin/audit/{record_id}")
def audit_record(record_id: int, action: str, db: Session = Depends(get_db), current_admin_id: int = Depends(get_current_admin)):
    record = db.get(Record, record_id)
    if not record:
        return error_response(message="战绩不存在", code=404)
    if action == 'pass':
        record.status = 1
        db.add(Notification(
            user_id=record.user_id,
            sender_id=None,
            type="audit",
            content="您的战绩已审核通过",
            record_id=record_id
        ))
    elif action == 'reject':
        record.status = 2
        db.add(Notification(
            user_id=record.user_id,
            sender_id=None,
            type="audit",
            content="您的战绩未通过审核",
            record_id=record_id
        ))
    else:
        return error_response(message="无效的操作", code=400)
    db.add(record)
    db.commit()
    return success_response(message=f"战绩已{'通过' if action == 'pass' else '拒绝'}", data=None)


@router.get("/admin/categories")
def get_admin_categories(db: Session = Depends(get_db), current_admin_id: int = Depends(get_current_admin)):
    categories = db.exec(select(MapCategory).order_by(
        col(MapCategory.sort_order))).all()
    return success_response(message="查询成功", data=[
        CategoryResponse(id=c.id, name=c.name, sort_order=c.sort_order)
        for c in categories
    ])


@router.post("/admin/categories")
def create_category(data: CategoryCreate, db: Session = Depends(get_db), current_admin_id: int = Depends(get_current_admin)):
    if db.exec(select(MapCategory).where(MapCategory.name == data.name)).first():
        return error_response(message="该地图名称已存在", code=409)
    new_cat = MapCategory(name=data.name, sort_order=data.sort_order)
    db.add(new_cat)
    db.commit()
    db.refresh(new_cat)
    return success_response(message="添加成功", data=CategoryResponse(id=new_cat.id, name=new_cat.name, sort_order=new_cat.sort_order))


@router.put("/admin/categories/{category_id}")
def update_category(category_id: int, data: CategoryCreate, db: Session = Depends(get_db), current_admin_id: int = Depends(get_current_admin)):
    cat = db.get(MapCategory, category_id)
    if not cat:
        return error_response(message="分类不存在", code=404)
    if cat.name != data.name and db.exec(select(MapCategory).where(MapCategory.name == data.name)).first():
        return error_response(message="该地图名称已存在", code=409)
    cat.name = data.name
    cat.sort_order = data.sort_order
    db.add(cat)
    db.commit()
    return success_response(message="修改成功", data=None)


@router.delete("/admin/categories/{category_id}")
def delete_category(category_id: int, db: Session = Depends(get_db), current_admin_id: int = Depends(get_current_admin)):
    cat = db.get(MapCategory, category_id)
    if not cat:
        return error_response(message="分类不存在", code=404)
    db.delete(cat)
    db.commit()
    return success_response(message="删除成功", data=None)
