import streamlit as st
import requests

st.set_page_config(page_title="Umbra AI Tutor", layout="wide")
st.title("🎓 Umbra Local AI Tutor")

# Sidebar untuk Knowledge Base
with st.sidebar:
    st.header("Knowledge Base")
    uploaded_file = st.file_uploader("Upload Buku Pelajaran (PDF)", type="pdf")
    
    if st.button("Ingest Materi"):
        if uploaded_file:
            with st.spinner("Sedang memproses buku... (Bisa 2-3 menit)"):
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                try:
                    # Timeout ingest diperpanjang jadi 600 detik
                    res = requests.post("http://localhost:8000/ingest", files=files, timeout=600)
                    if res.status_code == 200:
                        st.success(f"Berhasil: {uploaded_file.name} masuk database!")
                    else:
                        st.error(f"Error {res.status_code}: {res.text}")
                except Exception as e:
                    st.error(f"Gagal Ingest: {e}")
        else:
            st.warning("Pilih file PDF dulu.")

# Main Chat Interface
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Tanyakan sesuatu..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Sedang berpikir... (Jangan refresh)"):
            try:
                # PERBAIKAN UTAMA: Timeout dinaikkan jadi 600 detik (10 menit)
                # Agar NUC i5 sempat berpikir tanpa diputus koneksinya.
                response = requests.post(f"http://localhost:8000/chat?question={prompt}", timeout=600)
                
                if response.status_code == 200:
                    answer = response.json()["answer"]
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                else:
                    st.error("Server AI error (Cek Terminal 'server.py').")
            except requests.exceptions.ReadTimeout:
                st.error("Waktu habis! Tapi server mungkin masih bekerja. Coba tanya ulang yang lebih simpel.")
            except Exception as e:
                st.error(f"Koneksi Error: {e}")