import streamlit as st
import pandas as pd
import numpy as np

# Konfigurasi Halaman
st.set_page_config(page_title="SPK Solis Utama - TOPSIS", layout="wide")

st.title("🎶 Sistem Pendukung Keputusan Pemilihan Solis Utama")
st.write("Aplikasi SPK berbasis **Metode TOPSIS** untuk meranking kandidat penyanyi solo terbaik.")
st.markdown("---")

# 1. Inisialisasi Data Kriteria (Bobot dan Atribut)
kriteria_cols = ["C1 (Timbre)", "C2 (Proyeksi)", "C3 (Stage Presence)", "C4 (Pitch Inaccuracy)", "C5 (Stamina)"]
bobot = np.array([4, 5, 3, 5, 3])
atribut = ['benefit', 'benefit', 'benefit', 'cost', 'benefit']

# 2. Data Awal Kosong (Biar user input dari nol di UI)
data_awal = {
    "Nama Kandidat": [""],
    "C1 (Timbre)": [0],
    "C2 (Proyeksi)": [0],
    "C3 (Stage Presence)": [0],
    "C4 (Pitch Inaccuracy)": [0],
    "C5 (Stamina)": [0]
}

df = pd.DataFrame(data_awal)

st.subheader("📋 Input Matriks Penilaian Kandidat")
st.info("💡 **Cara pakai:** Ketik nama dan nilai (1-5) langsung di dalam tabel. Klik ikon **'+'** di bawah tabel untuk menambah baris peserta audisi baru.")

# Menampilkan tabel interaktif
df_edit = st.data_editor(df, num_rows="dynamic", use_container_width=True)

