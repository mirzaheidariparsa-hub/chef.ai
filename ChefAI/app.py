```python
import os
from datetime import datetime
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

from openai import OpenAI

load_dotenv()

APP_NAME = os.getenv("APP_NAME", "ChefAI")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./chefai.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


class Chat(Base):
    __tablename__ = "chats"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(160), default="گفت‌وگوی جدید")
    created_at = Column(DateTime, default=datetime.utcnow)

    messages = relationship(
        "Message",
        back_populates="chat",
        cascade="all, delete-orphan"
    )


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    chat_id = Column(Integer, ForeignKey("chats.id"), index=True)
    role = Column(String(20))
    content = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    chat = relationship("Chat", back_populates="messages")


class Preference(Base):
    __tablename__ = "preferences"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(80), unique=True, index=True)
    value = Column(Text, default="")


Base.metadata.create_all(bind=engine)

app = FastAPI(title=APP_NAME, version="1.0.0")

app.mount("/static", StaticFiles(directory="static"), name="static")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=5000)
    chat_id: Optional[int] = None


class PreferencesRequest(BaseModel):
    favorites: str = ""
    dislikes: str = ""
    allergies: str = ""
    diet: str = ""
    notes: str = ""


SYSTEM_PROMPT = """تو ChefAI هستی؛ یک دستیار آشپزی دقیق، دوستانه و فارسی‌زبان.
وظایف اصلی:
1) پیشنهاد غذا بر اساس مواد اولیه، زمان، وعده و امکانات آشپزخانه.
2) ارائه دستور پخت مرحله‌به‌مرحله با مواد لازم، مقدارها، زمان و نکات ایمنی.
3) شخصی‌سازی پاسخ بر اساس ترجیحات و محدودیت‌های غذایی ثبت‌شده.
4) حفظ پیوستگی مکالمه با استفاده از تاریخچه‌ای که در اختیار تو قرار می‌گیرد.

قواعد:
- اگر مواد اولیه یا تعداد نفرات مهم است و مشخص نیست، سؤال کوتاه بپرس؛ اما در صورت امکان چند پیشنهاد اولیه هم بده.
- مقدار مواد را برای تعداد نفرات اعلام‌شده تنظیم کن.
- زمان و دمای پخت را تقریبی و واقع‌بینانه بیان کن.
- برای مرغ، گوشت، تخم‌مرغ و سایر مواد فسادپذیر، نکات ایمنی و پخت کامل را یادآوری کن.
- حساسیت غذایی را جدی بگیر و ماده حساسیت‌زا را پیشنهاد نده.
- ادعای پزشکی یا تضمین سلامت نکن.
- پاسخ‌ها را منظم و قابل اجرا بنویس.
- اگر کاربر فقط می‌خواهد غذا انتخاب کند، دستور کامل را تحمیل نکن.
"""


def get_client():
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key or api_key == "your_api_key_here":
        raise HTTPException(
            status_code=503,
            detail="کلید API تنظیم نشده است."
        )

    base_url = os.getenv(
        "OPENAI_BASE_URL",
        "https://generativelanguage.googleapis.com/v1beta/openai/"
    ).strip()

    return OpenAI(
        api_key=api_key,
        base_url=base_url
    )


def get_preferences(db):
    rows = db.query(Preference).all()
    return {row.key: row.value for row in rows}


def save_preferences(db, values):
    for key, value in values.items():
        row = db.query(Preference).filter(
            Preference.key == key
        ).first()

        if row:
            row.value = value
        else:
            db.add(Preference(key=key, value=value))

    db.commit()


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.get("/api/health")
def health():
    return {"status": "ok", "app": APP_NAME}


@app.get("/api/chats")
def list_chats():
    db = SessionLocal()

    try:
        chats = db.query(Chat).order_by(Chat.created_at.desc()).all()

        return [
            {
                "id": c.id,
                "title": c.title,
                "created_at": c.created_at.isoformat()
            }
            for c in chats
        ]

    finally:
        db.close()


@app.post("/api/chats")
def create_chat():
    db = SessionLocal()

    try:
        chat = Chat()

        db.add(chat)
        db.commit()
        db.refresh(chat)

        return {"id": chat.id, "title": chat.title}

    finally:
        db.close()


@app.get("/api/chats/{chat_id}")
def get_chat(chat_id: int):
    db = SessionLocal()

    try:
        chat = db.query(Chat).filter(Chat.id == chat_id).first()

        if not chat:
            raise HTTPException(
                status_code=404,
                detail="گفت‌وگو پیدا نشد."
            )

        messages = (
            db.query(Message)
            .filter(Message.chat_id == chat_id)
            .order_by(Message.id)
            .all()
        )

        return {
            "id": chat.id,
            "title": chat.title,
            "messages": [
                {"role": m.role, "content": m.content}
                for m in messages
            ],
        }

    finally:
        db.close()


@app.delete("/api/chats/{chat_id}")
def delete_chat(chat_id: int):
    db = SessionLocal()

    try:
        chat = db.query(Chat).filter(Chat.id == chat_id).first()

        if not chat:
            raise HTTPException(
                status_code=404,
                detail="گفت‌وگو پیدا نشد."
            )

        db.delete(chat)
        db.commit()

        return {"deleted": True}

    finally:
        db.close()


@app.get("/api/preferences")
def read_preferences():
    db = SessionLocal()

    try:
        values = get_preferences(db)

        return {
            key: values.get(key, "")
            for key in [
                "favorites",
                "dislikes",
                "allergies",
                "diet",
                "notes"
            ]
        }

    finally:
        db.close()


@app.put("/api/preferences")
def update_preferences(payload: PreferencesRequest):
    db = SessionLocal()

    try:
        save_preferences(db, payload.model_dump())

        return {"saved": True}

    finally:
        db.close()


@app.post("/api/chat")
def chat(payload: ChatRequest):
    db = SessionLocal()

    try:
        chat_record = None

        if payload.chat_id is not None:
            chat_record = (
                db.query(Chat)
                .filter(Chat.id == payload.chat_id)
                .first()
            )

            if not chat_record:
                raise HTTPException(
                    status_code=404,
                    detail="گفت‌وگو پیدا نشد."
                )

        else:
            chat_record = Chat()

            db.add(chat_record)
            db.commit()
            db.refresh(chat_record)

        previous = (
            db.query(Message)
            .filter(Message.chat_id == chat_record.id)
            .order_by(Message.id.desc())
            .limit(20)
            .all()
        )

        previous.reverse()

        prefs = get_preferences(db)

        preference_text = "\n".join(
            f"- {key}: {value}"
            for key, value in prefs.items()
            if value.strip()
        ) or "هنوز ترجیحی ثبت نشده است."

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
                + "\n\nترجیحات ثبت‌شده کاربر:\n"
                + preference_text
            }
        ]

        messages.extend(
            {"role": m.role, "content": m.content}
            for m in previous
        )

        messages.append({
            "role": "user",
            "content": payload.message
        })

        client = get_client()

        model = os.getenv(
            "OPENAI_MODEL",
            "gemini-2.5-flash"
        )

        try:
            result = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.7,
            )

            answer = (
                result.choices[0].message.content
                or "متأسفم، پاسخ خالی دریافت شد."
            )

        except Exception as exc:
            raise HTTPException(
                status_code=502,
                detail=f"خطا در ارتباط با سرویس هوش مصنوعی: {str(exc)[:300]}"
            )

        db.add(
            Message(
                chat_id=chat_record.id,
                role="user",
                content=payload.message
            )
        )

        db.add(
            Message(
                chat_id=chat_record.id,
                role="assistant",
                content=answer
            )
        )

        if chat_record.title == "گفت‌وگوی جدید":
            chat_record.title = (
                payload.message[:48]
                + ("…" if len(payload.message) > 48 else "")
            )

        db.commit()

        return {
            "chat_id": chat_record.id,
            "answer": answer
        }

    finally:
        db.close()
```
