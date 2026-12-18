from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database import ensure_indexes, get_database
from app.models import (
    DashboardSummary,
    ProductCreate,
    ProductOut,
    ProductUpdate,
    SaleCreate,
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    db = get_database()
    try:
        await ensure_indexes(db)
    except Exception:
        # Permite levantar en modo test/CI incluso sin instancia activa al iniciar
        pass
    yield


app = FastAPI(
    title="Nexus Inventario & Analítica Multimoneda API",
    description=(
        "API REST asíncrona con Python (FastAPI) y MongoDB (Motor) para control de stock, "
        "alertas de reposición, ventas multimoneda (USD / USDT / PayPal / VES / PIX) y "
        "agregaciones financieras en tiempo real."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def serialize_product(doc: dict[str, Any]) -> ProductOut:
    costo = float(doc["costo_usd"])
    precio = float(doc["precio_usd"])
    margen = round(((precio - costo) / precio) * 100, 2) if precio > 0 else 0.0
    return ProductOut(
        id=str(doc.get("_id", doc["sku"])),
        sku=doc["sku"],
        nombre=doc["nombre"],
        categoria=doc["categoria"],
        costo_usd=costo,
        precio_usd=precio,
        stock=int(doc["stock"]),
        stock_minimo=int(doc.get("stock_minimo", 3)),
        margen_porcentaje=margen,
        alerta_bajo_stock=int(doc["stock"]) <= int(doc.get("stock_minimo", 3)),
        actualizado_en=doc.get("actualizado_en", datetime.now(timezone.utc)),
    )


@app.get("/health", tags=["Sistema"])
async def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "nexus-inventario-mongodb"}


@app.post(
    "/api/v1/productos",
    response_model=ProductOut,
    status_code=status.HTTP_201_CREATED,
    tags=["Inventario"],
)
async def crear_producto(
    payload: ProductCreate,
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> ProductOut:
    sku_norm = payload.sku.strip().upper()
    existente = await db.productos.find_one({"sku": sku_norm})
    if existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ya existe un producto registrado con el SKU {sku_norm}.",
        )

    doc = payload.model_dump()
    doc["sku"] = sku_norm
    doc["actualizado_en"] = datetime.now(timezone.utc)
    res = await db.productos.insert_one(doc)
    doc["_id"] = res.inserted_id
    return serialize_product(doc)


@app.get("/api/v1/productos", response_model=list[ProductOut], tags=["Inventario"])
async def listar_productos(
    categoria: str | None = Query(default=None),
    solo_bajo_stock: bool = Query(default=False),
    buscar: str | None = Query(default=None),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> list[ProductOut]:
    filtro: dict[str, Any] = {}
    if categoria:
        filtro["categoria"] = categoria
    if buscar:
        filtro["$or"] = [
            {"nombre": {"$regex": buscar, "$options": "i"}},
            {"sku": {"$regex": buscar, "$options": "i"}},
        ]
    if solo_bajo_stock:
        filtro["$expr"] = {"$lte": ["$stock", "$stock_minimo"]}

    cursor = db.productos.find(filtro).sort("nombre", 1)
    docs = await cursor.to_list(length=250)
    return [serialize_product(d) for d in docs]


@app.patch("/api/v1/productos/{sku}", response_model=ProductOut, tags=["Inventario"])
async def actualizar_producto(
    sku: str,
    cambios: ProductUpdate,
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> ProductOut:
    sku_norm = sku.strip().upper()
    update_fields = {k: v for k, v in cambios.model_dump().items() if v is not None}
    if not update_fields:
        raise HTTPException(status_code=400, detail="No se enviaron campos para actualizar.")

    update_fields["actualizado_en"] = datetime.now(timezone.utc)
    doc = await db.productos.find_one_and_update(
        {"sku": sku_norm},
        {"$set": update_fields},
        return_document=True,
    )
    if not doc:
        raise HTTPException(status_code=404, detail=f"Producto {sku_norm} no encontrado.")
    return serialize_product(doc)


@app.post("/api/v1/ventas", status_code=status.HTTP_201_CREATED, tags=["Ventas"])
async def registrar_venta(
    orden: SaleCreate,
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> dict[str, Any]:
    lineas: list[dict[str, Any]] = []
    total_usd = 0.0
    utilidad_usd = 0.0

    for item in orden.items:
        sku_norm = item.sku.strip().upper()
        prod = await db.productos.find_one({"sku": sku_norm})
        if not prod:
            raise HTTPException(status_code=404, detail=f"SKU {sku_norm} no existe.")
        if int(prod["stock"]) < item.cantidad:
            raise HTTPException(
                status_code=409,
                detail=f"Stock insuficiente para {sku_norm} (disponible: {prod['stock']}).",
            )

        subtotal = round(float(prod["precio_usd"]) * item.cantidad, 2)
        ganancia = round((float(prod["precio_usd"]) - float(prod["costo_usd"])) * item.cantidad, 2)
        total_usd = round(total_usd + subtotal, 2)
        utilidad_usd = round(utilidad_usd + ganancia, 2)
        lineas.append(
            {
                "sku": sku_norm,
                "nombre": prod["nombre"],
                "cantidad": item.cantidad,
                "precio_unitario_usd": float(prod["precio_usd"]),
                "subtotal_usd": subtotal,
                "utilidad_usd": ganancia,
            }
        )

    for linea in lineas:
        await db.productos.update_one(
            {"sku": linea["sku"]},
            {
                "$inc": {"stock": -linea["cantidad"]},
                "$set": {"actualizado_en": datetime.now(timezone.utc)},
            },
        )

    venta_doc = {
        "cliente": orden.cliente,
        "metodo_pago": orden.metodo_pago,
        "tasa_cambio_ves": orden.tasa_cambio_ves,
        "total_usd": total_usd,
        "total_ves": round(total_usd * orden.tasa_cambio_ves, 2),
        "utilidad_usd": utilidad_usd,
        "items": lineas,
        "creado_en": datetime.now(timezone.utc),
    }
    res = await db.ventas.insert_one(venta_doc)
    venta_doc["id"] = str(res.inserted_id)
    venta_doc.pop("_id", None)
    return venta_doc


@app.get("/api/v1/analitica/resumen", response_model=DashboardSummary, tags=["Analítica"])
async def resumen_ejecutivo(
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> DashboardSummary:
    inv_pipeline = [
        {
            "$group": {
                "_id": None,
                "total_productos": {"$sum": 1},
                "valor_inventario_usd": {"$sum": {"$multiply": ["$precio_usd", "$stock"]}},
                "productos_bajo_stock": {
                    "$sum": {
                        "$cond": [{"$lte": ["$stock", "$stock_minimo"]}, 1, 0]
                    }
                },
            }
        }
    ]
    ventas_pipeline = [
        {
            "$group": {
                "_id": None,
                "ventas_registradas": {"$sum": 1},
                "ingresos_totales_usd": {"$sum": "$total_usd"},
                "utilidad_estimada_usd": {"$sum": "$utilidad_usd"},
            }
        }
    ]

    inv_res = await db.productos.aggregate(inv_pipeline).to_list(length=1)
    ven_res = await db.ventas.aggregate(ventas_pipeline).to_list(length=1)

    inv = inv_res[0] if inv_res else {}
    ven = ven_res[0] if ven_res else {}

    return DashboardSummary(
        total_productos=int(inv.get("total_productos", 0)),
        valor_inventario_usd=round(float(inv.get("valor_inventario_usd", 0.0)), 2),
        productos_bajo_stock=int(inv.get("productos_bajo_stock", 0)),
        ventas_registradas=int(ven.get("ventas_registradas", 0)),
        ingresos_totales_usd=round(float(ven.get("ingresos_totales_usd", 0.0)), 2),
        utilidad_estimada_usd=round(float(ven.get("utilidad_estimada_usd", 0.0)), 2),
    )
