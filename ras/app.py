
import time
import streamlit as st
import os, sys
sys.path.append(os.path.dirname(__file__))

import pandas as pd

# --- Robust path handling so "core" can be found even if app.py is inside a subfolder
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [
    HERE,
    os.path.abspath(os.path.join(HERE, "..")),
    os.path.abspath(os.path.join(HERE, "../..")),
]
for base in CANDIDATES:
    core_dir = os.path.join(base, "core")
    if os.path.isdir(core_dir) and base not in sys.path:
        sys.path.insert(0, base)
        break


from core.models import PrintJob, JobStatus
from core.processor import JobProcessor

st.set_page_config(page_title="PrintQueue – Streamlit", page_icon="🖨️", layout="wide")

# --- State
if "processor" not in st.session_state:
    st.session_state.processor = JobProcessor(concurrency=2, processing_time=0.5)
if "running" not in st.session_state:
    st.session_state.running = False

proc: JobProcessor = st.session_state.processor

st.title("🖨️ PrintQueue – Simulador Streamlit (UI principal: app.py)")
st.caption("Estructura organizada: app.py importa módulos en /core.")

with st.sidebar:
    st.header("Config")
    conc = st.slider("Concurrencia", 1, 8, proc.concurrency)
    speed = st.slider("Segundos por página", 0.1, 2.0, float(proc.processing_time), 0.1)
    if conc != proc.concurrency or speed != proc.processing_time:
        proc.concurrency = conc
        proc.processing_time = float(speed)
        # Ajustar slots si cambió la concurrencia
        from itertools import zip_longest
        current = proc.active_jobs()
        proc.slots = [None]*proc.concurrency
        for i, j in enumerate(current[:proc.concurrency]):
            proc.slots[i] = j

    st.divider()
    st.header("Control")
    st.session_state.running = st.toggle("Procesar en vivo", value=st.session_state.running)

colA, colB = st.columns([1,2])

with colA:
    st.subheader("Nuevo trabajo")
    with st.form("new_job"):
        owner = st.text_input("Propietario", "user1")
        pages = st.number_input("Páginas", 1, 500, 10)
        priority = st.number_input("Prioridad (0=alta)", 0, 10, 5)
        submitted = st.form_submit_button("Encolar")
        if submitted:
            job = PrintJob.new(owner=owner, pages=int(pages), priority=int(priority))
            proc.enqueue(job)
            st.success(f"Trabajo encolado: {job.id}")

    st.subheader("En cola")
    q = proc.queued_jobs()
    if q:
        for j in q:
            st.write(f"• {j.id} — {j.owner} — {j.pages} pág — prio {j.priority}")
    else:
        st.caption("No hay trabajos en cola.")

    st.divider()
    st.subheader("Activos")
    a = proc.active_jobs()
    if a:
        for j in a:
            st.write(f"▶ {j.id} — {j.owner} — {j.processed_pages}/{j.pages} pág")
            if st.button(f"Cancelar {j.id}", key=f"cancel_{j.id}"):
                proc.cancel(j.id)
    else:
        st.caption("No hay trabajos activos.")

with colB:
    st.subheader("Historial")
    done = proc.history.done
    canc = proc.history.cancelled
    df1 = pd.DataFrame([{
        "ID": j.id, "Owner": j.owner, "Pages": j.pages,
        "Priority": j.priority, "Status": j.status,
    } for j in done])
    df2 = pd.DataFrame([{
        "ID": j.id, "Owner": j.owner, "Pages": j.pages,
        "Priority": j.priority, "Status": j.status,
    } for j in canc])
    st.write("✅ Completados")
    st.dataframe(df1 if not df1.empty else pd.DataFrame(columns=["ID","Owner","Pages","Priority","Status"]))
    st.write("❌ Cancelados")
    st.dataframe(df2 if not df2.empty else pd.DataFrame(columns=["ID","Owner","Pages","Priority","Status"]))

# Loop liviano
if st.session_state.running:
    # Un pequeño bucle para simular avance mientras el usuario ve la página
    # Nota: en Streamlit Cloud conviene que los bucles sean cortos.
    for _ in range(5):
        proc.tick()
        time.sleep(0.2)
        st.rerun()
