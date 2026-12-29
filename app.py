
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ==========================================
# KONFIGURASI HALAMAN
# ==========================================

st.set_page_config(
    page_title="IRPD Dashboard",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

[data-testid="stSidebar"] {
    background-color: #ECFDF5;
}

[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #E2E8F0;
    padding: 20px;
    border-radius: 14px;
    box-shadow: 0 3px 8px rgba(0,0,0,0.04);
}

[data-testid="stMetricValue"] {
    color: #059669;
    font-size: 26px;
    font-weight: 700;
}

[data-testid="stPlotlyChart"] {
    background-color: white;
    border-radius: 15px;
    padding: 12px;
}

h1, h2, h3 {
    color: #0F172A;
}


/* Kontras sidebar pada tema terang maupun gelap */
[data-testid="stSidebar"] :is(h2,p,small,label,span,[data-testid="stCaptionContainer"]) {
    color: #10382F !important;
}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    font-size: 0.94rem !important;
    color: #31594F !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 6px 8px;
    border-radius: 8px;
}
[data-testid="stSidebar"] [role="radiogroup"] label p {
    font-size: 1rem !important;
    font-weight: 500;
    line-height: 1.45;
    white-space: normal;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: #C3F2DC;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {
    color: #064733 !important;
    font-weight: 700;
}
[data-testid="stMetric"] :is(label, label p) {color:#243D38 !important;}
[data-testid="stMetricValue"] {color:#047857 !important;}
@media print {
    [data-testid="stSidebar"] {print-color-adjust:exact; -webkit-print-color-adjust:exact;}
    [data-testid="stMetric"] {padding:6px !important;box-shadow:none;}
    [data-testid="stMetricValue"] {font-size:16px !important;}
    [data-testid="stMetric"] label p {font-size:12px !important;}
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# LOAD DATA
# ==========================================

DATA_PATH = Path(__file__).parent / "data"

@st.cache_data
def load_data(nama, modified_time):
    return pd.read_parquet(
        DATA_PATH / f"{nama}.parquet"
    )

def get_data(nama):
    path = DATA_PATH / f"{nama}.parquet"
    return load_data(nama, path.stat().st_mtime_ns)

harian = get_data("harian")
bulanan = get_data("bulanan")
produk = get_data("produk")
kategori = get_data("kategori")
stok = get_data("stok")
penjualan_stok = get_data("penjualan_stok")
prediksi = get_data("prediksi")

# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("## 💊 IRPD")

    st.caption("Indonesian Retail Pharmacy")

    st.divider()

    menu = st.radio(
        "MENU UTAMA",
        [
            "Overview",
            "Sales Analytics",
            "Inventory Analytics",
            "Predictive Analytics",
            "Big Data Monitoring"
        ]
    )

    st.divider()

    st.caption("Tugas Besar Big Data")
    st.caption("Telkom University Purwokerto")
    st.caption("2026/2027")

# ==========================================
# FORMAT RUPIAH
# ==========================================

def rupiah(nilai):
    return "Rp " + f"{nilai:,.0f}".replace(",", ".")

def rupiah_ringkas(nilai):

    if nilai >= 1_000_000_000:
        return f"Rp {nilai/1_000_000_000:.2f} M".replace(".", ",")

    if nilai >= 1_000_000:
        return f"Rp {nilai/1_000_000:.2f} Jt".replace(".", ",")

    return rupiah(nilai)

# ==========================================
# HALAMAN OVERVIEW
# ==========================================

if menu == "Overview":

    st.title("Dashboard Overview")

    st.caption(
        "Ringkasan performa penjualan dan persediaan apotek"
    )

    st.divider()

    # Filter tahun
    col_filter, col_space = st.columns([1, 3])

    with col_filter:

        tahun = st.selectbox(
            "Filter Tahun",
            ["Semua Tahun"] +
            sorted(harian["full_date"].dt.year.unique())
        )

    # Filter data
    if tahun == "Semua Tahun":

        data_harian = harian.copy()
        data_bulanan = bulanan.copy()
        data_produk = penjualan_stok.copy()

    else:

        data_harian = harian[
            harian["full_date"].dt.year == tahun
        ]

        data_bulanan = bulanan[
            bulanan["year"] == tahun
        ]

        data_produk = penjualan_stok[
            penjualan_stok["year"] == tahun
        ]

    # ======================================
    # KPI CARDS
    # ======================================

    total_sales = data_harian["nilai"].sum()

    avg_sales = data_harian["nilai"].mean()

    total_produk = data_produk["drug_key"].nunique()

    total_hari = data_harian["nilai"].count()

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Total Pendapatan",
            rupiah_ringkas(total_sales),
            help=rupiah(total_sales)
        )

    with col2:
        st.metric(
            "Rata-rata Harian",
            rupiah_ringkas(avg_sales)
        )

    with col3:
        st.metric(
            "Jumlah Produk",
            f"{total_produk:,}".replace(",", ".")
        )

    with col4:
        st.metric(
            "Hari dengan Data",
            f"{total_hari:,}".replace(",", ".")
        )

    st.write("")

    # ======================================
    # GRAFIK PENJUALAN BULANAN
    # ======================================

    st.subheader("Tren Pendapatan Bulanan")

    data_bulanan = data_bulanan.sort_values("periode")

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=data_bulanan["periode"],
            y=data_bulanan["total_sales"],
            mode="lines+markers",
            fill="tozeroy",
            fillcolor="rgba(5,150,105,0.10)",
            line=dict(
                color="#059669",
                width=3
            ),
            marker=dict(size=7),
            name="Pendapatan",
            hovertemplate=(
                "%{x|%B %Y}<br>"
                "Rp %{y:,.0f}<extra></extra>"
            )
        )
    )

    fig.update_layout(
        height=350,
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(l=20, r=20, t=20, b=20),
        xaxis_title=None,
        yaxis_title="Pendapatan (Rp)",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    # ======================================
    # KATEGORI DAN PRODUK
    # ======================================

    st.subheader("Performa Produk dan Kategori")

    st.caption(
        "Data seluruh periode 2023–2025. "
        "Filter tahun tidak diterapkan pada bagian ini."
    )

    col_left, col_right = st.columns([1, 1.4])

    with col_left:

        st.markdown("#### Kontribusi Kategori")

        fig_pie = px.pie(
            kategori,
            names="Kategori Produk",
            values="Total Penjualan",
            hole=0.60,
            color_discrete_sequence=[
                "#059669",
                "#14B8A6",
                "#34D399",
                "#0F766E",
                "#6EE7B7",
                "#0284C7",
                "#94A3B8",
                "#FBBF24"
            ]
        )

        fig_pie.update_layout(
            height=400,
            margin=dict(l=10, r=10, t=20, b=20),
            legend=dict(
                orientation="h",
                y=-0.15
            )
        )

        st.plotly_chart(
            fig_pie,
            width="stretch"
        )

    with col_right:

        st.markdown("#### Top 10 Produk Berdasarkan Pendapatan")

        top_produk = produk.nsmallest(
            10,
            "Peringkat Nilai"
        ).sort_values("Total Penjualan")

        fig_bar = px.bar(
            top_produk,
            x="Total Penjualan",
            y="Nama Produk",
            orientation="h",
            color_discrete_sequence=["#059669"]
        )

        fig_bar.update_layout(
            height=400,
            plot_bgcolor="white",
            xaxis_title="Pendapatan (Rp)",
            yaxis_title=None,
            margin=dict(l=10, r=10, t=20, b=20)
        )

        st.plotly_chart(
            fig_bar,
            width="stretch"
        )

    # ======================================
    # DETAIL DATA
    # ======================================

    with st.expander("Lihat Detail Penjualan Bulanan"):

        st.dataframe(
            data_bulanan,
            width="stretch",
            hide_index=True
        )

        st.download_button(
            label="Download CSV",
            data=data_bulanan.to_csv(
                index=False
            ).encode("utf-8"),
            file_name="penjualan_bulanan.csv",
            mime="text/csv"
        )

# ==========================================
# Komponen analitik
colors = ["#059669", "#3165A5", "#E48B3B"]

def plot(fig):
    volume = [trace.name for trace in fig.data] == ["Sumber", "Bronze"]
    fig.update_layout(height=375, margin=dict(l=12,r=18,t=35,b=15),
                      legend=dict(orientation="h", y=1.04, x=0, title_text=""),
                      hovermode="closest")
    if volume:
        fig.update_layout(height=425, margin=dict(t=85),
                          legend=dict(x=0.5, xanchor="center", y=1.06,
                                      yanchor="bottom", bgcolor="rgba(0,0,0,0)"))
    st.plotly_chart(fig, width="stretch")

def cards(*pairs):
    for col, (label, value) in zip(st.columns(len(pairs)), pairs):
        col.metric(label, value)

def detail(df, name):
    with st.expander("Lihat data • " + name):
        st.dataframe(df, hide_index=True, width="stretch")
        st.download_button("Unduh CSV", df.to_csv(index=False).encode("utf-8-sig"),
                           name + ".csv", "text/csv", key=name)

def number(v):
    return "—" if pd.isna(v) else f"{v:,.0f}".replace(",", ".")

def choose_year(df):
    year = st.selectbox("Tahun", ["Semua tahun"] + sorted(df.year.unique()))
    return df if isinstance(year, str) else df[df.year == year]

if menu == "Sales Analytics":
    st.title(menu)
    st.caption("Pendapatan harian dan pola penjualan menurut hari dalam seminggu")
    h = harian.sort_values("full_date").copy()
    h["year"] = h.full_date.dt.year
    h = choose_year(h)
    valid = h.dropna(subset=["nilai"])
    peak = valid.loc[valid.nilai.idxmax()]
    cards(("Pendapatan", rupiah_ringkas(valid.nilai.sum())),
          ("Tertinggi per hari", rupiah_ringkas(peak.nilai)),
          ("Tanggal puncak", peak.full_date.strftime("%d/%m/%Y")))
    st.subheader("Pendapatan harian")
    y = ["nilai"]
    if st.checkbox("Tampilkan rata-rata 7 hari", True):
        y.append("rerata_7")
    plot(px.line(h.rename(columns={"nilai":"Harian","rerata_7":"Rerata 7 hari"}),
                 x="full_date", y=["Harian","Rerata 7 hari"][:len(y)],
                 labels={"value":"Rupiah","full_date":""},color_discrete_sequence=colors))
    st.caption(f"{h.nilai.isna().sum()} hari tanpa nilai penjualan dikeluarkan dari perhitungan rata-rata.")
    st.subheader("Rata-rata pendapatan per hari")
    weekdays = valid.groupby(valid.full_date.dt.dayofweek).nilai.mean().reindex(range(7))
    weekdays.index = "Senin Selasa Rabu Kamis Jumat Sabtu Minggu".split()
    plot(px.bar(x=weekdays.index.tolist(),y=weekdays.values,
                labels={"x":"","y":"Rupiah"},color_discrete_sequence=colors))
    detail(h, "Penjualan harian")
    st.subheader("Produk unggulan dan kategori • seluruh periode")
    rank = st.radio("Urutkan berdasarkan", ["Total Penjualan","Hari Terjual"],horizontal=True)
    st.dataframe(produk.sort_values(rank,ascending=False),hide_index=True,width="stretch")
    detail(kategori,"Kategori")

elif menu == "Inventory Analytics":
    st.title(menu)
    st.caption("Pilih satu satuan agar jumlah masuk dan keluar dapat dibandingkan.")
    unit = st.selectbox("Satuan", stok.unit_name.value_counts().index.tolist())
    s = choose_year(stok[stok.unit_name == unit]).sort_values("periode")
    p = penjualan_stok
    p = p[(p.unit_name == unit) & p.year.isin(s.year.unique())].copy()
    p["label"] = p.drug_name.fillna("Tanpa nama").astype(str)+" • "+p.drug_code.astype(str)
    pick = st.selectbox("Cari nama atau kode produk", ["Semua produk"]+sorted(p.label.unique()))
    d = s if pick=="Semua produk" else p[p.label==pick].sort_values("periode")
    a,b = [d[k].sum(min_count=1) for k in ("masuk","keluar")]
    cards(("Masuk",number(a)),("Keluar",number(b)),("Selisih arus",number(a-b)))
    st.subheader("Pergerakan bulanan • "+str(unit))
    cols = ["masuk","keluar"] + (["terjual"] if "terjual" in d else [])
    plot(px.bar(d,x="periode",y=cols,barmode="group",color_discrete_sequence=colors,
                labels={"periode":"","value":str(unit)}))
    st.caption("Selisih arus bukan saldo akhir. Nilai kosong berarti data tidak tersedia. Penjualan dapat tercakup dalam stok keluar sehingga keduanya tidak dijumlahkan.")
    detail(d,"Pergerakan stok")

elif menu == "Predictive Analytics":
    st.title(menu)
    score = get_data("testing").iloc[0]
    st.caption("Prediksi penjualan per kombinasi produk dan satuan untuk "+
               pd.to_datetime(prediksi.prediction_date).min().strftime("%d/%m/%Y"))
    cards(("Model uji",score.Model),("Kombinasi",number(len(prediksi))),
          ("MAE uji",f"{score.MAE:.3f}"),("RMSE uji",f"{score.RMSE:.3f}"))
    unit = st.selectbox("Satuan",prediksi.unit_name.value_counts().index.tolist())
    query = st.text_input("Cari nama atau kode produk").strip()
    d = prediksi[prediksi.unit_name==unit].copy()
    d["Produk"] = d.drug_name.astype(str)+" • "+d.drug_code.astype(str)
    d = d[d.Produk.str.contains(query,regex=False,case=False)].sort_values("prediction",ascending=False)
    if d.empty:
        st.info("Produk tidak ditemukan dalam satuan ini. Coba ganti satuan atau kata pencarian.")
    else:
        st.subheader("Prediksi tertinggi • "+str(unit))
        plot(px.bar(d.head(10).iloc[::-1],x="prediction",y="Produk",orientation="h",
                    labels={"prediction":"Perkiraan jumlah","Produk":""},color_discrete_sequence=colors))
        st.caption(f"{len(d)} hasil. Nilai desimal adalah estimasi model.")
        detail(d,"Prediksi terfilter")
    st.subheader("Perbandingan model pada data validasi")
    metric = st.radio("Metrik galat",["MAE","RMSE","MAE_positif"],horizontal=True)
    v = get_data("validasi").sort_values(metric)
    plot(px.bar(v,x="Model",y=metric,color_discrete_sequence=colors))
    st.caption("Semakin kecil galat, semakin baik. Hasil pengujian akhir tersedia untuk model Linear.")
    for name in ["testing","per_satuan","split","cakupan"]:
        detail(get_data(name),name)

elif menu == "Big Data Monitoring":
    st.title(menu)
    st.caption("Ringkasan log ingestion yang tersimpan di GitHub. Data diperbarui saat file Parquet diganti.")
    vol = get_data("volume")
    vel = get_data("velocity").sort_values("batch_id")
    log = get_data("ingestion")
    mb = vol.ukuran_file_sumber_mb.sum()
    bronze = vol.ukuran_bronze_mb.sum()
    cards(("Baris sumber",number(vol.jumlah_baris.sum())),("Sumber",f"{mb:.2f} MB"),
          ("Bronze",f"{bronze:.2f} MB"),("Penghematan",f"{100*(1-bronze/mb):.1f}%"))
    st.subheader("Volume • ukuran penyimpanan")
    plot(px.bar(vol.rename(columns={"ukuran_file_sumber_mb":"Sumber","ukuran_bronze_mb":"Bronze"}),
                x="dataset",y=["Sumber","Bronze"],barmode="group",color_discrete_sequence=colors,
                labels={"value":"MB","dataset":""}))
    detail(vol,"Volume")
    st.subheader("Velocity • simulasi streaming")
    speed = vel.jumlah_baris.sum()*1000/vel.durasi_ms.sum()
    cards(("Batch",len(vel)),("Baris diproses",number(vel.jumlah_baris.sum())),
          ("Baris/detik",number(speed)))
    field = st.radio("Tampilkan",["baris_diproses_per_detik","durasi_ms","jumlah_baris"],horizontal=True)
    plot(px.line(vel,x="batch_id",y=field,markers=True,color_discrete_sequence=colors))
    detail(vel,"Velocity")
    st.subheader("Pemeriksaan jumlah baris sumber dan Bronze")
    if len(log) and log.baris_sumber.eq(log.baris_bronze).all():
        st.success(f"Jumlah baris cocok untuk {len(log)} dataset pada log ingestion.")
    else:
        st.warning("Periksa selisih jumlah baris atau log yang kosong.")
    st.dataframe(log,hide_index=True,width="stretch")
