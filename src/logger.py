import time
import requests
from datetime import datetime, timezone
from pymongo import MongoClient
from sqlalchemy import create_engine, Column, String, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker

# --- Configuración ---
API_URL = "http://localhost:8000/transactions"
REQUEST_INTERVAL = 10  # segundos entre peticiones

# MongoDB para logs
MONGO_URI = "mongodb://root:root123@localhost:27018"
DB_LOGS = "logs_api"
COL_LOGS = "logs"

mongo_client = MongoClient(MONGO_URI)
mongo_db = mongo_client[DB_LOGS]
logs_col = mongo_db[COL_LOGS]

# PostgreSQL para transacciones
POSTGRES_URI = "postgresql+psycopg2://admin:admin123@localhost:5433/transactions_api"
engine = create_engine(POSTGRES_URI)
Session = sessionmaker(bind=engine)
session = Session()
Base = declarative_base()

# --- Modelo de PostgreSQL (solo referencia, no crea tabla) ---
class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(String, primary_key=True)
    timestamp = Column(DateTime)
    type = Column(String)
    amount = Column(Float)
    currency = Column(String)
    description = Column(String)
    account_from = Column(String)
    account_to = Column(String)
    balance = Column(Float)

# ⚠️ No crear estructura: la base ya la define docker/init.sql
# Base.metadata.create_all(engine)

# --- Funciones ---
def log(event_type, message, level="INFO", count=None, error=None):
    """Guarda un log estructurado en MongoDB"""
    entry = {
        "timestamp": datetime.now(timezone.utc),  # timezone-aware
        "level": level,
        "event_type": event_type,   # Ej: "request", "db_save", "error"
        "message": message,
        "transaction_count": count,
        "error_detail": str(error) if error else None
    }
    try:
        logs_col.insert_one(entry)
    except Exception as e:
        print(f"[ERROR] Fallo al guardar log en MongoDB: {e}")
    print(f"[{level}] {entry['timestamp']} - {event_type}: {message}")

def fetch_transactions():
    """Hace request a la API y guarda las transacciones en PostgreSQL"""
    try:
        log("request", "Realizando petición a la API")
        resp = requests.get(API_URL, timeout=5)
        resp.raise_for_status()
        data = resp.json()

        tx_count = 0
        for tx in data.get("transactions", []):
            tx["timestamp"] = datetime.fromisoformat(tx["timestamp"])
            tx_entry = Transaction(**tx)
            try:
                session.merge(tx_entry)
                tx_count += 1
            except Exception as e:
                log("db_save", f"Error guardando transacción {tx['id']}", level="ERROR", error=e)

        session.commit()
        log("db_save", f"Guardadas {tx_count} transacciones en PostgreSQL", count=tx_count)

    except requests.RequestException as e:
        log("request", "Error en la petición a la API", level="ERROR", error=e)
    except Exception as e:
        log("process", "Error procesando la respuesta", level="ERROR", error=e)

# --- Loop principal ---
if __name__ == "__main__":
    while True:
        fetch_transactions()
        time.sleep(REQUEST_INTERVAL)
