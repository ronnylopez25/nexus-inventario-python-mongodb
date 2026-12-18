from datetime import datetime, timezone
from typing import Literal, Optional
from pydantic import BaseModel, Field


class ProductCreate(BaseModel):
    sku: str = Field(..., min_length=2, max_length=32, examples=["LAP-001"])
    nombre: str = Field(..., min_length=2, max_length=120, examples=["Laptop Lenovo ThinkPad 16GB"])
    categoria: str = Field(..., min_length=2, max_length=60, examples=["Tecnología"])
    costo_usd: float = Field(..., gt=0, examples=[380.0])
    precio_usd: float = Field(..., gt=0, examples=[495.0])
    stock: int = Field(..., ge=0, examples=[12])
    stock_minimo: int = Field(default=3, ge=0, examples=[3])


class ProductUpdate(BaseModel):
    nombre: Optional[str] = Field(default=None, min_length=2, max_length=120)
    categoria: Optional[str] = Field(default=None, min_length=2, max_length=60)
    costo_usd: Optional[float] = Field(default=None, gt=0)
    precio_usd: Optional[float] = Field(default=None, gt=0)
    stock: Optional[int] = Field(default=None, ge=0)
    stock_minimo: Optional[int] = Field(default=None, ge=0)


class ProductOut(ProductCreate):
    id: str
    margen_porcentaje: float
    alerta_bajo_stock: bool
    actualizado_en: datetime


class SaleItem(BaseModel):
    sku: str
    cantidad: int = Field(..., gt=0)


class SaleCreate(BaseModel):
    cliente: str = Field(..., min_length=2, max_length=120)
    metodo_pago: Literal["USDT_BINANCE", "PAYPAL", "PAGO_MOVIL", "EFECTIVO_USD", "PIX"]
    tasa_cambio_ves: float = Field(default=52.5, gt=0)
    items: list[SaleItem] = Field(..., min_length=1)


class DashboardSummary(BaseModel):
    total_productos: int
    valor_inventario_usd: float
    productos_bajo_stock: int
    ventas_registradas: int
    ingresos_totales_usd: float
    utilidad_estimada_usd: float
    generado_en: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
