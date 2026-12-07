import streamlit as st
import pandas as pd
from datetime import date

st.set_page_config(
    page_title="Palio 1.0 • Gestão iFood",
    page_icon="🚘",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Design System Executivo (CSS Profissional)
st.markdown("""
<style>
    @import url('https://googleapis.com');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Remove excesso de margem superior do Streamlit */
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    /* Cabeçalho Executivo */
    .pro-header {
        background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-left: 5px solid #10B981;
        border-radius: 16px;
        padding: 20px 22px;
        margin-bottom: 20px;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.4);
    }
    .pro-badge {
        display: inline-block;
        background: rgba(16, 185, 129, 0.15);
        color: #34D399;
        font-size: 0.72rem;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 20px;
        letter-spacing: 0.6px;
        text-transform: uppercase;
        margin-bottom: 8px;
    }
    .pro-header h1 {
        margin: 0;
        font-size: 1.45rem;
        font-weight: 800;
        color: #F8FAFC;
        letter-spacing: -0.5px;
    }
    .pro-header p {
        margin: 4px 0 0 0;
        font-size: 0.85rem;
        color: #94A3B8;
    }

    /* Cartão Destaque Principal (Lucro Líquido) */
    .hero-card {
        background: linear-gradient(145deg, rgba(16, 185, 129, 0.14) 0%, rgba(6, 78, 59, 0.25) 100%);
        border: 1px solid rgba(16, 185, 129, 0.35);
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 14px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .hero-label {
        font-size: 0.8rem;
        font-weight: 600;
        color: #A7F3D0;
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }
    .hero-value {
        font-size: 2rem;
        font-weight: 800;
        color: #34D399;
        margin-top: 2px;
        letter-spacing: -0.8px;
    }
    .hero-sub {
        font-size: 0.78rem;
        color: #6EE7B7;
        margin-top: 4px;
    }

    /* Grid de Mini Cartões */
    .kpi-card {
        background: #111827;
        border: 1px solid rgba(255, 255, 255, 0.07);
        border-radius: 14px;
        padding: 14px 16px;
        margin-bottom: 10px;
    }
    .kpi-top {
        display: flex;
        align-items: center;
        gap: 6px;
        font-size: 0.75rem;
        font-weight: 600;
        color: #9CA3AF;
        text-transform: uppercase;
        letter-spacing: 0.4px;
    }
    .kpi-num {
        font-size: 1.25rem;
        font-weight: 700;
        margin-top: 6px;
    }
    .c-blue { color: #60A5FA; }
    .c-red { color: #F87171; }
    .c-amber { color: #FBBF24; }

    /* Barra de Meta Customizada */
    .meta-box {
        background: #111827;
        border: 1px solid rgba(255, 255, 255, 0.07);
        border-radius: 14px;
        padding: 16px;
        margin: 14px 0 18px 0;
    }
    .meta-row {
        display: flex;
        justify-content: space-between;
        font-size: 0.85rem;
        font-weight: 600;
        color: #E5E7EB;
        margin-bottom: 8px;
    }
    .progress-bg {
        background: #1F2937;
        border-radius: 999px;
        height: 10px;
        width: 100%;
        overflow: hidden;
    }
    .progress-fill {
        background: linear-gradient(90deg, #10B981 0%, #34D399 100%);
        height: 100%;
        border-radius: 999px;
    }

    /* Botão Salvar */
    div.stFormSubmitButton > button {
        background: linear-gradient(135deg, #10B981 0%, #059669 100%) !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.65rem 1.2rem !important;
        font-size: 0.95rem !important;
        box-shadow: 0 4px 14px rgba(16, 185, 129, 0.35) !important;
    }
</style>
""", unsafe_allow_html=True)

# Conexão com a Planilha Google Sheets
ID_PLANILHA = "11tpOdOMD1_nlRO4pwbFrVfoseujj71Ek2kwH45MJui0"
URL_LEITURA = f"https://google.com{ID_PLANILHA}/export?format=csv"

# Parâmetros iniciais
defaults = {
    "preco_gas": 6.40,
    "consumo": 11.0,
    "manut_km": 0.15,
    "ganho_km": 1.98,
    "meta_mensal": 1000.00
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

if "dados" not in st.session_state:
    try:
        st.session_state.dados = pd.read_csv(URL_LEITURA)
    except Exception:
        st.session_state.dados = pd.DataFrame(
            columns=["Data", "Bruto", "KM", "Gasolina", "Oficina", "Lucro_Real", "Sobra_Bolso"]
        )

# Cabeçalho Profissional
st.markdown("""
<div class="pro-header">
    <span class="pro-badge">● Nova Iguaçu • Fins de Semana</span>
    <h1>Gestão de Ganhos • Palio 1.0</h1>
    <p>Controle financeiro inteligente com cálculo automático de combustível e manutenção</p>
</div>
""", unsafe_allow_html=True)

tab_dash, tab_hist, tab_cfg = st.tabs(["📊 Resumo & Lançar", "📋 Histórico", "⚙️ Parâmetros"])

with tab_cfg:
    st.markdown("##### Configuração do Veículo e Metas")
    st.session_state.meta_mensal = st.number_input("Meta Líquida Mensal (R$)", value=st.session_state.meta_mensal, step=100.0)
    col_a, col_b = st.columns(2)
    with col_a:
        st.session_state.preco_gas = st.number_input("Gasolina (R$/L)", value=st.session_state.preco_gas, step=0.05)
        st.session_state.manut_km = st.number_input("Manutenção (R$/km)", value=st.session_state.manut_km, step=0.01)
    with col_b:
        st.session_state.consumo = st.number_input("Consumo (km/L)", value=st.session_state.consumo, step=0.5)
        st.session_state.ganho_km = st.number_input("Média Bruta (R$/km)", value=st.session_state.ganho_km, step=0.05)

with tab_dash:
    with st.form("novo_dia", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            data_trab = st.date_input("Data do Turno", value=date.today(), format="DD/MM/YYYY")
        with c2:
            bruto = st.number_input("Valor Bruto no App (R$)", min_value=0.0, step=5.0, format="%.2f")
        submitted = st.form_submit_button("Registrar Turno", use_container_width=True)

    if submitted and bruto > 0:
        km_est = round(bruto / st.session_state.ganho_km, 1)
        gas = round(km_est * (st.session_state.preco_gas / st.session_state.consumo), 2)
        manut = round(km_est * st.session_state.manut_km, 2)
        liq = round(bruto - gas - manut, 2)
        bolso = round(bruto - gas, 2)

        novo = pd.DataFrame([{
            "Data": data_trab.strftime("%d/%m/%Y"),
            "Bruto": bruto,
            "KM": km_est,
            "Gasolina": gas,
            "Oficina": manut,
            "Lucro_Real": liq,
            "Sobra_Bolso": bolso
        }])
        st.session_state.dados = pd.concat([st.session_state.dados, novo], ignore_index=True)
        st.toast(f"Turno salvo! Lucro real: R$ {liq:.2f}", icon="✅")

    df = st.session_state.dados

    if not df.empty:
        tot_bruto = float(df["Bruto"].sum())
        tot_gas = float(df["Gasolina"].sum())
        tot_manut = float(df["Oficina"].sum())
        tot_liq = float(df["Lucro_Real"].sum())
        tot_km = float(df["KM"].sum())
        meta = st.session_state.meta_mensal
        pct = min((tot_liq / meta) * 100, 100.0) if meta > 0 else 0.0
        falta = max(meta - tot_liq, 0.0)

        # Cartão Principal (Lucro Líquido Real)
        st.markdown(f"""
        <div class="hero-card">
            <div>
                <div class="hero-label">Lucro Líquido Real</div>
                <div class="hero-value">R$ {tot_liq:,.2f}</div>
                <div class="hero-sub">Distância estimada: {tot_km:.1f} km rodados</div>
            </div>
            <div style="font-size: 2.2rem;">💵</div>
        </div>
        """, unsafe_allow_html=True)

        # 3 Cartões Secundários
        k1, k2, k3 = st.columns(3)
        with k1:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-top">📱 Bruto App</div>
                <div class="kpi-num c-blue">R$ {tot_bruto:,.2f}</div>
            </div>
            """, unsafe_allow_html=True)
        with k2:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-top">⛽ Gasolina</div>
                <div class="kpi-num c-red">R$ {tot_gas:,.2f}</div>
            </div>
            """, unsafe_allow_html=True)
        with k3:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-top">🔧 Oficina</div>
                <div class="kpi-num c-amber">R$ {tot_manut:,.2f}</div>
            </div>
            """, unsafe_allow_html=True)

        # Barra de Progresso Estilizada
        st.markdown(f"""
        <div class="meta-box">
            <div class="meta-row">
                <span>🎯 Meta Mensal (R$ {meta:,.2f})</span>
                <span style="color: #34D399;">{pct:.1f}% • Faltam R$ {falta:,.2f}</span>
            </div>
            <div class="progress-bg">
                <div class="progress-fill" style="width: {pct}%;"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("##### 📈 Desempenho Diário (Lucro Líquido)")
        st.bar_chart(df.set_index("Data")["Lucro_Real"], color="#10B981", height=220)
    else:
        st.info("Insira o dia e o valor bruto acima para visualizar o painel financeiro.")

with tab_hist:
    if not st.session_state.dados.empty:
        st.markdown("##### Registros Lançados")
        st.dataframe(st.session_state.dados, use_container_width=True, hide_index=True)
    else:
