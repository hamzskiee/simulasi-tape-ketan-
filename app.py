import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# HALAMAN 
st.set_page_config(page_title="Simulasi Tape Ketan", layout="wide")
# set titik angka
def input_ribuan(label, default_value, key=None):
    input_str = st.sidebar.text_input(label, value=default_value, key=key)
    try:
        
        clean_str = input_str.replace('.', '').replace(',', '')
        return int(clean_str)
    except ValueError:
        st.sidebar.error(f"Input '{label}' harus berupa angka.")
        return int(default_value.replace('.', '').replace(',', ''))

# judul dan header
st.title("Rekonstruksi Sistem Dinamis Produksi Tape Ketan")
st.markdown("""
**Mata Kuliah:** Teknik Simulasi | **Jurnal Acuan:** Wijaya, Nur, & Mardatila (2024)
Aplikasi ini merekonstruksi **Stock & Flow Diagram**.

Gunakan **Slider Rentang Analisis** untuk memilih periode, dan **Target Profit** untuk evaluasi kinerja.
""")
st.divider()

# SIDEBAR
st.sidebar.header("Konfigurasi Model")

# BAHAN BAKU
st.sidebar.subheader("1. Bahan Baku (Stock)")
# Input Stok Awal (Default: 540)
stok_awal = input_ribuan("Stok Awal Beras Ketan (kg)", "540")
# Input Harga Beras (Default: 10.000)
harga_beras = input_ribuan("Harga Beras Ketan (Rp/kg)", "10.000")

# B. PRODUKSI
st.sidebar.subheader("2. Produksi & Penjualan")
# Input Konversi (Default: 45)
rasio_konversi = input_ribuan("Konversi (Bungkus Tape per kg)", "45")
# Input Harga Jual (Default: 1.000)
harga_jual = input_ribuan("Harga Jual Tape (Rp/bungkus)", "1.000")

# C. BIAYA
st.sidebar.subheader("3. Komponen Biaya Operasional")
st.sidebar.caption("Biaya selain beras ketan (Gaji, Transport, Alat, dll)")
# Input Biaya Ops (Default: 9.148.500)
biaya_ops_bulan_awal = input_ribuan("Total Biaya Ops (Bulan 0)", "9.148.500")

st.sidebar.divider()

# D. SKENARIO (FEEDBACK)
st.sidebar.subheader("4. Skenario Kebijakan")
target_kenaikan = st.sidebar.slider("Persen Investasi Bahan Baku (%)", 0.0, 10.0, 5.0, 0.5) / 100

# E. RENTANG WAKTU (RANGE SLIDER)
st.sidebar.subheader("5. Rentang Waktu Analisis")
rentang_waktu = st.sidebar.slider(
    "Pilih Rentang Bulan (Awal - Akhir)",
    min_value=0, 
    max_value=24, 
    value=(0, 10), 
    step=1,
    help="Geser tombol kiri dan kanan untuk memilih periode analisis."
)

# TARGET PROFIT
st.sidebar.markdown("---")
st.sidebar.subheader("6. Evaluasi Target")
# Input Target (Default: 15.000.000)
target_profit_user = input_ribuan("Target Untung Bulanan (Rp)", "15.000.000", key="target_input")


# FUNGSI SIMULASI
def jalankan_simulasi_detail():
    hasil = {
        'Bulan': [],
        'Stok_Ketan': [],
        'Produksi_Bks': [],
        'Biaya_Bahan_Baku': [],
        'Biaya_Operasional': [],
        'Total_Biaya': [],
        'Penerimaan': [],
        'Pendapatan': []
    }
    
    current_stok = stok_awal
    
    # Simulasi tetap jalan sampai 25 bulan a
    for t in range(25): 
        # A. ALIRAN FISIK
        produksi = current_stok * rasio_konversi
        
        # B. ALIRAN BIAYA
        cost_bahan = current_stok * harga_beras
        scale_factor = current_stok / stok_awal if stok_awal > 0 else 0
        cost_ops = biaya_ops_bulan_awal * scale_factor
        total_biaya = cost_bahan + cost_ops
        
        # C. ALIRAN KEUANGAN
        penerimaan = produksi * harga_jual
        pendapatan = penerimaan - total_biaya
        
        # Simpan Data
        hasil['Bulan'].append(t)
        hasil['Stok_Ketan'].append(round(current_stok))
        hasil['Produksi_Bks'].append(round(produksi))
        hasil['Biaya_Bahan_Baku'].append(round(cost_bahan))
        hasil['Biaya_Operasional'].append(round(cost_ops))
        hasil['Total_Biaya'].append(round(total_biaya))
        hasil['Penerimaan'].append(round(penerimaan))
        hasil['Pendapatan'].append(round(pendapatan))
        
        # D. FEEDBACK LOOP
        penambahan = current_stok * target_kenaikan
        current_stok += penambahan

    return pd.DataFrame(hasil)

