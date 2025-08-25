import os
import time
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="RAG Matemáticas", layout="wide")
st.title("Agente RAG de Matemáticas (local)")

# ---------- 1) Ingesta ----------
st.header("1) Ingestar PDF")
pdf = st.file_uploader("Selecciona el PDF de la prueba", type=["pdf"])
col1, col2 = st.columns([1, 2])

with col1:
    ingest_btn = st.button("Ingestar", type="primary", disabled=pdf is None)
with col2:
    st.caption("Sube el PDF y quedará disponible en la lista de archivos.")

if ingest_btn:
    try:
        with st.status("Cargando archivo…", expanded=False) as s:
            s.update(label="Subiendo PDF al backend…")
            files = {"file": (pdf.name, pdf.getvalue(), "application/pdf")}
            r = requests.post(f"{API_URL}/ai/ingest_pdf", files=files, timeout=180)
            r.raise_for_status()
            data = r.json()["data"]
            s.update(label=f"Ingesta completa: {data['file_name']} • chunks: {data['chunks']}", state="complete")
            st.success("PDF indexado.")
    except Exception as e:
        st.error(f"Error al ingerir: {e}")

st.divider()

# ---------- 2) Consultar archivos ----------
st.header("2) Consultar archivos")
files_data = []
try:
    with st.spinner("Cargando lista de archivos…"):
        r = requests.get(f"{API_URL}/ai/files", timeout=30)
        r.raise_for_status()
        files_data = r.json().get("items", [])
except Exception as e:
    st.error(f"No se pudieron listar archivos: {e}")

if not files_data:
    st.warning("No hay índices. Ingresa un PDF arriba.")
    selected_file = None
else:
    st.dataframe(files_data, use_container_width=True, height=260)
    names = [x["file_name"] for x in files_data]
    selected_file = st.selectbox("Archivo para usar", names, index=0)

st.divider()

# ---------- 3) Consulta ----------
st.header("3) Consultar conceptos del documento")
q = st.text_input("Pregunta (ej.: ¿Qué es continuidad de una función?)", "")
ask_btn = st.button("Preguntar", disabled=(not q or not selected_file))

if ask_btn:
    try:
        with st.status("Consultando al agente…", expanded=False) as s:
            s.update(label="Recuperando contexto…")
            payload = {"question": q, "file_name": selected_file}
            t0 = time.time()
            r = requests.post(f"{API_URL}/ai/ask", json=payload, timeout=180)
            r.raise_for_status()
            data = r.json()
            s.update(label="Generando respuesta…")
            s.update(label="Completado", state="complete")
        st.subheader("Respuesta")
        st.write(data.get("answer", ""))
        st.caption(f"Citas: {data.get('citations', [])} • Latencia: {data.get('latency_ms', int((time.time()-t0)*1000))} ms")
    except Exception as e:
        st.error(f"Error en consulta: {e}")

st.divider()

# ---------- 4) Generar y DESCARGAR guía ----------
# ---------- 4) Generar y DESCARGAR guía ----------
st.header("4) Generar guía educativa")
default_concepts = "Límites, Funciones continuas, Derivadas, Continuidad uniforme, Teorema del valor intermedio"
concepts_raw = st.text_area("Conceptos (separados por coma)", value=default_concepts, height=90)
guide_btn = st.button("Generar y descargar PDF", disabled=(not concepts_raw.strip() or not selected_file))

if guide_btn:
    try:
        with st.status("Creando guía…", expanded=True) as s:
            concepts = [c.strip() for c in concepts_raw.split(",") if c.strip()]
            s.write(f"Conceptos: {', '.join(concepts)}")
            payload = {"concepts": concepts, "file_name": selected_file}
            # solicitamos el PDF directo
            r = requests.post(f"{API_URL}/ai/guide_pdf", json=payload, timeout=600)
            r.raise_for_status()
            pdf_bytes = r.content
            # nombre propuesto por el backend
            cd = r.headers.get("Content-Disposition", "attachment; filename=guide.pdf")
            fname = "guide.pdf"
            if "filename=" in cd:
                fname = cd.split("filename=")[-1].strip().strip('"').strip("'")
            s.update(label="Guía lista", state="complete")

        st.success("Guía generada.")
        st.download_button(
            label="Descargar guía PDF",
            data=pdf_bytes,
            file_name=fname,
            mime="application/pdf",
            type="primary"
        )
    except Exception as e:
        st.error(f"Error al generar o descargar guía: {e}")


st.divider()
st.caption(f"API_URL: {API_URL}")
