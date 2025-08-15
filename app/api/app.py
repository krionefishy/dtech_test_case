from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.utils.config import setup_config, Settings
from contextlib import asynccontextmanager
from backend.app.repositories.database import Database
from backend.app.tg_bot.bot import Bot
from backend.app.repositories.database import Database
from backend.app.utils.store import Store, setup_store
from backend.app.utils.services import Service, setup_services
from backend.app.api.middleware.middleware import telegram_auth_middleware
import logging
import asyncio


class Application:
    def __init__(self):
        self.app: FastAPI = FastAPI(title="Pet_Paws_service", lifespan=self.lifespan)
        self.db: Database = Database()
        self.store: Store | None = None
        self.service: Service | None = None
        self.settings: Settings = None


        self._setup_routes()
        self._setup_logging()
        self._setup_middleware()

    def _setup_middleware(self):
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )


    def _setup_logging(self):
        logging.basicConfig(
            level=self.settings.LOGGING_LEVEL,
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )


    def _setup_routes(self):
        #TODO Допилить сюда роуты
        ...


    async def _on_startup(self):
        logger = logging.getLogger("main")
        logger.info("Service is starting")

        setup_store(self)
        setup_services(self)

        await self.db.connect(self.settings.DATABASE_URL)
        self.app.state.db = self.db
        self.app.state.store = self.store
        self.app.state.service = self.service
        self.app.state.bot = self.bot
    

    async def _on_shutdown(self):
        logger = logging.getLogger("main")
        logger.info("service is shutting down")

        await self.db.disconnect()


    @asynccontextmanager
    async def lifespan(self, app: FastAPI):
        await self._on_startup()
        yield
        await self._on_shutdown()


app = Application()