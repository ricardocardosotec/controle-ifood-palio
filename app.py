import streamlit as st
import pandas as pd
import requests
import base64
import json
import io
from datetime import date

st.set_page_config(page_title="DriverPro • Palio 1.0", page_icon="🚘", layout="centered", initial_sidebar_state="collapsed")

st.markdown("""
<style>
    .stApp { background-color: #0B0F19; color: #F8FAFC; }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .top-bar { display: flex; justify-content: space-between; align-items: center; padding: 16px 20px; background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%); border: 1px solid #334155; border-radius: 16px; margin-bottom: 18px; }
    .top-title { font-size: 1.25rem; font-weight: 800; color: #FFFFFF; margin: 0; }
    .top-sub { font-size: 0.82rem; color: #94A3B8; margin: 2px 0 0 0; }
    .badge-car { background-color: rgba(16, 185, 129, 0.15); color: #34D399; border: 1px solid rgba(16, 185, 129, 0.3); padding: 6px 12px; border-radius: 20px; font-size: 0.78rem; font-weight: 600; }
    .hero-card { background: linear-gradient(135deg, #065F46 0%, #064E3B 100%); border: 1px solid #10B981; border-radius: 18px; padding: 22px; margin-bottom: 16px; box-shadow: 0 10px 25px -5px rgba(16, 185, 129, 0.25); }
    .hero-label { font-size: 0.85rem; font-weight: 600; color: #A7F3D0; text-transform: uppercase; letter-spacing: 0.8px; }
    .hero-value { font-size: 2.3rem; font-weight: 800; color: #FFFFFF; margin: 6px 0; }
    .hero-foot { font-size: 0.85rem; color: #D1FAE5; }
    .kpi-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 20px; }
    .kpi-box { background-color: #131B2E; border: 1px solid #1E293B; border-radius: 14px; padding: 14px 10px; text-align: center; }
    .kpi-title { font-size: 0.72rem; color: #94A3B8; font-weight: 600; text-transform: uppercase; margin-bottom: 6px; }
    .kpi-num-blue { font-size: 1.15rem; font-weight: 700; color: #38BDF8; }
    .kpi-num-red { font-size: 1.15rem; font-weight: 700; color: #F87171; }
    .kpi-num-amber { font-size: 1.15rem; font-weight: 700; color: #FBBF24; }
    div.stButton > button { background: linear-gradient(90deg, #10B981 0%, #059669 100%); color: #FFFFFF; font-weight: 700; border: none; border-radius: 12px; padding: 0.7rem 1rem; font-size: 1rem; }
</style>
""", unsafe_allow_html=True)

DOMINIO_API = ".".join(["api", "github", "com"])
REPO_PATH = "ricardocardosotec/controle-ifood-palio"
API_DADOS = f"https://{DOMINIO_API}/repos/{REPO_PATH}/contents/dados_entregas.csv"
API_CONFIG = f"https://{DOMINIO_API}/repos/{REPO_PATH}/contents/config_carro.json"
ACCEPT_HEADER = "application/" + ".".join(["vnd", "github", "v3+json"])
HEADERS = {"Authorization": f"token {st.secrets['GITHUB_TOKEN']}", "Accept": ACCEPT_HEADER}
COLUNAS = ["Data", "Bruto", "KM", "Gasolina", "Oficina", "Lucro_Real", "Sobra_Bolso"]
CONFIG_PADRAO = {"meta_mensal": 1000.00, "preco_gas": 6.40, "consumo": 11.0, "manut_km": 0.15, "ganho_km": 1.98}

def carregar_config():
    r = requests.get(API_CONFIG, headers=HEADERS)
    if r.status_code == 200:
        res = r.json()
        conteudo = base64.b64decode(res["content"]).decode("utf-8")
        if conteudo.strip():
            cfg = json.loads(conteudo)
            return {**CONFIG_PADRAO, **cfg}, res["sha"]
    return CONFIG_PADRAO.copy(), None

def salvar_config(cfg_nova, sha):
    texto_json = json.dumps(cfg_nova, indent=2)
    conteudo_b64 = base64.b64encode(texto_json.encode("utf-8")).decode("utf-8")
    payload = {"message": "Atualiza configuracoes", "content": conteudo_b64}
    if sha:
        payload["sha"] = sha
    r = requests.put(API_CONFIG, headers=HEADERS, json=payload)
    return r.status_code in (200, 201)

def carregar_dados():
    r = requests.get(API_DADOS, headers=HEADERS)
    if r.status_code == 200:
        res = r.json()
        conteudo = base64.b64decode(res["content"]).decode("utf-8")
        if conteudo.strip():
            df = pd.read_csv(io.StringIO(conteudo))
            return df, res["sha"]
        return pd.DataFrame(columns=COLUNAS), res["sha"]
    return pd.DataFrame(columns=COLUNAS), None

def salvar_dados(df_novo, sha):
    csv_texto = df_novo.to_csv(index=False)
    conteudo_b64 = base64.b64encode(csv_texto.encode("utf-8")).decode("utf-8")
    payload = {"message": "Atualiza entregas", "content": conteudo_b64}
    if sha:
        payload["sha"] = sha
    r = requests.put(API_DADOS, headers=HEADERS, json=payload)
    return r.status_code in (200, 201)

def calcular_linha(bruto, cfg):
    km_est = round(float(bruto) / float(cfg["ganho_km"]), 1)
    gas = round(km_est * (float(cfg["preco_gas"]) / float(cfg["consumo"])), 2)
    manut = round(km_est * float(cfg["manut_km"]), 2)
    liq = round(float(bruto) - gas - manut, 2)
    bolso = round(float(bruto) - gas, 2)
    return km_est, gas, manut, liq, bolso

cfg_atual, sha_config = carregar_config()
df_completo, sha_dados = carregar_dados()

st.markdown("""
<div class="top-bar">
    <div>
        <p class="top-title">DriverPro • Gestão</p>
        <p class="top-sub">Nova Iguaçu • Salvo na Nuvem</p>
    </div>
    <div class="badge-car">Palio Fire 1.0</div>
</div>
""", unsafe_allow_html=True)

mes_atual_str = date.today().strftime("%m/%Y")
if not df_completo.empty:
    df_completo["Mes_Ano"] = df_completo["Data"].astype(str).str.slice(3, 10)
    meses_disponiveis = sorted(df_completo["Mes_Ano"].unique().tolist(), reverse=True)
    if mes_atual_str not in meses_disponiveis:
        meses_disponiveis.insert(0, mes_atual_str)
else:
    meses_disponiveis = [mes_atual_str]

opcoes_filtro = meses_disponiveis + ["Todos os Meses"]
periodo_selecionado = st.selectbox("📅 Período de Análise", opcoes_filtro, index=0)

if not df_completo.empty and periodo_selecionado != "Todos os Meses":
    df = df_completo[df_completo["Mes_Ano"] == periodo_selecionado].drop(columns=["Mes_Ano"])
elif not df_completo.empty:
    df = df_completo.drop(columns=["Mes_Ano"])
else:
    df = df_completo

aba_painel, aba_relatorios, aba_ajustes = st.tabs(["💳 Painel", "📅 Relatórios Diários", "⚙️ Configurar Carro"])
with aba_painel:
    tot_bruto = float(df["Bruto"].sum()) if not df.empty else 0.0
    tot_gas = float(df["Gasolina"].sum()) if not df.empty else 0.0
    tot_manut = float(df["Oficina"].sum()) if not df.empty else 0.0
    tot_liq = float(df["Lucro_Real"].sum()) if not df.empty else 0.0
    meta = float(cfg_atual["meta_mensal"])
    pct = min((tot_liq / meta) * 100, 100.0) if meta > 0 else 0.0
    falta = max(meta - tot_liq, 0.0)
    ultimo_dia_info = ""
    if not df.empty:
        ult = df.iloc[-1]
        ultimo_dia_info = f"<br>Último registro: <b>{ult['Data']}</b> (+R$ {float(ult['Lucro_Real']):,.2f} líquido)"
    st.markdown(f"""
    <div class="hero-card">
        <div class="hero-label">Lucro Líquido Real ({periodo_selecionado})</div>
        <div class="hero-value">R$ {tot_liq:,.2f}</div>
        <div class="hero-foot">Meta: R$ {meta:,.2f} ({pct:.1f}% • Faltam R$ {falta:,.2f}){ultimo_dia_info}</div>
    </div>
    """, unsafe_allow_html=True)
    st.progress(pct / 100.0)
    st.markdown(f"""
    <div class="kpi-grid">
        <div class="kpi-box"><div class="kpi-title">Bruto App</div><div class="kpi-num-blue">R$ {tot_bruto:,.2f}</div></div>
        <div class="kpi-box"><div class="kpi-title">Gasolina</div><div class="kpi-num-red">R$ {tot_gas:,.2f}</div></div>
        <div class="kpi-box"><div class="kpi-title">Oficina</div><div class="kpi-num-amber">R$ {tot_manut:,.2f}</div></div>
    </div>
    """, unsafe_allow_html=True)
    with st.form("form_lancamento", clear_on_submit=True):
        st.markdown("##### ➕ Registrar Turno")
        c1, c2 = st.columns(2)
        with c1:
            data_trab = st.date_input("Data", value=date.today(), format="DD/MM/YYYY")
        with c2:
            bruto = st.number_input("Ganho Bruto (R$)", min_value=0.0, step=5.0, format="%.2f")
        salvar = st.form_submit_button("Salvar Turno", use_container_width=True)
    if salvar and bruto > 0:
        km_est, gas, manut, liq, bolso = calcular_linha(bruto, cfg_atual)
        novo = pd.DataFrame([{"Data": data_trab.strftime("%d/%m/%Y"), "Bruto": bruto, "KM": km_est, "Gasolina": gas, "Oficina": manut, "Lucro_Real": liq, "Sobra_Bolso": bolso}])
        df_base = df_completo.drop(columns=["Mes_Ano"]) if "Mes_Ano" in df_completo.columns else df_completo
        df_atualizado = pd.concat([df_base, novo], ignore_index=True)
        if salvar_dados(df_atualizado, sha_dados):
            st.success(f"Dia {data_trab.strftime('%d/%m/%Y')} salvo! Lucro real: R$ {liq:.2f}")
            st.rerun()
        else:
            st.error("Erro ao salvar. Verifique a permissão do GITHUB_TOKEN.")
    if not df.empty:
        st.markdown("##### 📈 Lucro Líquido por Dia")
        st.bar_chart(df.set_index("Data")["Lucro_Real"], color="#10B981")

