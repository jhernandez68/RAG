import os, json, time, glob
from typing import List, Dict, Tuple, Optional
import numpy as np
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import faiss
from fpdf import FPDF
from fpdf.errors import FPDFException
from datetime import datetime

# --- Rutas base ---
BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
DATA = os.path.join(BASE, "data")
UPLOADS = os.path.join(DATA, "uploads")
INDEX = os.path.join(DATA, "index")
GUIDES = os.path.join(BASE, "static", "guides")
LOGS = os.path.join(DATA, "logs")
CACHE = os.path.join(DATA, "cache")
FONTS = os.path.join(BASE, "static", "fonts")
for d in [UPLOADS, INDEX, GUIDES, LOGS, CACHE, FONTS]:
    os.makedirs(d, exist_ok=True)

# --- Config ) ---
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b-instruct")
EMB_MODEL_NAME = os.getenv("EMB_MODEL_NAME", "sentence-transformers/all-MiniLM-L6-v2")


K_ASK = int(os.getenv("K_ASK", 4))
K_GUIDE = int(os.getenv("K_GUIDE", 3))
CTX_ASK = int(os.getenv("CTX_ASK", 2500))
CTX_GUIDE = int(os.getenv("CTX_GUIDE", 1500))


# --- log ---
def _log_jsonl(name: str, obj: dict):
    fp = os.path.join(LOGS, name)
    with open(fp, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")


# --- Embeddings ---
_embedder: Optional[SentenceTransformer] = None
def get_embedder() -> SentenceTransformer:
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformer(EMB_MODEL_NAME)
    return _embedder

def _embed(texts: List[str]) -> np.ndarray:
    if not texts:
        return np.zeros((0, 384), dtype="float32")
    vecs = get_embedder().encode(texts, normalize_embeddings=True)
    return np.array(vecs, dtype="float32")

# --- PDF y chunking ---
def _pdf_pages(path: str) -> List[Tuple[int, str]]:
    r = PdfReader(path)
    out = []
    for i, p in enumerate(r.pages, start=1):
        try:
            txt = p.extract_text() or ""
        except Exception:
            txt = ""
        out.append((i, txt))
    return out

def _chunk(text: str, max_chars=2200, overlap=250) -> List[str]:
    chunks, i, n = [], 0, len(text)
    while i < n:
        j = min(i + max_chars, n)
        ch = text[i:j].strip()
        if ch:
            chunks.append(ch)
        if j == n:
            break
        i = max(0, j - overlap)
    return chunks

# --- FAISS IO ---
def _save_index(base: str, index: faiss.IndexFlatIP, meta: List[Dict]) -> None:
    faiss.write_index(index, base + ".faiss")
    with open(base + ".meta.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False)

def _load_index(base: str) -> Tuple[faiss.IndexFlatIP, List[Dict]]:
    idx = faiss.read_index(base + ".faiss")
    with open(base + ".meta.json", "r", encoding="utf-8") as f:
        meta = json.load(f)
    return idx, meta

def _latest_base() -> Optional[str]:
    files = glob.glob(os.path.join(INDEX, "*.faiss"))
    if not files:
        return None
    files.sort(key=lambda p: os.path.getmtime(p), reverse=True)
    return files[0].removesuffix(".faiss")

# --- Caché de secciones de guía ---
def _cache_path(file_tag: str, concept: str) -> str:
    safe_tag = file_tag.replace(os.sep, "_").replace(" ", "_")
    safe_conc = concept.replace(os.sep, "_").replace(" ", "_")
    return os.path.join(CACHE, f"{safe_tag}__{safe_conc}.md")

def _cache_get(file_tag: str, concept: str) -> Optional[str]:
    p = _cache_path(file_tag, concept)
    return open(p, "r", encoding="utf-8").read() if os.path.exists(p) else None

def _cache_put(file_tag: str, concept: str, md: str) -> None:
    open(_cache_path(file_tag, concept), "w", encoding="utf-8").write(md)

# --- LLM local (Ollama) ---
def _ollama_chat(messages: List[Dict], temperature: float = 0.2, num_predict: int = 600) -> str:
    try:
        import ollama
        res = ollama.chat(
            model=OLLAMA_MODEL,
            messages=messages,
            options={
                "temperature": temperature,
                "top_k": 30,
                "num_ctx": 2048,
                "num_predict": num_predict,
                "repeat_penalty": 1.1,
                "keep_alive": "10m"
            }
        )
        return res["message"]["content"].strip()
    except Exception:
        import requests
        r = requests.post(
            f"{OLLAMA_URL}/api/chat",
            json={
                "model": OLLAMA_MODEL,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "top_k": 30,
                    "num_ctx": 2048,
                    "num_predict": num_predict,
                    "repeat_penalty": 1.1,
                    "keep_alive": "10m"
                }
            },
            timeout=180
        )
        r.raise_for_status()
        return r.json().get("message", {}).get("content", "").strip()

SYSTEM_PROMPT = (
    "Eres un tutor de matemáticas. Responde solo con el CONTEXTO. "
    "Cita páginas como (p.X). Si no está en el contexto, dilo."
)

def _compose_context(hits: List[Dict], max_chars=6000) -> str:
    out, used = [], 0
    for h in hits:
        line = f"[p.{h['page']}] {h['text']}\n"
        if used + len(line) > max_chars:
            break
        out.append(line)
        used += len(line)
    return "".join(out)

# --- Ingesta ---
def ingest_pdf(file_path: str) -> Dict:
    file_name = os.path.basename(file_path)
    pages = _pdf_pages(file_path)
    chunks, meta = [], []
    for page, txt in pages:
        if not txt.strip():
            continue
        for ch in _chunk(txt):
            chunks.append(ch)
            meta.append({"file": file_name, "page": page, "text": ch})
    if not chunks:
        return {"file_name": file_name, "chunks": 0}
    vecs = _embed(chunks)
    index = faiss.IndexFlatIP(vecs.shape[1])
    index.add(vecs)
    base = os.path.join(INDEX, os.path.splitext(file_name)[0])
    _save_index(base, index, meta)
    return {"file_name": file_name, "chunks": len(chunks)}

# --- Retrieve ---
def _retrieve(query: str, file_name: Optional[str], k: int) -> List[Dict]:
    if file_name:
        base = os.path.join(INDEX, os.path.splitext(file_name)[0])
        if not os.path.exists(base + ".faiss"):
            lb = _latest_base()
            if not lb:
                return []
            base = lb
    else:
        lb = _latest_base()
        if not lb:
            return []
        base = lb
    idx, meta = _load_index(base)
    q = _embed([query])
    D, I = idx.search(q, k)
    hits = []
    for idx_i, score in zip(I[0], D[0]):
        if idx_i < 0:
            continue
        h = dict(meta[idx_i])
        h["score"] = float(score)
        hits.append(h)
    return hits

# --- Q&A ---
# --- Q&A ---
def answer(question: str, file_name: Optional[str]) -> Dict:
    t0 = time.time()
    hits = _retrieve(question, file_name, k=K_ASK)
    if not hits:
        return {"answer": "No hay índice cargado. Ingresa un PDF primero.", "citations": [], "latency_ms": 0}

    context = _compose_context(hits, max_chars=CTX_ASK)
    msgs = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"CONTEXTO:\n{context}\n\nPREGUNTA: {question}\nResponde en español."}
    ]

    np_ask = int(os.getenv("NP_ASK", "400"))  # salida máx tokens
    out = _ollama_chat(msgs, num_predict=np_ask)

    ms = int((time.time() - t0) * 1000)

    try:
        _log_jsonl("ask.jsonl", {
            "t": int(time.time()),
            "q": question,
            "file": file_name,
            "latency_ms": ms,
            "ctx_len": len(context),
            "k": K_ASK,
            "npredict": np_ask
        })
    except Exception:
        pass

    return {
        "answer": out,
        "citations": [{"page": h["page"], "score": h["score"]} for h in hits],
        "latency_ms": ms
    }


