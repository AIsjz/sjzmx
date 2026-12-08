# 数据库连接配置 —— 使用 SQLModel 操作 SQLite 数据库
import os  # 操作系统接口，用于创建目录
from sqlmodel import SQLModel, create_engine, Session  # SQLModel 核心组件

# typing是Python 内置标准库（不需要 pip 安装，Python3.7 + 自带）专门用来写类型注解（Type Hints），只做类型标记，不会改变代码运行逻辑
# Generator是typing里面的泛型类，专门用来标注【生成器函数（只要函数里面写了yield它就是生成器函数。普通函数用return生成器函数用yield）】的返回类型
# 生成器：函数里面带yield关键字的函数，调用后返回生成器对象
# 生成器函数的核心特点：
# 1. 调用它的时候，不会一次性把所有代码跑完
# 2. 每次遇到yield，就暂停函数，把值交出去
# 3. 下次继续执行的时候，从暂停的地方接着往下跑
from typing import Generator  # 类型提示，用于生成器类型
# 导入配置文件中的数据库地址
from app.core.config import DATABASE_URL
# ==================== 创建数据目录 ====================
# 确保数据库文件所在的 data 目录存在，exist_ok=True 表示目录已存在不报错
os.makedirs('data', exist_ok=True)
# ==================== 创建数据库引擎 ====================
# engine 是数据库连接的核心，所有数据库操作都通过它
engine = create_engine(
    DATABASE_URL,
    echo=True,
    # SQLite 默认禁止跨线程使用同一连接，而 FastAPI 同步接口跑在线程池里
    # 所以用 SQLite 时必须关闭该检查；切回 MySQL 时这个参数自动为空
    connect_args={"check_same_thread": False}
    if DATABASE_URL.startswith("sqlite")
    else {},
)


# ==================== 获取数据库会话 ====================
# 这是一个生成器函数，专门给 FastAPI 用的数据库会话依赖
# 每来一个前端请求，FastAPI 就自动执行这个函数，生成一个数据库会话 session 交给接口去操作数据库；等这个请求全部处理完毕，自动关闭会话，释放数据库连接。


def get_db() -> Generator[Session, None, None]:
    """
    数据库会话依赖注入函数
    FastAPI 会自动调用这个函数获取数据库会话
    使用 with 语句确保会话用完后自动关闭
    """
    with Session(engine) as session:  # 创建一个数据库会话
        yield session  # 把会话交给路由函数使用
# ==================== 初始化数据库 ====================


def init_db():
    """
    初始化数据库 —— 创建所有数据表
    ⚠️ 注意：必须在所有 Model 类定义之后调用！
    否则 SQLModel.metadata 中没有模型信息，无法建表
    """
    SQLModel.metadata.create_all(engine)  # 根据所有模型类创建数据表


