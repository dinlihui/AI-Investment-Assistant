"""数据库引擎与会话管理"""
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker, Session

from app.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,
    pool_recycle=3600,
)

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

Base = declarative_base()


def get_db():
    """FastAPI 依赖注入 - 获取数据库会话"""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """初始化数据库：创建库（如不存在）+ 建表 + 种子数据"""
    from app.core.security import hash_password
    from app.models.user import User

    # 1. 建库（如果不存在）
    #    用不带数据库名的临时 engine 连接 MySQL 默认库来 CREATE DATABASE
    root_url = (
        f"mysql+pymysql://{settings.MYSQL_USER}:{settings.MYSQL_PASSWORD}"
        f"@{settings.MYSQL_HOST}:{settings.MYSQL_PORT}/?charset=utf8mb4"
    )
    try:
        tmp_engine = create_engine(root_url, isolation_level="AUTOCOMMIT")
        with tmp_engine.connect() as conn:
            conn.execute(text(
                f"CREATE DATABASE IF NOT EXISTS `{settings.MYSQL_DATABASE}` "
                f"DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            ))
        tmp_engine.dispose()
    except Exception as e:
        print(f"[init] 建库跳过（可能已存在或无权限）: {e}")

    # 2. 建表
    Base.metadata.create_all(bind=engine)

    # 3. 种子用户 - admin / admin123
    db = SessionLocal()
    try:
        if db.query(User).filter(User.username == "admin").first() is None:
            admin = User(
                username="admin",
                password=hash_password("admin123"),
                nickname="管理员",
            )
            db.add(admin)
            db.commit()
            print("[init] 种子用户 admin 创建成功")
    finally:
        db.close()