# --- PDF helpers ---
_CHAR_MAP = {
    "•": "-", "–": "-", "—": "-", "→": "->", "≥": ">=", "≤": "<=", "±": "+/-",
    "×": "x", "÷": "/", "√": "sqrt", "∞": "inf", "≈": "~=", "≠": "!=",
    "∈": "in", "ℝ": "R", "ℤ": "Z", "ℕ": "N", "∑": "sum", "∏": "prod", "∫": "int"
}

def _wrap_long_tokens(s: str, max_run: int = 60) -> str:
    parts = []
    for tok in s.split():
        if len(tok) > max_run:
            chunks = [tok[i:i + max_run] for i in range(0, len(tok), max_run)]
            parts.append(" ".join(chunks))
        else:
            parts.append(tok)
    return " ".join(parts)

def _sanitize_line(s: str, using_unicode_font: bool) -> str:
    s = s.replace("\t", " ")
    for k, v in _CHAR_MAP.items():
        s = s.replace(k, v)
    s = _wrap_long_tokens(s, 60)
    if using_unicode_font:
        return s
    try:
        s.encode("latin-1")
        return s
    except UnicodeEncodeError:
        return s.encode("latin-1", "replace").decode("latin-1")

def _load_pdf_font(pdf: FPDF) -> bool:
    """Intenta cargar un TTF/OTF Unicode. Si falla, usa Helvetica."""
    ttf = os.getenv("FONT_TTF") or os.path.join(FONTS, "DejaVuSans.ttf")
    try:
        if os.path.exists(ttf) and os.path.getsize(ttf) > 50_000:
            pdf.add_font("CustomU", "", ttf, uni=True)
            pdf.set_font("CustomU", size=11)
            return True
    except Exception:
        pass
    pdf.set_font("Helvetica", size=11)
    return False

