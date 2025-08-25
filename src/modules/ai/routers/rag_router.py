from typing import Optional, List
import os
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from src.modules.ai.services import rag_service as rag

router = APIRouter(prefix="/ai", tags=["ai -> rag"])

class AskIn(BaseModel):
    question: str
    file_name: Optional[str] = None

class AskOut(BaseModel):
    answer: str
    citations: list
    latency_ms: int

class GuideIn(BaseModel):
    concepts: List[str]
    file_name: Optional[str] = None

class GuideOut(BaseModel):
    pdf: str
    concepts: List[str]
    latency_ms: int

@router.post("/ingest_pdf")
async def ingest_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Solo PDF")
    dst = os.path.join(rag.UPLOADS, file.filename)
    with open(dst, "wb") as f:
        f.write(await file.read())
    return {"ok": True, "data": rag.ingest_pdf(dst)}

@router.post("/ask", response_model=AskOut)
async def ask(payload: AskIn):
    out = rag.answer(payload.question, payload.file_name)
    return AskOut(**out)

@router.post("/guide", response_model=GuideOut)
async def guide(payload: GuideIn):
    out = rag.build_guide(payload.concepts, payload.file_name)
    return GuideOut(pdf=out["pdf"], concepts=out["concepts"], latency_ms=out["latency_ms"])

@router.get("/files")
async def files():
    return rag.list_files()

# NUEVO: descarga directa del PDF generado
@router.post("/guide_pdf")
async def guide_pdf(payload: GuideIn):
    out = rag.build_guide(payload.concepts, payload.file_name)
    fname = os.path.basename(out["pdf"])              # guide_*.pdf
    abs_path = os.path.join(rag.GUIDES, fname)
    if not os.path.exists(abs_path):
        raise HTTPException(status_code=500, detail="No se pudo generar el PDF")
    return FileResponse(
        abs_path,
        media_type="application/pdf",
        filename=fname,
        headers={"Cache-Control": "no-store"}
    )
