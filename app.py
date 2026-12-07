import streamlit as st
import pandas as pd
from datetime import date

st.set_page_config(page_title="Controle iFood - Palio 1.0", page_icon="🚗", layout="centered")

# Substitua pelo ID da sua planilha do Google Sheets (entre /d/ e /edit no link)
ID_PLANILHA = "https://docs.google.com/spreadsheets/d/1ltpOdOMDl_niRO4pwbFrVfoseujj71EK2kwH45MJui0/edit?gid=0#gid=0"
URL_LEITURA = f"https://google.com{ID_PLANILHA}/export?format=csv"

PRECO_GASOLINA = 6.40
CONSUMO_KM_L = 11.0
CUSTO_MANUTENCAO_KM = 0.15
GANHO_MEDIO_KM = 1.98
META_MENSAL = 1000.00

st.title("🚗 Controle iFood - Palio 1.0")
st.caption("Nova Iguaçu • Sincronizado entre Celular e Computador")

if "dados" not in st.session_state:
    try:
        st.session_state.dados = pd.read_csv(URL_LEITURA)
    except Exception:
        st.session_state.dados = pd.DataFrame(columns=["Data", "Bruto", "KM", "Gasolina", "Oficina", "Lucro_Real", "Sobra_Bolso"])

with st.form("form_lancamento", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
        data_trab = st.date_input("Dia", value=date.today(), format="DD/MM/YYYY")
    with col2:
        bruto = st.number_input("Valor Bruto App (R$)", min_value=0.0, step=5.0, format="%.2f")
    preco_gas = st.number_input("Gasolina (R$/L)", value=PRECO_GASOLINA, step=0.05)
    salvar = st.form_submit_button("💾 Calcular e Registrar Dia", use_container_width=True)

if salvar and bruto > 0:
    km_est = round(bruto / GANHO_MEDIO_KM, 1)
    gas = round(km_est * (preco_gas / CONSUMO_KM_L), 2)
    manut = round(km_est * CUSTO_MANUTENCAO_KM, 2)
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
    st.success(f"Dia {data_trab.strftime('%d/%m/%Y')} calculado! Lucro líquido real: R$ {liq:.2f}")

df = st.session_state.dados

if not df.empty:
    st.divider()
    tot_liq = df["Lucro_Real"].sum()
    st.subheader(f"🎯 Meta Mensal: R$ {tot_liq:.2f} / R$ {META_MENSAL:.2f}")
    st.progress(min(tot_liq / META_MENSAL, 1.0))

    c1, c2 = st.columns(2)
    c1.metric("Total Bruto", f"R$ {df['Bruto'].sum():.2f}")
    c2.metric("Lucro Líquido Real", f"R$ {tot_liq:.2f}")

    c3, c4 = st.columns(2)
    c3.metric("Gasto Gasolina", f"R$ {df['Gasolina'].sum():.2f}")
    c4.metric("Reserva Oficina", f"R$ {df['Oficina'].sum():.2f}")

    st.dataframe(df, use_container_width=True, hide_index=True)
