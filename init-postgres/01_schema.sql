-- Crear esquema y tabla de transacciones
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

-- Index opcional para consultas rápidas
CREATE INDEX IF NOT EXISTS idx_timestamp ON public.transactions(timestamp);
