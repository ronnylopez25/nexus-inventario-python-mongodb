import os
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "nexus_inventario")

_client: AsyncIOMotorClient | None = None


def get_database() -> AsyncIOMotorDatabase:
    global _client
    if _client is None:
        _client = AsyncIOMotorClient(MONGODB_URI)
    return _client[MONGODB_DB_NAME]


async def ensure_indexes(db: AsyncIOMotorDatabase) -> None:
    await db.productos.create_index("sku", unique=True)
    await db.productos.create_index("categoria")
    await db.ventas.create_index("creado_en")
