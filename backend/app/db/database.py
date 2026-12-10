from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings
from app.db.models import Base, CuratedTestRow
from app.services.knowledge_base import load_knowledge_base

settings = get_settings()

db_url = settings.database_url
if db_url.startswith("postgresql://"):
    db_url = db_url.replace("postgresql://", "postgresql+asyncpg://", 1)
elif db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql+asyncpg://", 1)

engine_kwargs: dict = {"pool_pre_ping": True}
if db_url.startswith("sqlite"):
    engine_kwargs = {"connect_args": {"check_same_thread": False}}
else:
    connect_args: dict = {}
    if "supabase.co" in db_url or "supabase.com" in db_url:
        connect_args["ssl"] = "require"
    if "pooler.supabase.com" in db_url or ":6543/" in db_url:
        # Supabase transaction pooler (PgBouncer) requires disabling asyncpg statement cache
        connect_args["statement_cache_size"] = 0
    if connect_args:
        engine_kwargs["connect_args"] = connect_args

engine = create_async_engine(db_url, **engine_kwargs)
AsyncSessionLocal = async_sessionmaker(
    bind=engine, class_=AsyncSession, expire_on_commit=False
)


async def init_database() -> None:
    """Create tables if missing and seed curated knowledge base rows."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    raw_items, _ = load_knowledge_base()
    async with AsyncSessionLocal() as session:
        for item in raw_items:
            existing = await session.get(CuratedTestRow, item["test_id"])
            if not existing:
                session.add(
                    CuratedTestRow(
                        test_id=item["test_id"],
                        display_name=item["display_name"],
                        aliases=item.get("aliases", []),
                        panel=item["panel"],
                        what_it_measures=item["what_it_measures"],
                        why_ordered=item["why_ordered"],
                        review_status=item.get(
                            "review_status", "pending_clinician_review"
                        ),
                        reviewed_by=item.get("reviewed_by"),
                        reviewed_at=item.get("reviewed_at"),
                    )
                )
        await session.commit()


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session