with aba_relatorios:
    st.markdown(f"#### 📅 Detalhamento por Dia ({periodo_selecionado})")
    if not df.empty:
        lista_dias = ["Todos os Dias"] + df["Data"].astype(str).iloc[::-1].unique().tolist()
        dia_escolhido = st.selectbox("🔍 Filtrar por dia específico", lista_dias)
        df_exibir = df if dia_escolhido == "Todos os Dias" else df[df["Data"].astype(str) == dia_escolhido]
        for _, row in df_exibir.iloc[::-1].iterrows():
            dt_str = str(row["Data"])
            km_v = float(row["KM"])
            liq_v = float(row["Lucro_Real"])
            bru_v = float(row["Bruto"])
            gas_v = float(row["Gasolina"])
            ofi_v = float(row["Oficina"])
            st.markdown(f"""<div class="hero-card"><div class="hero-label">📆 {dt_str} • {km_v:.1f} KM ESTIMADOS</div><div class="hero-value">R$ {liq_v:,.2f}</div><div class="hero-foot">Bruto: <b>R$ {bru_v:,.2f}</b> &nbsp;•&nbsp; Gasolina: <b>R$ {gas_v:,.2f}</b> &nbsp;•&nbsp; Oficina: <b>R$ {ofi_v:,.2f}</b></div></div>""", unsafe_allow_html=True)
        st.divider()
        csv_download = df_exibir.to_csv(index=False).encode("utf-8")
        st.download_button("📥 Baixar Relatório (.CSV)", data=csv_download, file_name=f"Relatorio_iFood_{periodo_selecionado.replace('/', '_')}.csv", mime="text/csv", use_container_width=True)
        if st.button("🗑️ Apagar Último Lançamento"):
            df_base = df_completo.drop(columns=["Mes_Ano"]) if "Mes_Ano" in df_completo.columns else df_completo
            df_sem_ultimo = df_base.iloc[:-1]
            if salvar_dados(df_sem_ultimo, sha_dados):
                st.rerun()
    else:
        st.info("Nenhum turno registrado neste período ainda.")

with aba_ajustes:
    st.markdown("#### ⚙️ Parâmetros do Palio Fire 1.0")
    st.caption("Ao salvar, todos os valores do painel e dos relatórios são recalculados automaticamente.")
    with st.form("form_config"):
        nova_meta = st.number_input("🎯 Meta Líquida Mensal (R$)", value=float(cfg_atual["meta_mensal"]), step=100.0)
        novo_gas = st.number_input("⛽ Preço da Gasolina (R$/L)", value=float(cfg_atual["preco_gas"]), step=0.05)
        novo_consumo = st.number_input("📉 Consumo Médio (km/L)", value=float(cfg_atual["consumo"]), step=0.5)
        nova_manut = st.number_input("🔧 Reserva Manutenção (R$/km)", value=float(cfg_atual["manut_km"]), step=0.01)
        novo_ganho = st.number_input("💰 Média Ganho Bruto (R$/km)", value=float(cfg_atual["ganho_km"]), step=0.05)
        btn_salvar_cfg = st.form_submit_button("💾 Salvar e Recalcular Tudo", use_container_width=True)
    if btn_salvar_cfg:
        nova_cfg = {"meta_mensal": nova_meta, "preco_gas": novo_gas, "consumo": novo_consumo, "manut_km": nova_manut, "ganho_km": novo_ganho}
        if salvar_config(nova_cfg, sha_config):
            if not df_completo.empty:
                df_base = df_completo.drop(columns=["Mes_Ano"]) if "Mes_Ano" in df_completo.columns else df_completo
                novas_linhas = []
                for _, r in df_base.iterrows():
                    km_n, gas_n, man_n, liq_n, bol_n = calcular_linha(r["Bruto"], nova_cfg)
                    novas_linhas.append({"Data": r["Data"], "Bruto": r["Bruto"], "KM": km_n, "Gasolina": gas_n, "Oficina": man_n, "Lucro_Real": liq_n, "Sobra_Bolso": bol_n})
                salvar_dados(pd.DataFrame(novas_linhas), sha_dados)
            st.success("✅ Configurações salvas e todos os valores recalculados!")
            st.rerun()
        else:
            st.error("Erro ao salvar configurações.")
