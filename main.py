from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

import models
import schemas
from database import Base, engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="AI BI Assistant API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/sales", response_model=list[schemas.SaleOut])
def list_sales(db: Session = Depends(get_db)):
    stmt = select(models.Sale).order_by(models.Sale.date.desc())
    return db.scalars(stmt).all()


@app.post("/sales", response_model=schemas.SaleOut, status_code=201)
def create_sale(payload: schemas.SaleIn, db: Session = Depends(get_db)):
    sale = models.Sale(**payload.model_dump())
    db.add(sale)
    db.commit()
    db.refresh(sale)
    return sale


@app.post("/sales/bulk", response_model=list[schemas.SaleOut], status_code=201)
def create_sales_bulk(payload: list[schemas.SaleIn], db: Session = Depends(get_db)):
    sales = [models.Sale(**p.model_dump()) for p in payload]
    db.add_all(sales)
    db.commit()
    for s in sales:
        db.refresh(s)
    return sales


@app.put("/sales/{sale_id}", response_model=schemas.SaleOut)
def update_sale(sale_id: str, payload: schemas.SaleIn, db: Session = Depends(get_db)):
    sale = db.get(models.Sale, sale_id)
    if sale is None:
        raise HTTPException(status_code=404, detail="Vente introuvable")
    for key, value in payload.model_dump().items():
        setattr(sale, key, value)
    db.commit()
    db.refresh(sale)
    return sale


@app.delete("/sales/{sale_id}", status_code=204)
def delete_sale(sale_id: str, db: Session = Depends(get_db)):
    sale = db.get(models.Sale, sale_id)
    if sale is None:
        raise HTTPException(status_code=404, detail="Vente introuvable")
    db.delete(sale)
    db.commit()
    return Response(status_code=204)


@app.delete("/sales", status_code=204)
def delete_all_sales(db: Session = Depends(get_db)):
    db.execute(delete(models.Sale))
    db.commit()
    return Response(status_code=204)
