from __future__ import annotations

import asyncio
import logging
import os
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from ai_client import AIClient
from config import get_settings
from database import create_app_engine, init_db
from link_utils import fetch_link_description, is_valid_url
from models import BrandProfile
from schemas import (
    BrandProfileRequest,
    BrandProfileResponse,
    GenerateRequest,
    GenerateResponse,
    HealthResponse,
    LinkRequest,
    LinkResponse,
    UserResponse,
)
from services.ai_generation import generate_ideas, generate_reel, generate_story
from services.storage import StorageService
from telegram_auth import TelegramAuthUser, require_telegram_user, to_storage_user
from telegram_bot import run_bot_polling


settings = get_settings()
engine = create_app_engine(settings)
storage = StorageService(engine)
ai_client = AIClient(settings)
bot_task: asyncio.Task | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global bot_task

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    init_db(engine)

    if os.getenv("RUN_BOT_POLLING", "1") == "1":
        bot_task = asyncio.create_task(run_bot_polling(settings, storage))

    try:
        yield
    finally:
        if bot_task:
            bot_task.cancel()
            try:
                await bot_task
            except asyncio.CancelledError:
                pass
        await ai_client.close()
        engine.dispose()


app = FastAPI(title="SMM Assistant API", version="1.0.0", lifespan=lifespan)

origins = (
    ["*"]
    if settings.backend_cors_origins == "*"
    else [origin.strip() for origin in settings.backend_cors_origins.split(",") if origin.strip()]
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def current_user(user: TelegramAuthUser = Depends(require_telegram_user)) -> TelegramAuthUser:
    storage.upsert_user(to_storage_user(user))
    return user


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.get("/api/me", response_model=UserResponse)
async def me(user: TelegramAuthUser = Depends(current_user)) -> UserResponse:
    return UserResponse(
        telegram_user_id=user.telegram_user_id,
        first_name=user.first_name,
        username=user.username,
    )


@app.get("/api/profile", response_model=BrandProfileResponse)
async def get_profile(user: TelegramAuthUser = Depends(current_user)) -> BrandProfileResponse:
    profile = storage.get_profile(user.telegram_user_id)
    return BrandProfileResponse(**profile.__dict__)


@app.post("/api/profile", response_model=BrandProfileResponse)
async def save_profile(
    payload: BrandProfileRequest,
    user: TelegramAuthUser = Depends(current_user),
) -> BrandProfileResponse:
    profile = BrandProfile(telegram_user_id=user.telegram_user_id, **payload.model_dump())
    saved_profile = storage.save_profile(profile)
    return BrandProfileResponse(**saved_profile.__dict__)


@app.post("/api/ideas", response_model=GenerateResponse)
async def ideas(
    payload: GenerateRequest,
    user: TelegramAuthUser = Depends(current_user),
) -> GenerateResponse:
    profile = storage.get_profile(user.telegram_user_id)
    result = await generate_ideas(ai_client, profile, payload.topic, payload.goal)
    return GenerateResponse(result=result)


@app.post("/api/story", response_model=GenerateResponse)
async def story(
    payload: GenerateRequest,
    user: TelegramAuthUser = Depends(current_user),
) -> GenerateResponse:
    profile = storage.get_profile(user.telegram_user_id)
    result = await generate_story(ai_client, profile, payload.topic, payload.goal)
    return GenerateResponse(result=result)


@app.post("/api/reel", response_model=GenerateResponse)
async def reel(
    payload: GenerateRequest,
    user: TelegramAuthUser = Depends(current_user),
) -> GenerateResponse:
    profile = storage.get_profile(user.telegram_user_id)
    result = await generate_reel(ai_client, profile, payload.topic, payload.goal)
    return GenerateResponse(result=result)


@app.get("/api/links", response_model=list[LinkResponse])
async def list_links(user: TelegramAuthUser = Depends(current_user)) -> list[LinkResponse]:
    return [
        LinkResponse(
            id=link.id,
            url=link.url,
            description=link.description,
            created_at=link.created_at,
        )
        for link in storage.list_links(user.telegram_user_id)
    ]


@app.post("/api/links", response_model=LinkResponse)
async def save_link(
    payload: LinkRequest,
    user: TelegramAuthUser = Depends(current_user),
) -> LinkResponse:
    if not is_valid_url(payload.url):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid URL")

    description = payload.description.strip()
    if not description:
        description = await fetch_link_description(payload.url)

    link = storage.save_link(user.telegram_user_id, payload.url, description[:600])
    return LinkResponse(
        id=link.id,
        url=link.url,
        description=link.description,
        created_at=link.created_at,
    )


@app.delete("/api/links/{link_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_link(
    link_id: int,
    user: TelegramAuthUser = Depends(current_user),
) -> None:
    deleted = storage.delete_link(user.telegram_user_id, link_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Link not found")
