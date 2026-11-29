from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

import models
import schemas
from database import Base, engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="AI BI Assistant API",
    description="API REST de gestion des ventes pour l'application AI BI Assistant.",
    version="1.0.0",
    lifespan=lifespan,
    swagger_ui_parameters={"supportedSubmitMethods": ["get"], "defaultModelsExpandDepth": -1},
    openapi_tags=[
        {"name": "Système", "description": "État du service."},
        {"name": "Ventes", "description": "Consultation et gestion des ventes."},
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

HOME = """<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI BI Assistant API</title>
<style>
  body { margin:0; min-height:100vh; display:flex; align-items:center; justify-content:center;
         background:#0f172a; font-family:Segoe UI,system-ui,sans-serif; color:#0f172a; }
  main { background:#fff; width:min(560px,90vw); padding:36px; border-radius:16px; }
  h1 { margin:0 0 6px; font-size:26px; }
  p { color:#64748b; margin:0 0 24px; }
  .badge { display:inline-block; background:#dcfce7; color:#166534; padding:5px 12px;
           border-radius:99px; font-size:13px; font-weight:600; margin-bottom:18px; }
  .card { border:1px solid #e2e8f0; border-radius:12px; padding:18px; margin-bottom:24px; }
  .card strong { display:block; font-size:30px; }
  .card span { color:#64748b; font-size:14px; }
  a { display:inline-block; padding:11px 18px; border-radius:9px; text-decoration:none;
      font-weight:600; font-size:14px; margin:0 8px 8px 0; border:1px solid #e2e8f0; color:#0f172a; }
  a.primary { background:#4f46e5; border-color:#4f46e5; color:#fff; }
</style>
</head>
<body>
<main>
  <div class="badge">&#9679; API en ligne</div>
  <h1>AI BI Assistant API</h1>
  <p>Service REST de gestion des ventes, développé avec FastAPI.</p>
  <div class="card"><strong>__COUNT__</strong><span>ventes enregistrées</span></div>
  <a class="primary" href="/docs">Documentation</a>
  <a href="http://localhost:5173">Ouvrir l'application</a>
  <a href="/health">État du service</a>
</main>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home(db: Session = Depends(get_db)):
    count = db.scalar(select(func.count()).select_from(models.Sale))
    return HOME.replace("__COUNT__", str(count))


@app.get("/health", tags=["Système"], summary="Vérifier l'état de l'API")
def health():
    return {"status": "ok"}


@app.get("/sales", response_model=list[schemas.SaleOut], tags=["Ventes"], summary="Lister les ventes")
def list_sales(db: Session = Depends(get_db)):
    stmt = select(models.Sale).order_by(models.Sale.date.desc())
    return db.scalars(stmt).all()


@app.post("/sales", response_model=schemas.SaleOut, status_code=201,
          tags=["Ventes"], summary="Ajouter une vente")
def create_sale(payload: schemas.SaleIn, db: Session = Depends(get_db)):
    sale = models.Sale(**payload.model_dump())
    db.add(sale)
    db.commit()
    db.refresh(sale)
    return sale


@app.post("/sales/bulk", response_model=list[schemas.SaleOut], status_code=201,
          tags=["Ventes"], summary="Importer plusieurs ventes")
def create_sales_bulk(payload: list[schemas.SaleIn], db: Session = Depends(get_db)):
    sales = [models.Sale(**p.model_dump()) for p in payload]
    db.add_all(sales)
    db.commit()
    for s in sales:
        db.refresh(s)
    return sales


@app.put("/sales/{sale_id}", response_model=schemas.SaleOut,
         tags=["Ventes"], summary="Modifier une vente")
def update_sale(sale_id: str, payload: schemas.SaleIn, db: Session = Depends(get_db)):
    sale = db.get(models.Sale, sale_id)
    if sale is None:
        raise HTTPException(status_code=404, detail="Vente introuvable")
    for key, value in payload.model_dump().items():
        setattr(sale, key, value)
    db.commit()
    db.refresh(sale)
    return sale


@app.delete("/sales/{sale_id}", status_code=204, tags=["Ventes"], summary="Supprimer une vente")
def delete_sale(sale_id: str, db: Session = Depends(get_db)):
    sale = db.get(models.Sale, sale_id)
    if sale is None:
        raise HTTPException(status_code=404, detail="Vente introuvable")
    db.delete(sale)
    db.commit()
    return Response(status_code=204)


@app.delete("/sales", status_code=204, tags=["Ventes"], summary="Supprimer toutes les ventes (exige ?confirm=true)")
def delete_all_sales(confirm: bool = False, db: Session = Depends(get_db)):
    if not confirm:
        raise HTTPException(status_code=400, detail='Ajoutez ?confirm=true pour effacer toutes les ventes.')
    db.execute(delete(models.Sale))
    db.commit()
    return Response(status_code=204)
