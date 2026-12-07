import streamlit as st
import pandas as pd
import requests
import base64
import json
import io
import calendar
from datetime import date

st.set_page_config(page_title="DriverPro • Lu ❤️ Ri", page_icon="🚘", layout="centered", initial_sidebar_state="collapsed")

st.markdown("""
<style>
    .stApp { background-color: #0B0F19; color: #F8FAFC; }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .top-bar { display: flex; justify-content: space-between; align-items: center; padding: 14px 18px; background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%); border: 1px solid #334155; border-radius: 16px; margin-bottom: 14px; }
    .top-title { font-size: 1.2rem; font-weight: 800; color: #FFFFFF; margin: 0; }
    .top-sub { font-size: 0.8rem; color: #94A3B8; margin: 2px 0 0 0; }
    .badge-car { background-color: rgba(16, 185, 129, 0.15); color: #34D399; border: 1px solid rgba(16, 185, 129, 0.3); padding: 6px 12px; border-radius: 20px; font-size: 0.78rem; font-weight: 600; }
    .hero-card { background: linear-gradient(135deg, #065F46 0%, #064E3B 100%); border: 1px solid #10B981; border-radius: 18px; padding: 20px; margin-bottom: 14px; box-shadow: 0 10px 25px -5px rgba(16, 185, 129, 0.25); }
    .hero-label { font-size: 0.82rem; font-weight: 600; color: #A7F3D0; text-transform: uppercase; letter-spacing: 0.8px; }
    .hero-value { font-size: 2.2rem; font-weight: 800; color: #FFFFFF; margin: 4px 0; }
    .hero-foot { font-size: 0.83rem; color: #D1FAE5; line-height: 1.45; }
    .dynamic-box { background-color: rgba(16, 185, 129, 0.12); border: 1px dashed #10B981; border-radius: 10px; padding: 8px 12px; margin-top: 10px; font-size: 0.83rem; color: #ECFDF5; }
    .kpi-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 16px; }
    .kpi-box { background-color: #131B2E; border: 1px solid #1E293B; border-radius: 14px; padding: 12px 8px; text-align: center; }
    .kpi-title { font-size: 0.7rem; color: #94A3B8; font-weight: 600; text-transform: uppercase; margin-bottom: 4px; }
    .kpi-num-blue { font-size: 1.05rem; font-weight: 700; color: #38BDF8; }
    .kpi-num-red { font-size: 1.05rem; font-weight: 700; color: #F87171; }
    .kpi-num-amber { font-size: 1.05rem; font-weight: 700; color: #FBBF24; }
    .tier-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; margin-bottom: 18px; }
    .tier-card { background-color: #131B2E; border-radius: 12px; padding: 10px 12px; }
    .tier-bronze { border: 1px solid #B45309; border-left: 4px solid #D97706; }
    .tier-prata { border: 1px solid #64748B; border-left: 4px solid #CBD5E1; }
    .tier-ouro { border: 1px solid #EAB308; border-left: 4px solid #FACC15; background: linear-gradient(135deg, #1E1B11 0%, #131B2E 100%); }
    .tier-diamante { border: 1px solid #06B6D4; border-left: 4px solid #22D3EE; background: linear-gradient(135deg, #0E2433 0%, #131B2E 100%); }
    .tier-name { font-size: 0.75rem; font-weight: 700; text-transform: uppercase; color: #E2E8F0; }
    .tier-liq { font-size: 1.1rem; font-weight: 800; color: #FFFFFF; margin: 2px 0; }
    .tier-bruto { font-size: 0.74rem; color: #94A3B8; }
    .calc-good { background: linear-gradient(135deg, #065F46 0%, #064E3B 100%); border: 1px solid #10B981; border-radius: 14px; padding: 16px; margin-top: 12px; }
    .calc-bad { background: linear-gradient(135deg, #7F1D1D 0%, #450A0A 100%); border: 1px solid #EF4444; border-radius: 14px; padding: 16px; margin-top: 12px; }
    div.stButton > button { background: linear-gradient(90deg, #10B981 0%, #059669 100%); color: #FFFFFF; font-weight: 700; border: none; border-radius: 12px; padding: 0.65rem 1rem; font-size: 0.95rem; }
</style>
""", unsafe_allow_html=True)

