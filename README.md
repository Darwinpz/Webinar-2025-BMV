# 🏦 Simulador de Transacciones Bancarias

Este proyecto implementa un **simulador de transacciones bancarias** usando **FastAPI**, **PostgreSQL** y **MongoDB**.  
Permite generar transacciones aleatorias mediante una API REST y registrar logs estructurados de ejecución y almacenamiento en una base de datos.

---

## 📁 Estructura del Proyecto

```
.
├── docker-compose.yml
├── requirements.txt
├── init-postgres/
│   └── 01_schema.sql
└── src/
    ├── api.py
    └── logger.py
```

---

## ⚙️ Descripción General

### 🔹 `api.py`
- Implementa una **API REST con FastAPI**.
- Genera transacciones bancarias aleatorias determinísticas basadas en el tiempo (`window`).
- Expone un endpoint principal:
  - **GET `/transactions`**: Devuelve una lista de transacciones simuladas.

Ejemplo de respuesta:
```json
{
  "generated_at": "2025-10-30T18:00:00Z",
  "window_seconds": 5,
  "seed": 12345,
  "count": 10,
  "transactions": [
    {
      "id": "f3a1b2...",
      "timestamp": "2025-10-30T17:59:55Z",
      "type": "credit",
      "amount": 230.50,
      "currency": "USD",
      "description": "Transferencia recibida",
      "account_from": "****7890",
      "account_to": "****4567",
      "balance": 5050.75
    }
  ]
}
```

### 🔹 `logger.py`
- Actúa como un **cliente de la API** que realiza peticiones periódicas.
- Almacena:
  - Las **transacciones** recibidas en **PostgreSQL**.
  - Los **logs de ejecución** (peticiones, errores, inserciones) en **MongoDB**.
- Realiza peticiones cada `REQUEST_INTERVAL` segundos (por defecto: 10).

---

## 🐳 Docker Compose

El archivo `docker-compose.yml` levanta los servicios necesarios para ejecutar el sistema de manera local.

### Servicios incluidos:
- **MongoDB** (`mongo:7`)
  - Puerto local: `27018`
  - Usuario: `root`
  - Contraseña: `root123`
  - Base de datos: `logs_api`

- **PostgreSQL** (`postgres:16`)
  - Puerto local: `5433`
  - Usuario: `admin`
  - Contraseña: `admin123`
  - Base de datos: `transactions_api`
  - Ejecuta automáticamente el script `init-postgres/01_schema.sql` al iniciar.

---

## 🧱 Script de Base de Datos (PostgreSQL)

El archivo `init-postgres/01_schema.sql` crea el esquema y la tabla principal:

```sql
CREATE SCHEMA IF NOT EXISTS public;

CREATE TABLE IF NOT EXISTS public.transactions (
    id VARCHAR PRIMARY KEY,
    timestamp TIMESTAMP,
    type VARCHAR(50),
    amount FLOAT,
    currency VARCHAR(10),
    description TEXT,
    account_from VARCHAR(50),
    account_to VARCHAR(50),
    balance FLOAT
);

CREATE INDEX IF NOT EXISTS idx_timestamp ON public.transactions(timestamp);
```

---

## 🧩 Instalación y Ejecución

### 1️⃣ Clonar el repositorio
```bash
git clone https://github.com/tu-usuario/simulador-transacciones.git
cd simulador-transacciones
```

### 2️⃣ Crear y activar entorno virtual
```bash
python3 -m venv venv
source venv/bin/activate    # En Linux/Mac
venv\Scripts\activate     # En Windows
```

### 3️⃣ Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4️⃣ Levantar los contenedores
```bash
docker-compose up -d
```

### 5️⃣ Ejecutar la API
```bash
cd src
uvicorn api:app --reload
```

### 6️⃣ Ejecutar el Logger
```bash
python src/logger.py
```

---

## 📘 Endpoints Disponibles

| Método | Endpoint | Descripción |
|--------|-----------|-------------|
| GET | `/transactions` | Genera y devuelve transacciones aleatorias |

Documentación interactiva disponible en:
- Swagger UI → [http://localhost:8000/docs](http://localhost:8000/docs)
- Redoc → [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 🧠 Tecnologías Utilizadas

- **Python 3.x**
- **FastAPI**
- **Pydantic**
- **Requests**
- **SQLAlchemy**
- **PostgreSQL 16**
- **MongoDB 7**
- **Docker Compose**

---

## ✨ Autor

**Darwin Josue Pilaloa Zea**  
📧 Contacto: [dpilaloa@bmv.edu.ec](mailto:dpilaloa@bmv.edu.ec)
