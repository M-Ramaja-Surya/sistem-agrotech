import streamlit as st
import cv2
import numpy as np
from PIL import Image

# --- 1. CONFIG DASHBOARD ---
st.set_page_config(page_title="Integrated Farming 8x25", layout="wide", page_icon="🌾")
st.title("🌾 Dashboard Pertanian Terpadu")

# --- 2. PILAR DATA (SIMULASI SENSOR IoT) ---
st.sidebar.header("📡 Data Sensor Lahan (IoT)")
kadar_amonia = st.sidebar.slider("Kadar Amonia Kolam Ikan", 0.0, 1.0, 0.8)
lembap_tanah = st.sidebar.slider("Kelembapan Tanah (%)", 0, 100, 25)

def cek_status_lahan(amonia, tanah):
    if amonia > 0.5 and tanah < 30:
        return "ALIRKAN AIR KOLAM KE SAYUR (Pupuk & Siram) 🔄", "success"
    elif amonia > 0.5 and tanah >= 30:
        return "NYALAKAN FILTER KOLAM (Amonia Tinggi) 🚰", "warning"
    elif amonia <= 0.5 and tanah < 30:
        return "SIRAM TANAMAN SEKARANG! (Tanah Kering) 💧", "error"
    else:
        return "KONDISI LAHAN & KOLAM AMAN ✅", "info"

rekomendasi_iot, status_color = cek_status_lahan(kadar_amonia, lembap_tanah)

st.sidebar.divider()
st.sidebar.subheader("🤖 Tindakan Sistem:")
if status_color == "success":
    st.sidebar.success(rekomendasi_iot)
elif status_color == "warning":
    st.sidebar.warning(rekomendasi_iot)
elif status_color == "error":
    st.sidebar.error(rekomendasi_iot)
else:
    st.sidebar.info(rekomendasi_iot)


# --- FITUR: AUTO-KALIBRASI AI ---
st.sidebar.divider()
st.sidebar.header("⚙️ Auto-Kalibrasi AI Daun")
jenis_tanaman = st.sidebar.selectbox(
    "Pilih Jenis Tanaman yang Difoto:",
    ("Cabai", "Padi", "Tomat", "Sayuran Daun (Bayam/Kangkung)", "Lainnya (Manual)")
)

if jenis_tanaman == "Cabai":
    batas_tekstur = 6.0
    st.sidebar.success(f"✅ AI disetel untuk {jenis_tanaman}")
elif jenis_tanaman == "Padi":
    batas_tekstur = 12.0
    st.sidebar.success(f"✅ AI disetel untuk {jenis_tanaman}")
elif jenis_tanaman == "Tomat":
    batas_tekstur = 8.0
    st.sidebar.success(f"✅ AI disetel untuk {jenis_tanaman}")
elif jenis_tanaman == "Sayuran Daun (Bayam/Kangkung)":
    batas_tekstur = 4.0
    st.sidebar.success(f"✅ AI disetel untuk {jenis_tanaman}")
else:
    st.sidebar.info("⚙️ Mode Manual Aktif")
    batas_tekstur = st.sidebar.slider("Atur Sensitivitas Bercak (%)", 1.0, 20.0, 8.0)


# --- LAYOUT TABS UTAMA (UI BARU) ---
tab_ai, tab_bisnis, tab_rekomendasi = st.tabs(["📸 AI Diagnosa Daun", "💰 Kalkulator Agrobisnis", "🌱 Rekomendasi Padi"])

# --- TAB 1: AI DIAGNOSA DAUN ---
with tab_ai:
    st.header("📸 AI Cek Kesehatan Tanaman")
    uploaded_file = st.file_uploader("Upload foto daun...", type=["jpg", "jpeg", "png"])
    
    status_daun = "Belum Ada Data" 
    
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        img_array = np.array(image)
        gambar = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        hsv = cv2.cvtColor(gambar, cv2.COLOR_BGR2HSV)
        gambar_abu = cv2.cvtColor(gambar, cv2.COLOR_BGR2GRAY)
    
        _, binary_mask = cv2.threshold(gambar_abu, 240, 255, cv2.THRESH_BINARY_INV)
        luas_daun_asli = np.sum(binary_mask == 255)
    
        low_green = np.array([25, 20, 20])
        high_green = np.array([95, 255, 255])
        mask_hijau_mentah = cv2.inRange(hsv, low_green, high_green)
        mask_hijau_final = cv2.bitwise_and(mask_hijau_mentah, mask_hijau_mentah, mask=binary_mask)
        area_hijau = np.sum(mask_hijau_final == 255)
        persen_sehat = (area_hijau / luas_daun_asli) * 100 if luas_daun_asli > 0 else 0
    
        tepi = cv2.Canny(gambar_abu, 100, 200)
        tepi_daun = cv2.bitwise_and(tepi, tepi, mask=binary_mask)
        area_tekstur = np.sum(tepi_daun == 255)
        persen_tekstur = (area_tekstur / luas_daun_asli) * 100 if luas_daun_asli > 0 else 0
    
        col1, col2, col3 = st.columns(3)
        with col1:
            st.subheader("Foto Asli")
            st.image(image, use_container_width=True)
        with col2:
            st.subheader("Deteksi Hama")
            st.image(tepi_daun, caption=f"Kekasaran Tekstur: {persen_tekstur:.2f}%", use_container_width=True)
        with col3:
            st.subheader("Diagnosa AI")
            st.metric("Klorofil (Hijau)", f"{persen_sehat:.2f}%")
            if persen_sehat > 80:
                st.success("✅ Daun Sehat (Normal)")
                status_daun = "Sehat"
            else:
                if persen_tekstur > batas_tekstur:
                    st.error("🚨 Terindikasi Hama / Bercak Jamur")
                    status_daun = "Terserang Hama/Jamur"
                else:
                    st.warning("⚠️ Klorosis (Kurang Nutrisi/Air)")
                    status_daun = "Kurang Nutrisi"
    
        st.divider()
        st.subheader("🧠 Kesimpulan Pertanian Terpadu")
        if status_daun == "Terserang Hama/Jamur":
            st.error("🐛 **TINDAKAN DARURAT:** Segera pisahkan tanaman yang sakit. Semprotkan pestisida nabati.")
        elif status_daun == "Kurang Nutrisi" and status_color == "success":
            st.success("💡 **SOLUSI OTOMATIS:** Daun kurang nutrisi, namun amonia kolam tinggi. Air dialirkan sebagai pupuk cair!")
        elif status_daun == "Kurang Nutrisi" and status_color != "success":
            st.warning("⚠️ **BUTUH PERHATIAN:** Daun kurang nutrisi, namun air kolam belum siap pakai. Berikan pupuk manual.")
        elif status_daun == "Sehat":
            st.info("✅ Tanaman terpantau aman dari hama dan defisiensi nutrisi.")


