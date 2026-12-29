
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
# HALAMAN LAIN
# ==========================================

else:
    st.title(menu)
    st.info("Halaman sedang dalam tahap pengembangan.")
