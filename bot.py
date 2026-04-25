import logging

from database import create_app_engine, init_db
from config import get_settings
from services.storage import StorageService
from telegram_bot import run_bot


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    settings = get_settings()
    engine = create_app_engine(settings)
    init_db(engine)
    run_bot(settings, StorageService(engine))