# --- TAB 2: KALKULATOR AGROBISNIS ---
with tab_bisnis:
    st.header("💰 Kalkulator Estimasi Panen & Keuntungan")
    col_agro1, col_agro2 = st.columns(2)
    
    with col_agro1:
        luas_lahan = st.number_input("Luas Lahan Aktif (Meter Persegi)", min_value=1, value=24, step=1)
        harga_pasar = st.number_input("Harga Jual di Pasar (Rp / Kg)", min_value=500, value=35000, step=1000)
    
    with col_agro2:
        estimasi_yield = {
            "Cabai": 1.5,
            "Padi": 0.6,
            "Tomat": 3.0,
            "Sayuran Daun (Bayam/Kangkung)": 2.0,
            "Lainnya (Manual)": 1.0
        }
        yield_per_m2 = estimasi_yield.get(jenis_tanaman, 1.0)
        total_panen_kg = luas_lahan * yield_per_m2
        total_pendapatan = total_panen_kg * harga_pasar
        
        st.info(f"🌿 **Tanaman Terpilih:** {jenis_tanaman}")
        st.metric("Estimasi Total Panen", f"{total_panen_kg:.1f} Kg")
        st.metric("Potensi Pendapatan", f"Rp {total_pendapatan:,.0f}".replace(",", "."))


# --- TAB 3: REKOMENDASI PADI ---
with tab_rekomendasi:
    st.header("🌱 Rekomendasi Varietas Padi")
    st.markdown("Analisis varietas unggul yang adaptif untuk kondisi agroklimat persawahan irigasi dan rawa di wilayah OKU Timur, Martapura, dan sekitarnya:")
    
    with st.expander("🌾 1. Inpari 42 & Inpari 47 WBC (Sawah Irigasi)"):
        st.write("**✅ Keunggulan:**")
        st.write("- Sangat cocok untuk sawah irigasi teknis.")
        st.write("- **Inpari 42:** Potensi hasil sangat tinggi (bisa mencapai 8,5 ton/ha).")
        st.write("- **Inpari 47 WBC:** Tahan banting terhadap serangan hama Wereng Batang Coklat (WBC).")
        st.write("**❌ Kekurangan:**")
        st.write("- Membutuhkan suplai air dan pemupukan yang konsisten agar malai terisi penuh.")
        
    with st.expander("🌾 2. Padi Bio Patenggang (Pertanian Organik)"):
        st.write("**✅ Keunggulan:**")
        st.write("- Tahan terhadap penyakit Blas (jamur daun) yang sering menyerang saat curah hujan tinggi.")
        st.write("- Umur panen lebih pendek (genjah) dan sangat disukai petani lokal karena tahan hama secara alami (cocok untuk pertanian minim pestisida).")
        st.write("**❌ Kekurangan:**")
        st.write("- Potensi panen maksimal (sekitar 6,3 ton/ha) sedikit di bawah varietas Inpari terbaru.")
        
    with st.expander("🌾 3. Varietas Lokal Martapura (Padi Pasang Surut/Rawa)"):
        st.write("**✅ Keunggulan:**")
        st.write("- Sangat tangguh dan adaptif untuk lahan dengan ketersediaan air yang fluktuatif seperti sawah pasang surut.")
        st.write("- Bentuk beras ramping panjang dan warna kuning bersih, memiliki daya jual yang bagus di pasar lokal.")
        st.write("**❌ Kekurangan:**")
        st.write("- Malai padi tergolong mudah rontok saat dipanen dan agak rentan jika terkena cuaca ekstrem.")