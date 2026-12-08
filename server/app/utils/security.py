from jose import JWTError, jwt
from datetime import datetime, timedelta, UTC
from fastapi import Depends, HTTPException, status, Request
from sqlmodel import Session, select
from passlib.context import CryptContext

from app.core.database import get_db
from app.models.user import User

SECRET_KEY = "your-secret-key-change-it"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(
            UTC) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


async def get_current_user(request: Request, db: Session = Depends(get_db)) -> int:
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="缺少 token")

    token = auth_header.split(" ")[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id_str = payload.get("sub")
        if user_id_str is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="token无效")

        user_id = int(user_id_str)
        user = db.exec(select(User).where(User.id == user_id)).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="用户不存在")

        # 🌟 单设备登录核心：对比数据库的 Token 和请求的 Token
        if user.current_token != token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="您的账号已在其他设备登录，请重新登录")

        # 封禁逻辑
        if user.status == 0:
            if user.ban_until and user.ban_until < datetime.now(UTC):
                user.status = 1
                user.ban_until = None
                db.add(user)
                db.commit()
            else:
                reason = f"账号已被封禁至 {user.ban_until.strftime('%Y-%m-%d %H:%M')}" if user.ban_until else "账号已被永久封禁"
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN, detail=reason)

        return user_id
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="token校验失败")


async def get_current_admin(
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> int:
    user = db.exec(select(User).where(User.id == current_user_id)).first()
    if not user or user.role != 1:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="权限不足，需要管理员身份")
    return current_user_id
