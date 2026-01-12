import streamlit as st
import google.generativeai as genai
import time
import os

# Konfigurasi API Gemini
genai.configure(api_key="AIzaSyB1GZrPwUs0Kv6griodtZ3VpevvvIJxrns")

def upload_to_gemini(path, mime_type=None):
    """Mengunggah file ke Gemini Flash."""
    file = genai.upload_file(path, mime_type=mime_type)
    return file

def wait_for_files_active(files):
    """Menunggu proses pemrosesan video di server Google selesai."""
    for name in (f.name for f in files):
        file = genai.get_file(name)
        while file.state.name == "PROCESSING":
            time.sleep(2)
            file = genai.get_file(name)
        if file.state.name != "ACTIVE":
            raise Exception(f"File {file.name} gagal diproses")

# --- UI STREAMLIT ---
st.set_page_config(page_title="AI Prompt Maker", page_icon="🎬")
st.title("🎬 Video-to-Prompt Maker")
st.write("Upload video minimal 10MB untuk membuat prompt otomatis.")

uploaded_file = st.file_uploader("Upload Video (MP4)", type=["mp4"])

if uploaded_file:
    # 1. Validasi Ukuran (Min 10MB)
    file_size_mb = uploaded_file.size / (1024 * 1024)
    
    if file_size_mb < 10:
        st.error(f"❌ Ukuran file terlalu kecil ({file_size_mb:.2f} MB). Minimal 10MB.")
    else:
        st.success(f"✅ Video siap diproses ({file_size_mb:.2f} MB)")
        
        if st.button("Hasilkan Prompt Sekarang"):
            try:
                with st.spinner("Sedang menganalisis video (mungkin memakan waktu 1-2 menit)..."):
                    # Simpan file sementara
                    with open("temp_video.mp4", "wb") as f:
                        f.write(uploaded_file.getbuffer())

                    # Upload ke Google AI
                    video_file = upload_to_gemini("temp_video.mp4", mime_type="video/mp4")
                    wait_for_files_active([video_file])

                    # Inisialisasi Model
                    model = genai.GenerativeModel(model_name="gemini-1.5-flash")
                    
                    # Instruksi khusus untuk membuat prompt
                    chat_session = model.start_chat(history=[])
                    response = chat_session.send_message([
                        video_file,
                        "Analisis video ini secara mendalam. Berdasarkan isinya, buatkan sebuah prompt yang sangat detail agar AI pembuat video (seperti Sora, Runway, atau Pika) bisa menghasilkan video dengan gaya, pencahayaan, subjek, dan atmosfer yang serupa dengan video ini."
                    ])

                    # Tampilkan Hasil
                    st.subheader("✨ Hasil Prompt AI:")
                    st.info(response.text)
                    
                    # Bersihkan file sementara
                    os.remove("temp_video.mp4")
                    
            except Exception as e:
                st.error(f"Terjadi kesalahan: {e}")