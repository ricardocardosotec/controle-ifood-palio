import streamlit as st
import pandas as pd
from datetime import date

# Configuração da página
st.set_page_config(
    page_title="Palio 1.0 • Controle iFood",
    page_icon="🚗",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Estilo visual moderno (CSS customizado)
st.markdown("""
<style>
    /* Fundo e fontes */
    .stApp {
        background-color: #0E1117;
        color: #FAFAFA;
    }
    /* Banner superior */
    .header-banner {
        background: linear-gradient(135deg, #EA1D2C 0%, #9E0B16 100%);
        padding: 20px;
        border-radius: 14px;
        color: white;
        margin-bottom: 20px;
        box-shadow: 0 4px 15px rgba(234, 29, 44, 0.3);
    }
    .header-banner h2 {
        margin: 0;
        font-size: 1.5rem;
        font-weight: 700;
    }
    .header-banner p {
        margin: 4px 0 0 0;
        font-size: 0.9rem;
        opacity: 0.9;
    }
    /* Cartões de métricas */
    .metric-card {
        background-color: #1A1D24;
        border: 1px solid #2D3139;
        border-radius: 12px;
        padding: 15px;
        text-align: center;
        margin-bottom: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.2);
    }
    .metric-title {
        font-size: 0.8rem;
        color: #9BA1A6;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 4px;
    }
    .metric-value {
        font-size: 1.4rem;
        font-weight: 700;
    }
    .val-green { color: #00E676; }
    .val-blue { color: #40C4FF; }
    .val-red { color: #FF5252; }
    .val-orange { color: #FFAB40; }

    /* Botão principal */
    div.stButton > button {
        background: linear-gradient(90deg, #00C853 0%, #009624 100%);
        color: white;
        font-weight: bold;
        border: none;
        border-radius: 10px;
        padding: 0.6rem 1rem;
        font-size: 1rem;
        transition: all 0.2s ease;
    }
    div.stButton > button:hover {
        transform: scale(1.01);
        box-shadow: 0 4px 12px rgba(0, 200, 83, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# ID da sua planilha do Google Sheets
ID_PLANILHA = "11tpOdOMD1_nlRO4pwbFrVfoseujj71Ek2kwH45MJui0"
URL_LEITURA = f"https://google.com{ID_PLANILHA}/export?format=csv"

# Inicializa estados e parâmetros
if "preco_gas" not in st.session_state:
    st.session_state.preco_gas = 6.40
if "consumo" not in st.session_state:
    st.session_state.consumo = 11.0
if "manut_km" not in st.session_state:
    st.session_state.manut_km = 0.15
if "ganho_km" not in st.session_state:
    st.session_state.ganho_km = 1.98
if "meta_mensal" not in st.session_state:
    st.session_state.meta_mensal = 1000.00

if "dados" not in st.session_state:
    try:
        st.session_state.dados = pd.read_csv(URL_LEITURA)
    except Exception:
        st.session_state.dados = pd.DataFrame(
            columns=["Data", "Bruto", "KM", "Gasolina", "Oficina", "Lucro_Real", "Sobra_Bolso"]
        )

# Cabeçalho estilizado
st.markdown("""
<div class="header-banner">
    <h2>🚗 Controle iFood • Palio Fire 1.0</h2>
    <p>Operação Nova Iguaçu • Fins de Semana</p>
</div>
""", unsafe_allow_html=True)

# Abas de navegação
aba_principal, aba_config = st.tabs(["📊 Painel & Lançamentos", "⚙️ Ajustes do Carro"])

with aba_config:
    st.subheader("Parâmetros do Palio 1.0 (2007)")
    st.session_state.meta_mensal = st.number_input("🎯 Meta Líquida Mensal (R$)", value=st.session_state.meta_mensal, step=100.0)
    st.session_state.preco_gas = st.number_input("⛽ Preço da Gasolina (R$/L)", value=st.session_state.preco_gas, step=0.05)
    st.session_state.consumo = st.number_input("📉 Consumo Médio (km/L)", value=st.session_state.consumo, step=0.5)
    st.session_state.manut_km = st.number_input("🔧 Reserva Manutenção (R$/km)", value=st.session_state.manut_km, step=0.01)
    st.session_state.ganho_km = st.number_input("💰 Média Ganho Bruto (R$/km)", value=st.session_state.ganho_km, step=0.05)

with aba_principal:
    # Formulário compacto
    with st.form("form_lancamento", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            data_trab = st.date_input("📅 Dia Trabalhado", value=date.today(), format="DD/MM/YYYY")
        with col2:
            bruto = st.number_input("💵 Valor Bruto App (R$)", min_value=0.0, step=5.0, format="%.2f")
        
        salvar = st.form_submit_button("✅ Calcular e Salvar Dia", use_container_width=True)

    if salvar and bruto > 0:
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
        st.toast(f"Dia {data_trab.strftime('%d/%m/%Y')} salvo! Lucro real: R$ {liq:.2f}", icon="🎉")

    df = st.session_state.dados

    if not df.empty:
        tot_bruto = df["Bruto"].sum()
        tot_gas = df["Gasolina"].sum()
        tot_manut = df["Oficina"].sum()
        tot_liq = df["Lucro_Real"].sum()
        meta = st.session_state.meta_mensal
        pct = min((tot_liq / meta) * 100, 100.0) if meta > 0 else 0.0

        # Barra de Progresso da Meta
        st.markdown(f"**🎯 Meta Mensal:** `R$ {tot_liq:.2f}` de `R$ {meta:.2f}` (**{pct:.1f}%**)")
        st.progress(pct / 100.0)

        # Cartões Visuais 2x2 (ideal para tela de celular)
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Lucro Líquido Real</div>
                <div class="metric-value val-green">R$ {tot_liq:.2f}</div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Gasto Gasolina</div>
                <div class="metric-value val-red">R$ {tot_gas:.2f}</div>
            </div>
            """, unsafe_allow_html=True)

        with c2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Faturamento Bruto</div>
                <div class="metric-value val-blue">R$ {tot_bruto:.2f}</div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Reserva Oficina</div>
                <div class="metric-value val-orange">R$ {tot_manut:.2f}</div>
            </div>
            """, unsafe_allow_html=True)

        # Gráfico de Lucro por Dia
        st.subheader("📈 Evolução do Lucro Real por Dia")
        st.bar_chart(df.set_index("Data")["Lucro_Real"], color="#00E676")

        # Tabela de Histórico
        st.subheader("📋 Histórico Detalhado")
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("👆 Preencha o dia e o valor bruto acima para ver seus indicadores e gráficos.")