if "autenticado" not in st.session_state:
    st.session_state.autenticado = False

if not st.session_state.autenticado:
    st.markdown("""
    <div style="text-align: center; padding: 30px 20px; background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%); border: 1px solid #334155; border-radius: 18px; margin-top: 40px;">
        <h2 style="margin: 0; color: #FFFFFF;">🔒 DriverPro • <span style="color: #34D399;">Lu ❤️ Ri</span></h2>
        <p style="color: #94A3B8; font-size: 0.9rem; margin-top: 6px;">Digite seu PIN numérico de acesso</p>
    </div>
    """, unsafe_allow_html=True)
    with st.form("form_login"):
        pin_digitado = st.text_input("Senha (mínimo 4 números)", type="password", max_chars=12)
        entrar = st.form_submit_button("🔓 Desbloquear Painel", use_container_width=True)
    if entrar:
        pin_correto = str(st.secrets.get("PIN_ACESSO", "1234")).strip()
        if pin_digitado.isdigit() and len(pin_digitado) >= 4 and pin_digitado == pin_correto:
            st.session_state.autenticado = True
            st.rerun()
        else:
            st.error("❌ Senha incorreta ou com menos de 4 números.")
    st.stop()
DOMINIO_API = ".".join(["api", "github", "com"])
REPO_PATH = "ricardocardosotec/controle-ifood-palio"
API_DADOS = f"https://{DOMINIO_API}/repos/{REPO_PATH}/contents/dados_entregas.csv"
API_CONFIG = f"https://{DOMINIO_API}/repos/{REPO_PATH}/contents/config_carro.json"
ACCEPT_HEADER = "application/" + ".".join(["vnd", "github", "v3+json"])
HEADERS = {"Authorization": f"token {st.secrets['GITHUB_TOKEN']}", "Accept": ACCEPT_HEADER}
COLUNAS = ["Data", "Bruto", "KM", "Gasolina", "Oficina", "Lucro_Real", "Sobra_Bolso", "Horas", "KM_Tipo"]
CONFIG_PADRAO = {"meta_mensal": 1000.00, "dias_mes": 8, "preco_gas": 6.40, "consumo": 11.0, "manut_km": 0.15, "ganho_km": 1.98, "km_oleo_base": 0.0, "limite_oleo": 5000.0, "gasto_oficina_acum": 0.0}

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
            if "Horas" not in df.columns:
                df["Horas"] = 0.0
            if "KM_Tipo" not in df.columns:
                df["KM_Tipo"] = "Est."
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

def calcular_linha(bruto, cfg, km_informado=0.0):
    if km_informado and float(km_informado) > 0:
        km_final = round(float(km_informado), 1)
        km_tipo = "Real"
    else:
        km_final = round(float(bruto) / float(cfg["ganho_km"]), 1)
        km_tipo = "Est."
    gas = round(km_final * (float(cfg["preco_gas"]) / float(cfg["consumo"])), 2)
    manut = round(km_final * float(cfg["manut_km"]), 2)
    liq = round(float(bruto) - gas - manut, 2)
    bolso = round(float(bruto) - gas, 2)
    return km_final, gas, manut, liq, bolso, km_tipo

def calcular_metas_diarias(cfg):
    meta_m = float(cfg["meta_mensal"])
    dias = max(int(cfg.get("dias_mes", 8)), 1)
    ouro_liq = meta_m / dias
    custo_km = (float(cfg["preco_gas"]) / float(cfg["consumo"])) + float(cfg["manut_km"])
    margem = max(1.0 - (custo_km / float(cfg["ganho_km"])), 0.25)
    return {"bronze": (ouro_liq * 0.60, (ouro_liq * 0.60) / margem), "prata": (ouro_liq * 0.80, (ouro_liq * 0.80) / margem), "ouro": (ouro_liq, ouro_liq / margem), "diamante": (ouro_liq * 1.25, (ouro_liq * 1.25) / margem)}

def contar_fds_restantes(dias_ja_trabalhados_mes):
    hoje = date.today()
    ultimo_dia = calendar.monthrange(hoje.year, hoje.month)[1]
    fds_restantes = 0
    for d in range(hoje.day, ultimo_dia + 1):
        dt = date(hoje.year, hoje.month, d)
        if dt.weekday() in (5, 6) and dt.strftime("%d/%m/%Y") not in dias_ja_trabalhados_mes:
            fds_restantes += 1
    return fds_restantes

