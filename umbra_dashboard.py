import streamlit as st
import chromadb
import pandas as pd
import plotly.express as px
import os
from datetime import datetime

# Path absolut
CHROMA_DIR = r"C:\UMBRA_CORE\DAEMON\EVOLUTION_DB"
STATE_FILE = r"C:\UMBRA_CORE\DAEMON\system_state.txt"

st.set_page_config(page_title="UMBRA SATORI", layout="wide", page_icon="👁️")

st.markdown("""
    <style>
    .main { background-color: #0e1117; color: #00ff41; }
    .stMetric { background-color: #1a1c23; padding: 15px; border-radius: 10px; border: 1px solid #00ff41; }
    </style>
    """, unsafe_allow_html=True)

st.title("👁️ UMBRA SATORI: EVOLUTION MONITOR v1.3")

# --- SIDEBAR: STATE REALTIME ---
st.sidebar.header("SYSTEM STATUS: OVERCLOCKED")
if os.path.exists(STATE_FILE):
    with open(STATE_FILE, "r") as f:
        state_data = f.read().split(",")
        st.sidebar.metric("Current Cycle", state_data[0])
        st.sidebar.metric("Evolution Level", f"{float(state_data[1]):.4f}")

try:
    client = chromadb.PersistentClient(path=CHROMA_DIR)
    # List semua koleksi yang ada di database
    collections = client.list_collections()
    
    if not collections:
        st.warning("Menunggu inisialisasi ChromaDB oleh Daemon...")
    else:
        # Gabungkan data dari semua koleksi (Lama & Baru)
        all_records = []
        for coll_name in [c.name for c in collections]:
            coll = client.get_collection(name=coll_name)
            data = coll.get()
            if data and data['documents']:
                for i in range(len(data['documents'])):
                    meta = data['metadatas'][i]
                    all_records.append({
                        "Timestamp": pd.to_datetime(meta.get('timestamp', datetime.now())),
                        "Type": meta.get('type', 'INSIGHT'),
                        "Level": float(meta.get('level', meta.get('evolution_level', 1.0))),
                        "Content": data['documents'][i],
                        "Source": coll_name
                    })

        if all_records:
            df = pd.DataFrame(all_records).sort_values("Timestamp")
            
            # --- METRICS ---
            col1, col2, col3 = st.columns(3)
            col1.metric("Total Intelligence Nodes", len(df))
            col2.metric("Active Collections", len(collections))
            col3.metric("Last Mutation", df['Timestamp'].max().strftime('%H:%M:%S'))

            # --- GRAPH ---
            st.subheader("📈 Neural Growth Path")
            fig = px.line(df, x="Timestamp", y="Level", markers=True, color="Source")
            fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font_color="#00ff41")
            st.plotly_chart(fig, use_container_width=True)

            # --- CONTENT ---
            st.subheader("🧠 Neural Content Inspect")
            idx = st.select_slider("Slide to traverse memory", options=df.index.tolist())
            st.code(df.loc[idx, "Content"], language="python")
            st.caption(f"Source: {df.loc[idx, 'Source']} | Time: {df.loc[idx, 'Timestamp']}")

        else:
            st.info("Koleksi ditemukan, tapi belum ada dokumen tersimpan. Jalankan umbra_daemon.py")

except Exception as e:
    st.error(f"Kernel Error: {e}")

if st.sidebar.button("Force Refresh"):
    st.rerun()