from datetime import datetime

from sqlalchemy import BigInteger, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from apps.api.db.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    nickname: Mapped[str] = mapped_column(String(30), default="", server_default="")
    bio: Mapped[str] = mapped_column(String(160), default="", server_default="")
    avatar_preset: Mapped[str] = mapped_column(
        String(16), default="spark", server_default="spark"
    )
    avatar_color: Mapped[str] = mapped_column(
        String(16), default="#4F46E5", server_default="#4F46E5"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