cfg_atual, sha_config = carregar_config()
df_completo, sha_dados = carregar_dados()
metas_dia = calcular_metas_diarias(cfg_atual)

st.markdown("""
<div class="top-bar">
    <div>
        <p class="top-title">DriverPro • <span style="color: #34D399; text-shadow: 0 0 12px rgba(52, 211, 153, 0.4);">Lu ❤️ Ri</span></p>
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

aba_painel, aba_calc, aba_relatorios, aba_ajustes = st.tabs(["💳 Painel", "⚡ Avaliar Corrida", "📅 Relatórios", "⚙️ Carro & Óleo"])
with aba_painel:
    tot_bruto = float(df["Bruto"].sum()) if not df.empty else 0.0
    tot_gas = float(df["Gasolina"].sum()) if not df.empty else 0.0
    tot_manut = float(df["Oficina"].sum()) if not df.empty else 0.0
    tot_liq = float(df["Lucro_Real"].sum()) if not df.empty else 0.0
    meta = float(cfg_atual["meta_mensal"])
    pct = min((tot_liq / meta) * 100, 100.0) if meta > 0 else 0.0
    falta = max(meta - tot_liq, 0.0)
    bloco_dinamico = ""
    if periodo_selecionado == mes_atual_str and falta > 0:
        dias_trab = df["Data"].astype(str).tolist() if not df.empty else []
        fds_rest = contar_fds_restantes(dias_trab)
        if fds_rest > 0:
            meta_dia_liq = falta / fds_rest
            custo_km = (float(cfg_atual["preco_gas"]) / float(cfg_atual["consumo"])) + float(cfg_atual["manut_km"])
            margem_bruta = max(1.0 - (custo_km / float(cfg_atual["ganho_km"])), 0.25)
            meta_dia_bruto = meta_dia_liq / margem_bruta
            bloco_dinamico = f'<div class="dynamic-box">⚡ Restam <b>{fds_rest} dias</b> de fim de semana: faça <b>R$ {meta_dia_liq:,.2f} líquidos/dia</b> (~R$ {meta_dia_bruto:,.2f} brutos no iFood)</div>'
    st.markdown(f"""<div class="hero-card"><div class="hero-label">Lucro Líquido Real ({periodo_selecionado})</div><div class="hero-value">R$ {tot_liq:,.2f}</div><div class="hero-foot">Meta Ouro Mensal: R$ {meta:,.2f} ({pct:.1f}% • Faltam R$ {falta:,.2f}){bloco_dinamico}</div></div>""", unsafe_allow_html=True)
    st.progress(pct / 100.0)
    st.markdown(f"""<div class="kpi-grid"><div class="kpi-box"><div class="kpi-title">Bruto App</div><div class="kpi-num-blue">R$ {tot_bruto:,.2f}</div></div><div class="kpi-box"><div class="kpi-title">Gasolina</div><div class="kpi-num-red">R$ {tot_gas:,.2f}</div></div><div class="kpi-box"><div class="kpi-title">Oficina</div><div class="kpi-num-amber">R$ {tot_manut:,.2f}</div></div></div>""", unsafe_allow_html=True)
    b_liq, b_bru = metas_dia["bronze"]
    p_liq, p_bru = metas_dia["prata"]
    o_liq, o_bru = metas_dia["ouro"]
    d_liq, d_bru = metas_dia["diamante"]
    st.markdown("##### 🏆 Metas Diárias (Base: Ouro = Meta Mensal)")
    st.markdown(f"""<div class="tier-grid"><div class="tier-card tier-bronze"><div class="tier-name">🥉 Bronze (60%)</div><div class="tier-liq">R$ {b_liq:,.2f} líq.</div><div class="tier-bruto">Fazer R$ {b_bru:,.2f} no app</div></div><div class="tier-card tier-prata"><div class="tier-name">🥈 Prata (80%)</div><div class="tier-liq">R$ {p_liq:,.2f} líq.</div><div class="tier-bruto">Fazer R$ {p_bru:,.2f} no app</div></div><div class="tier-card tier-ouro"><div class="tier-name">🥇 Ouro (Meta 100%)</div><div class="tier-liq">R$ {o_liq:,.2f} líq.</div><div class="tier-bruto">Fazer R$ {o_bru:,.2f} no app</div></div><div class="tier-card tier-diamante"><div class="tier-name">💎 Diamante (125%)</div><div class="tier-liq">R$ {d_liq:,.2f} líq.</div><div class="tier-bruto">Fazer R$ {d_bru:,.2f} no app</div></div></div>""", unsafe_allow_html=True)
    with st.form("form_lancamento", clear_on_submit=True):
        st.markdown("##### ➕ Registrar Turno")
        c1, c2 = st.columns(2)
        with c1:
            data_trab = st.date_input("Data", value=date.today(), format="DD/MM/YYYY")
        with c2:
            bruto = st.number_input("Ganho Bruto (R$)", min_value=0.0, step=5.0, format="%.2f")
        with st.expander("⏱️ Opcional: KM Real do Painel e Horas"):
            c3, c4 = st.columns(2)
            with c3:
                km_painel = st.number_input("KM Rodados (0 = automático)", min_value=0.0, step=1.0, format="%.1f")
            with c4:
                horas_trab = st.number_input("Horas Trabalhadas", min_value=0.0, step=0.5, format="%.1f")
        salvar = st.form_submit_button("Salvar Turno", use_container_width=True)
    if salvar and bruto > 0:
        km_est, gas, manut, liq, bolso, km_tipo = calcular_linha(bruto, cfg_atual, km_painel)
        novo = pd.DataFrame([{"Data": data_trab.strftime("%d/%m/%Y"), "Bruto": bruto, "KM": km_est, "Gasolina": gas, "Oficina": manut, "Lucro_Real": liq, "Sobra_Bolso": bolso, "Horas": horas_trab, "KM_Tipo": km_tipo}])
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

with aba_calc:
    sub_antes, sub_feita = st.tabs(["🚦 Antes de Aceitar", "🏁 Corrida Já Feita"])
    with sub_antes:
        st.markdown("#### ⚡ Avaliar Antes de Aceitar")
        col_a, col_b = st.columns(2)
        with col_a:
            val_corrida = st.number_input("Valor da Entrega (R$)", min_value=0.0, value=18.0, step=1.0, format="%.2f")
        with col_b:
            km_corrida = st.number_input("Distância Total (km)", min_value=0.5, value=7.0, step=0.5, format="%.1f")
        volta_vazio = st.checkbox("Bairro afastado (considerar retorno vazio de 70%)")
        km_total_calc = km_corrida * 1.7 if volta_vazio else km_corrida
        custo_km_total = (float(cfg_atual["preco_gas"]) / float(cfg_atual["consumo"])) + float(cfg_atual["manut_km"])
        custo_corrida = km_total_calc * custo_km_total
        lucro_corrida = val_corrida - custo_corrida
        reais_por_km = val_corrida / km_total_calc if km_total_calc > 0 else 0.0
        if reais_por_km >= 1.80 and lucro_corrida >= 7.0:
            st.markdown(f"""<div class="calc-good"><div class="hero-label">✅ CORRIDA BOA • PODE ACEITAR</div><div class="hero-value">R$ {lucro_corrida:,.2f}</div><div class="hero-foot">Taxa real: <b>R$ {reais_por_km:,.2f}/km</b> • Custo Palio: R$ {custo_corrida:,.2f} ({km_total_calc:.1f} km)</div></div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""<div class="calc-bad"><div class="hero-label">⚠️ CORRIDA FRACA • REAVALIAR</div><div class="hero-value">R$ {lucro_corrida:,.2f}</div><div class="hero-foot">Taxa real: <b>R$ {reais_por_km:,.2f}/km</b> • Custo Palio: R$ {custo_corrida:,.2f} ({km_total_calc:.1f} km)</div></div>""", unsafe_allow_html=True)
    with sub_feita:
        st.markdown("#### 🏁 Avaliar Entregas Já Feitas")
        cf1, cf2 = st.columns(2)
        with cf1:
            val_feito = st.number_input("Valor Ganho (R$)", min_value=0.0, value=35.0, step=1.0, format="%.2f", key="val_feito")
        with cf2:
            tempo_min = st.number_input("Tempo Total (minutos)", min_value=1, value=45, step=5, key="tempo_feito")
        km_feito_opc = st.number_input("KM Rodados (Opcional • 0 = estimar)", min_value=0.0, value=0.0, step=0.5, format="%.1f", key="km_feito")
        km_f, gas_f, man_f, liq_f, bolso_f, tipo_f = calcular_linha(val_feito, cfg_atual, km_feito_opc)
        horas_f = tempo_min / 60.0
        liq_hora = liq_f / horas_f if horas_f > 0 else 0.0
        bruto_hora = val_feito / horas_f if horas_f > 0 else 0.0
        taxa_km_f = val_feito / km_f if km_f > 0 else 0.0
        if liq_hora >= 22.0 and taxa_km_f >= 1.80:
            st.markdown(f"""<div class="calc-good"><div class="hero-label">🏆 EXCELENTE • R$ {liq_hora:,.2f}/hora líquidos</div><div class="hero-value">R$ {liq_f:,.2f}</div><div class="hero-foot">Bruto/h: <b>R$ {bruto_hora:,.2f}/h</b> • Taxa: <b>R$ {taxa_km_f:,.2f}/km</b> ({km_f:.1f} km {tipo_f})<br>Gasolina: R$ {gas_f:,.2f} • Oficina: R$ {man_f:,.2f}</div></div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""<div class="calc-bad"><div class="hero-label">📉 ABAIXO DA META • R$ {liq_hora:,.2f}/hora líquidos</div><div class="hero-value">R$ {liq_f:,.2f}</div><div class="hero-foot">Bruto/h: <b>R$ {bruto_hora:,.2f}/h</b> • Taxa: <b>R$ {taxa_km_f:,.2f}/km</b> ({km_f:.1f} km {tipo_f})<br>Gasolina: R$ {gas_f:,.2f} • Oficina: R$ {man_f:,.2f}</div></div>""", unsafe_allow_html=True)

with aba_relatorios:
    st.markdown(f"#### 📅 Detalhamento por Dia ({periodo_selecionado})")
    if not df.empty:
        lista_dias = ["Todos os Dias"] + df["Data"].astype(str).iloc[::-1].unique().tolist()
        dia_escolhido = st.selectbox("🔍 Filtrar por dia específico", lista_dias)
        df_exibir = df if dia_escolhido == "Todos os Dias" else df[df["Data"].astype(str) == dia_escolhido]
        for _, row in df_exibir.iloc[::-1].iterrows():
            dt_str = str(row["Data"])
            km_v = float(row["KM"])
            tipo_k = str(row.get("KM_Tipo", "Est."))
            liq_v = float(row["Lucro_Real"])
            bru_v = float(row["Bruto"])
            gas_v = float(row["Gasolina"])
            ofi_v = float(row["Oficina"])
            hrs_v = float(row.get("Horas", 0.0))
            if liq_v >= metas_dia["diamante"][0]:
                selo = "💎 DIAMANTE"
            elif liq_v >= metas_dia["ouro"][0]:
                selo = "🥇 OURO"
            elif liq_v >= metas_dia["prata"][0]:
                selo = "🥈 PRATA"
            elif liq_v >= metas_dia["bronze"][0]:
                selo = "🥉 BRONZE"
            else:
                selo = "⚡ EM PROGRESSO"
            extra_h = f" &nbsp;•&nbsp; <b>R$ {(liq_v / hrs_v):,.2f}/h</b> ({hrs_v:.1f}h)" if hrs_v > 0 else ""
            st.markdown(f"""<div class="hero-card"><div class="hero-label">📆 {dt_str} • {km_v:.1f} KM ({tipo_k}) • {selo}</div><div class="hero-value">R$ {liq_v:,.2f}</div><div class="hero-foot">Bruto: <b>R$ {bru_v:,.2f}</b> &nbsp;•&nbsp; Gasolina: <b>R$ {gas_v:,.2f}</b> &nbsp;•&nbsp; Oficina: <b>R$ {ofi_v:,.2f}</b>{extra_h}</div></div>""", unsafe_allow_html=True)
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
    st.markdown("#### 🛠️ Caixinha da Oficina & Troca de Óleo")
    km_total_hist = float(df_completo["KM"].sum()) if not df_completo.empty else 0.0
    oficina_total_hist = float(df_completo["Oficina"].sum()) if not df_completo.empty else 0.0
    km_desde_oleo = max(km_total_hist - float(cfg_atual.get("km_oleo_base", 0.0)), 0.0)
    limite_oleo = float(cfg_atual.get("limite_oleo", 5000.0))
    saldo_oficina = max(oficina_total_hist - float(cfg_atual.get("gasto_oficina_acum", 0.0)), 0.0)
    c_of1, c_of2 = st.columns(2)
    c_of1.metric("💰 Saldo Caixinha Oficina", f"R$ {saldo_oficina:,.2f}")
    c_of2.metric("🛢️ KM desde Último Óleo", f"{km_desde_oleo:,.0f} / {limite_oleo:,.0f} km")
    st.progress(min(km_desde_oleo / limite_oleo, 1.0) if limite_oleo > 0 else 0.0)
    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        gasto_manut_agora = st.number_input("Abater gasto oficina (R$)", min_value=0.0, step=10.0, format="%.2f")
        if st.button("💸 Abater da Caixinha", use_container_width=True) and gasto_manut_agora > 0:
            cfg_atual["gasto_oficina_acum"] = float(cfg_atual.get("gasto_oficina_acum", 0.0)) + gasto_manut_agora
            if salvar_config(cfg_atual, sha_config):
                st.rerun()
    with col_btn2:
        st.write("")
        st.write("")
        if st.button("🔄 Zerar KM (Troquei Óleo)", use_container_width=True):
            cfg_atual["km_oleo_base"] = km_total_hist
            if salvar_config(cfg_atual, sha_config):
                st.rerun()
    st.divider()
    st.markdown("#### ⚙️ Parâmetros do Palio Fire 1.0")
    with st.form("form_config"):
        nova_meta = st.number_input("🥇 Meta Líquida Mensal / Ouro (R$)", value=float(cfg_atual["meta_mensal"]), step=100.0)
        novos_dias = st.number_input("📅 Dias Trabalhados no Mês (Base Meta Diária)", min_value=1, max_value=31, value=int(cfg_atual.get("dias_mes", 8)), step=1)
        novo_gas = st.number_input("⛽ Preço da Gasolina (R$/L)", value=float(cfg_atual["preco_gas"]), step=0.05)
        novo_consumo = st.number_input("📉 Consumo Médio (km/L)", value=float(cfg_atual["consumo"]), step=0.5)
        nova_manut = st.number_input("🔧 Reserva Manutenção (R$/km)", value=float(cfg_atual["manut_km"]), step=0.01)
        novo_ganho = st.number_input("💰 Média Ganho Bruto (R$/km)", value=float(cfg_atual["ganho_km"]), step=0.05)
        novo_limite_oleo = st.number_input("🛢️ Intervalo Troca de Óleo (km)", value=limite_oleo, step=500.0)
        btn_salvar_cfg = st.form_submit_button("💾 Salvar e Recalcular Tudo", use_container_width=True)
    if btn_salvar_cfg:
        nova_cfg = {**cfg_atual, "meta_mensal": nova_meta, "dias_mes": int(novos_dias), "preco_gas": novo_gas, "consumo": novo_consumo, "manut_km": nova_manut, "ganho_km": novo_ganho, "limite_oleo": novo_limite_oleo}
        if salvar_config(nova_cfg, sha_config):
            if not df_completo.empty:
                df_base = df_completo.drop(columns=["Mes_Ano"]) if "Mes_Ano" in df_completo.columns else df_completo
                novas_linhas = []
                for _, r in df_base.iterrows():
                    km_ja_real = float(r["KM"]) if str(r.get("KM_Tipo", "Est.")) == "Real" else 0.0
                    km_n, gas_n, man_n, liq_n, bol_n, tipo_n = calcular_linha(r["Bruto"], nova_cfg, km_ja_real)
                    novas_linhas.append({"Data": r["Data"], "Bruto": r["Bruto"], "KM": km_n, "Gasolina": gas_n, "Oficina": man_n, "Lucro_Real": liq_n, "Sobra_Bolso": bol_n, "Horas": r.get("Horas", 0.0), "KM_Tipo": tipo_n})
                salvar_dados(pd.DataFrame(novas_linhas), sha_dados)
            st.success("✅ Configurações salvas e metas recalculadas!")
            st.rerun()
        else:
            st.error("Erro ao salvar configurações.")
