# Nexus Inventario & Analítica Multimoneda — API REST Asíncrona (Python + FastAPI + MongoDB)

[![Python 3.12](https://img.shields.io/badge/Python_3.12-FastAPI_Async-3776ab?style=for-the-badge&logo=python)](https://fastapi.tiangolo.com/)
[![MongoDB](https://img.shields.io/badge/MongoDB_7-Motor_Async_%2B_Pipelines-47a248?style=for-the-badge&logo=mongodb)](https://www.mongodb.com/)
[![Docker](https://img.shields.io/badge/Docker-Compose_Ready-2496ed?style=for-the-badge&logo=docker)](https://www.docker.com/)

Backend RESTful de alto rendimiento desarrollado en **Python con FastAPI, Pydantic v2 y MongoDB asíncrono (`Motor`)** para la gestión de catálogos comerciales, control atómico de stock, alertas de reposición, facturación multimoneda (**USD, USDT Binance, PayPal, PIX, Bolívares**) y analítica financiera mediante *MongoDB Aggregation Pipelines*.

---

## 🎯 Problema que Resuelve

Comercios distribuidores y tiendas online en Latinoamérica necesitan una API rápida, tipada y escalable para conectar catálogos web o aplicaciones móviles Android con control exacto de inventario, cálculo automático de márgenes de ganancia en dólares, conversión cambiaria al instante y métricas ejecutivas sin cuellos de botella.

---

## ✨ Funcionalidades Clave

- **Arquitectura 100% Asíncrona (`FastAPI` + `Motor`):** Operaciones no bloqueantes sobre colecciones indexadas de MongoDB (`sku` único, búsqueda por expresiones regulares y filtros con `$expr`).
- **Control Inteligente de Stock y Márgenes:** Cálculo automático del porcentaje de margen bruto por SKU y detección instantánea de productos en nivel crítico (`alerta_bajo_stock`).
- **Procesamiento de Ventas Multimoneda:** Validación previa de disponibilidad, descuento atómico de inventario (`$inc`) y registro de órdenes con conversión simultánea USD / VES y métodos de pago internacionales (`USDT_BINANCE`, `PAYPAL`, `PIX`, `PAGO_MOVIL`).
- **Analítica Financiera con Aggregation Pipelines (`/api/v1/analitica/resumen`):** Resumen ejecutivo calculado directamente en el motor de MongoDB (valorización de inventario, ingresos acumulados, utilidad neta estimada y conteo de alertas).
- **Documentación OpenAPI / Swagger Automática:** Disponible en `/docs` y `/redoc`, lista para pruebas e integración con clientes React o Android.
- **Despliegue Instantáneo con Docker Compose:** Levanta API + MongoDB 7 con un solo comando.

---

## 🛠️ Stack Tecnológico

- **Lenguaje & Framework:** Python 3.12, FastAPI, Uvicorn, Pydantic v2.
- **Base de Datos NoSQL:** MongoDB 7 (`motor` async driver, Aggregation Framework, índices únicos).
- **DevOps & Testing:** Docker, Docker Compose, Pytest (`tests/test_api.py`).

---

## 🚀 Ejecución Rápida

### Opción A: Con Docker Compose (Recomendado)
```bash
git clone https://github.com/ronnylopez25/nexus-inventario-python-mongodb.git
cd nexus-inventario-python-mongodb
cp .env.example .env
docker compose up --build
```
La API y su documentación interactiva Swagger estarán disponibles en `http://localhost:8000/docs`.

### Opción B: Entorno Virtual Local
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate | Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

---

## 👨‍💻 Autor

**Ronny López** — Desarrollador Web Full-Stack, PWAs y Aplicaciones Android (APK)  
- GitHub: [@ronnylopez25](https://github.com/ronnylopez25)  
- Contacto directo (WhatsApp): [+58 414-2047037](https://wa.me/584142047037)
