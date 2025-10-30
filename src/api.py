from fastapi import FastAPI, Query
from pydantic import BaseModel
from typing import List
from datetime import datetime, timezone
import time, random, uuid

app = FastAPI(
    title="Simulador de Transacciones Bancarias",
    description="API que genera transacciones bancarias aleatorias basadas en el tiempo de la petición.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Modelos de Pydantic para la documentación
class Transaction(BaseModel):
    id: str
    timestamp: str
    type: str
    amount: float
    currency: str
    description: str
    account_from: str
    account_to: str
    balance: float

class TransactionsResponse(BaseModel):
    generated_at: str
    window_seconds: int
    seed: int
    count: int
    transactions: List[Transaction]

# Funciones de simulación
def mask_account(acc: str) -> str:
    return "****" + acc[-4:]

def generate_transactions(now_ts=None, count=5, window=60):
    if now_ts is None:
        now_ts = time.time()
    seed = int(now_ts // window)
    rnd = random.Random(seed)

    transactions = []
    actual_count = max(1, int(rnd.gauss(count, max(1, count*0.3))))
    actual_count = min(max(actual_count, 1), 50)

    currencies = ["USD", "EUR", "GBP", "PEN"]
    types = ["debit", "credit"]
    descriptions = [
        "Pago POS", "Transferencia recibida", "Compra online", "Retiro cajero",
        "Depósito", "Pago de servicio", "Comisión bancaria", "Transferencia enviada"
    ]

    base_balance = round(rnd.uniform(50, 20000), 2)

    for i in range(actual_count):
        tx_time = now_ts - rnd.uniform(0, window)
        tx_dt = datetime.fromtimestamp(tx_time, tz=timezone.utc).isoformat()
        amount = round(rnd.uniform(1, 2000), 2)
        currency = rnd.choice(currencies)
        ttype = rnd.choice(types)
        desc = rnd.choice(descriptions)
        acc_from = str(1000000000 + rnd.randint(0, 899999999)).zfill(10)
        acc_to = str(2000000000 + rnd.randint(0, 899999999)).zfill(10)
        tx = {
            "id": str(uuid.UUID(int=rnd.getrandbits(128))),
            "timestamp": tx_dt,
            "type": ttype,
            "amount": amount,
            "currency": currency,
            "description": desc,
            "account_from": mask_account(acc_from),
            "account_to": mask_account(acc_to),
            "balance": round(base_balance + (amount if ttype=="credit" else -amount), 2)
        }
        base_balance = tx["balance"]
        transactions.append(tx)

    transactions.sort(key=lambda x: x["timestamp"], reverse=True)
    return {
        "generated_at": datetime.fromtimestamp(now_ts, tz=timezone.utc).isoformat(),
        "window_seconds": window,
        "seed": seed,
        "count": len(transactions),
        "transactions": transactions
    }

# Endpoint
@app.get("/transactions", response_model=TransactionsResponse, summary="Obtener transacciones aleatorias")
def transactions_endpoint(
    count: int = Query(20, description="Número máximo de transacciones a generar"),
    window: int = Query(5, description="Ventana de tiempo en segundos para semilla determinística")
):
    """
    Genera transacciones bancarias aleatorias.  
    La respuesta depende del momento de la petición y de la ventana de tiempo especificada.

    - **count**: número de transacciones a generar (por defecto 5)
    - **window**: ventana de tiempo en segundos para la semilla (por defecto 60)
    """
    now_ts = time.time()
    return generate_transactions(now_ts=now_ts, count=count, window=window)