# EKSEKUSI & FILTER DATA
df_full = jalankan_simulasi_detail()

# Filter Dataframe berdasarkan Slider Rentang
bulan_start, bulan_end = rentang_waktu
df_view = df_full[(df_full['Bulan'] >= bulan_start) & (df_full['Bulan'] <= bulan_end)]

# DASHBOARD 
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader(f"Grafik Periode Bulan {bulan_start} - {bulan_end}")
    
    fig, ax = plt.subplots(figsize=(10, 5))
    
    # Plot Data Utama
    ax.plot(df_view['Bulan'], df_view['Penerimaan'], label='Penerimaan', color='green', marker='o')
    ax.plot(df_view['Bulan'], df_view['Total_Biaya'], label='Total Biaya', color='red', linestyle='--')
    ax.plot(df_view['Bulan'], df_view['Pendapatan'], label='Pendapatan Bersih', color='blue', linewidth=3)
    
    # VISUALISASI TARGET KEUNTUNGAN (GARIS EMAS)
    ax.axhline(y=target_profit_user, color='gold', linestyle='-.', linewidth=2, label=f'Target (Rp {target_profit_user/1000000}jt)')
    
    # Area fill jika profit > target
    ax.fill_between(df_view['Bulan'], df_view['Pendapatan'], target_profit_user, 
                    where=(df_view['Pendapatan'] >= target_profit_user),
                    interpolate=True, color='blue', alpha=0.1)
    
    ax.set_title(f"Analisis Keuangan (Investasi {target_kenaikan*100}%)")
    ax.set_ylabel("Rupiah")
    ax.set_xlabel("Bulan")
    ax.set_xticks(range(bulan_start, bulan_end + 1)) 
    ax.legend()
    ax.grid(True, alpha=0.3)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: format(int(x), ',')))
    st.pyplot(fig)

with col2:
    if not df_view.empty:
        last = df_view.iloc[-1]
        
        # Hitung Gap/Selisih dari Target
        gap = last['Pendapatan'] - target_profit_user
        
        st.subheader(f"Status Akhir (Bulan {bulan_end})")
        
        st.metric("Stok Bahan Baku", f"{int(last['Stok_Ketan']):,} kg")
        st.metric("Produksi Tape", f"{int(last['Produksi_Bks']):,} bks")
        
        # METRIC DENGAN INDIKATOR TARGET
        st.metric(
            label="Pendapatan Bersih", 
            value=f"Rp {int(last['Pendapatan']):,}",
            delta=f"{int(gap):,} vs Target", 
            delta_color="normal" if gap >= 0 else "off" 
        )
        
        # LOGIKA STATUS TEXT 
        if gap >= 0:
            st.success(f"TARGET TERCAPAI\nMelampaui Target sebesar Rp {int(gap):,} di bulan ke-{bulan_end}.")
        else:
            st.error(f"BELUM TERCAPAI\nKurang Rp {int(abs(gap)):,} lagi.")
        
        with st.expander("Rincian Biaya", expanded=True):
            st.write(f"Bahan Baku: Rp {int(last['Biaya_Bahan_Baku']):,}")
            st.write(f"Operasional: Rp {int(last['Biaya_Operasional']):,}")
            st.write(f"Total Biaya: Rp {int(last['Total_Biaya']):,}")
    else:
        st.warning("Rentang waktu tidak valid.")

st.subheader("Data Tabel (Sesuai Rentang)")
st.dataframe(df_view, use_container_width=True)