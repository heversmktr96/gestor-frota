import sqlite3
import models
from pathlib import Path
from sqlmodel import create_engine, SQLModel, Session
from fastapi import Depends
from typing import Annotated

# Caminho do banco de dados

CAMINHO_BASE = Path(__file__).resolve().parent
SQLITE_BASE= CAMINHO_BASE / "frota.db"
SQLITE_URL = f"sqlite:///{SQLITE_BASE}"

engine = create_engine(
    SQLITE_URL,
    connect_args={"check_same_thread": False}
)

def criar_db_tabelas():
    SQLModel.metadata.create_all(engine) # Ler o catálogo e cria as tabelas no frota.db

def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]