if st.button("🚀 Hitung Peringkat (TOPSIS)", type="primary"):
    
    # Validasi error: mencegah hitung kalau tabel kosong atau nilainya 0 semua
    if df_edit["Nama Kandidat"].eq("").all() or (df_edit.iloc[:, 1:] == 0).all().all():
        st.warning("⚠️ Masukkan minimal 1 nama kandidat dan nilainya (jangan 0 semua) sebelum menghitung!")
    else:
        with st.spinner("Menghitung peringkat..."):
            # Mengambil nilai angka dari dataframe
            X = df_edit.iloc[:, 1:].values.astype(float)
            nama_kandidat = df_edit['Nama Kandidat'].values
            
            # Langkah 1: Normalisasi Matriks (R)
            pembagi = np.sqrt(np.sum(X**2, axis=0))
            pembagi[pembagi == 0] = 1 # Mencegah error division by zero jika ada kolom bernilai 0
            R = X / pembagi
            
            # Langkah 2: Normalisasi Terbobot (V)
            V = R * bobot
            
            # Langkah 3: Menentukan Solusi Ideal Positif (A+) & Negatif (A-)
            A_plus = np.zeros(5)
            A_min = np.zeros(5)
            
            for j in range(5):
                if atribut[j] == 'benefit':
                    A_plus[j] = np.max(V[:, j])
                    A_min[j] = np.min(V[:, j])
                else: # cost
                    A_plus[j] = np.min(V[:, j])
                    A_max = np.max(V[:, j]) # Untuk keperluan display jika dibutuhkan
                    A_min[j] = np.max(V[:, j])
                    
            # Langkah 4: Menghitung Jarak Euclidean (D+ dan D-)
            D_plus = np.sqrt(np.sum((V - A_plus)**2, axis=1))
            D_min = np.sqrt(np.sum((V - A_min)**2, axis=1))
            
            # Langkah 5: Menghitung Nilai Preferensi (V)
            total_D = D_min + D_plus
            total_D[total_D == 0] = 1 # Mencegah error division by zero
            V_pref = D_min / total_D
            
            # Menggabungkan hasil ke DataFrame Utama
            df_hasil = df_edit[['Nama Kandidat']].copy()
            df_hasil['Nilai Preferensi'] = V_pref
            
            # Membersihkan baris kosong (jika user tidak mengisi nama tapi kepencet enter)
            df_hasil = df_hasil[df_hasil['Nama Kandidat'].str.strip() != ""]
            
            # Mengurutkan dari nilai tertinggi ke terendah
            df_hasil = df_hasil.sort_values(by='Nilai Preferensi', ascending=False).reset_index(drop=True)
            df_hasil.index += 1 # Biar rankingnya mulai dari 1
            
            st.markdown("---")
            st.subheader("🏆 Hasil Akhir Perankingan Solis")
            
            # Highlight baris pemenang
            st.dataframe(df_hasil.style.highlight_max(subset=['Nilai Preferensi'], color='#1f77b4'), use_container_width=True)
            
            if not df_hasil.empty:
                pemenang = df_hasil.iloc[0]['Nama Kandidat']
                skor_pemenang = df_hasil.iloc[0]['Nilai Preferensi']
                st.success(f"🎉 **KESIMPULAN:** Berdasarkan algoritma TOPSIS, kandidat paling ideal untuk posisi Solis Utama adalah **{pemenang}** dengan nilai preferensi sebesar **{skor_pemenang:.4f}**.")
            
            # =========================================================================
            # BAGIAN PENJELASAN MATEMATIS (TERSEMBUNYI, HARUS DIKLIK BARU MUNCUL)
            # =========================================================================
            st.markdown("---")
            st.subheader("🔍 Logika & Detail Perhitungan Matematis (TOPSIS)")
            st.caption("Klik masing-masing bagian di bawah ini untuk melihat proses kalkulasi.")
            
            # 1. Expand Matriks Ternormalisasi (R)
            with st.expander("▶️ Langkah 1: Matriks Keputusan Ternormalisasi (R)"):
                st.write("Mengubah nilai mentah menjadi nilai desimal yang ternormalisasi (dibagi dengan akar jumlah kuadrat kriteria).")
                df_R = pd.DataFrame(R, columns=kriteria_cols)
                df_R.insert(0, "Nama Kandidat", nama_kandidat)
                st.dataframe(df_R, use_container_width=True)
                
            # 2. Expand Matriks Terbobot (V)
            with st.expander("▶️ Langkah 2: Matriks Ternormalisasi Terbobot (V)"):
                st.write("Mengalikan setiap nilai pada Matriks R dengan bobot kriteria masing-masing (C1=4, C2=5, C3=3, C4=5, C5=3).")
                df_V = pd.DataFrame(V, columns=kriteria_cols)
                df_V.insert(0, "Nama Kandidat", nama_kandidat)
                st.dataframe(df_V, use_container_width=True)
                
            # 3. Expand Solusi Ideal Positif & Negatif
            with st.expander("▶️ Langkah 3: Menentukan Solusi Ideal Positif (A+) & Negatif (A-)"):
                st.write("Mencari nilai terbaik (A+) dan terburuk (A-) untuk setiap kriteria berdasarkan atribut Benefit (MAX) atau Cost (MIN).")
                df_A = pd.DataFrame([A_plus, A_min], columns=kriteria_cols, index=["Matriks A+ (Ideal Positif)", "Matriks A- (Ideal Negatif)"])
                st.dataframe(df_A, use_container_width=True)
                
            # 4. Expand Jarak Solusi Ideal (D+ & D-)
            with st.expander("▶️ Langkah 4: Menghitung Jarak Solusi Ideal (D+ & D-)"):
                st.write("Menghitung seberapa dekat posisi nilai kandidat dengan solusi ideal positif ($D^+$) dan seberapa jauh dari solusi ideal negatif ($D^-$).")
                df_D = pd.DataFrame({
                    "Nama Kandidat": nama_kandidat,
                    "D+ (Jarak ke Ideal Positif)": D_plus,
                    "D- (Jarak ke Ideal Negatif)": D_min
                })
                st.dataframe(df_D, use_container_width=True)