# --- Guía educativa ---
def _md_to_pdf(md_text: str, out_path: str) -> None:
    pdf = FPDF()
    pdf.set_left_margin(12)
    pdf.set_right_margin(12)
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()
    has_unicode = _load_pdf_font(pdf)

    line_h = 6
    max_w = pdf.w - pdf.l_margin - pdf.r_margin

    def write_wrapped(text: str):
        cur = ""
        for ch in text:
            if pdf.get_string_width((cur + ch)) <= max_w:
                cur += ch
            else:
                if cur:
                    pdf.cell(0, line_h, cur, ln=1)
                    cur = ch
                else:
                    pdf.cell(0, line_h, ch, ln=1)
                    cur = ""
        if cur:
            pdf.cell(0, line_h, cur, ln=1)

    for raw in md_text.splitlines():
        line = raw.replace("### ", "").replace("## ", "").replace("# ", "")
        line = _sanitize_line(line, using_unicode_font=has_unicode)
        line = line.replace("\u200b", " ")
        if not line.strip():
            pdf.ln(line_h)
            continue
        write_wrapped(line)

    pdf.output(out_path)


def build_guide(concepts: List[str], file_name: Optional[str]) -> Dict:
    start = time.time()
    parts = ["Guía educativa generada desde el documento base.\n"]
    file_tag = (file_name or "latest")
    np_guide = int(os.getenv("NP_GUIDE", "600"))

    for c in concepts:
        cached = _cache_get(file_tag, c)
        if cached:
            parts.append(f"# {c}\n{cached}\n")
            continue

        hits = _retrieve(c, file_name, k=K_GUIDE)
        ctx = _compose_context(hits, max_chars=CTX_GUIDE)
        prompt = (
            f"Concepto: {c}\n"
            "Escribe en Markdown:\n"
            "1) Definición\n2) Propiedades\n3) Dos ejemplos resueltos paso a paso\n"
            "4) Cinco ejercicios propuestos\n5) Soluciones\n"
            "Cita páginas como (p.X). Usa solo el CONTEXTO.\n"
            f"CONTEXTO:\n{ctx}"
        )
        md = _ollama_chat(
            [{"role": "system", "content": SYSTEM_PROMPT},
             {"role": "user", "content": prompt}],
            num_predict=np_guide
        )
        _cache_put(file_tag, c, md)
        parts.append(f"# {c}\n{md}\n")

    full_md = "\n".join(parts)
    pdf_name = f"guide_{int(time.time())}.pdf"
    pdf_path = os.path.join(GUIDES, pdf_name)
    _md_to_pdf(full_md, pdf_path)

    ms = int((time.time() - start) * 1000)

    # log
    try:
        _log_jsonl("guide.jsonl", {
            "t": int(time.time()),
            "concepts": concepts,
            "file": file_name,
            "latency_ms": ms,
            "k": K_GUIDE,
            "npredict": np_guide,
            "ctx_chars": sum(len(p) for p in parts)
        })
    except Exception:
        pass

    return {
        "pdf": f"/static/guides/{pdf_name}",
        "concepts": concepts,
        "markdown": full_md,
        "latency_ms": ms
    }


# --- Listado de archivos indexados ---
def list_files() -> Dict:
    items = []
    for meta_path in glob.glob(os.path.join(INDEX, "*.meta.json")):
        base = meta_path[:-10]
        faiss_path = base + ".faiss"
        try:
            with open(meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
        except Exception:
            meta = []
        file_name = (meta[0].get("file") if meta else os.path.basename(base) + ".pdf")
        pages = len({m.get("page") for m in meta if isinstance(m, dict) and "page" in m})
        chunks = len(meta)
        mtime = os.path.getmtime(faiss_path) if os.path.exists(faiss_path) else os.path.getmtime(meta_path)
        items.append({
            "file_name": file_name,
            "chunks": int(chunks),
            "pages": int(pages),
            "updated_at": datetime.fromtimestamp(mtime).isoformat(timespec="seconds"),
        })
    items.sort(key=lambda x: x["updated_at"], reverse=True)
    return {"items": items}
