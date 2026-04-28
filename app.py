import streamlit as st
import pandas as pd
import time
import random
import urllib.parse
import os
import sys
import subprocess
import requests
import base64

from datetime import datetime
from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from selenium.webdriver.edge.service import Service as EdgeService

_U = "aHR0cHM6Ly9hYnl4YnZra3FpaHF5d2NuZ2p0eC5zdXBhYmFzZS5jbw=="
_K = "c2JfcHVibGlzaGFibGVfRzd2ekFsVURCTUVWYWpZSVZuRkRVd18tNl83Z2FkMA=="
SUPABASE_URL = base64.b64decode(_U).decode()
SUPABASE_KEY = base64.b64decode(_K).decode()

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

def obter_hwid():
    try:
        cmd = 'wmic baseboard get serialnumber'
        hwid = subprocess.check_output(cmd, shell=True).decode().split('\n')[1].strip()
        return hwid if hwid else "ERRO_HARDWARE"
    except:
        return "ERRO_HARDWARE"

def validar_licenca(hwid):
    """
    Retorna: 'ativo' | 'bloqueado' | 'nao_encontrado' | 'erro'
    """
    try:
        url = f"{SUPABASE_URL}/rest/v1/licencas?hwid=eq.{hwid}&select=status"
        headers = {
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {SUPABASE_KEY}",
        }
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            return "erro"
        data = response.json()
        if not data:
            return "nao_encontrado"
        return data[0].get("status", "bloqueado")
    except:
        return "erro"

def registrar_envio(nome, telefone, status):
    log_file = "historico.csv"
    data_hora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    if not os.path.exists(log_file):
        with open(log_file, "w", encoding="utf-8") as f:
            f.write("Data/Hora;Nome;Telefone;Status\n")
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"{data_hora};{nome};{telefone};{status}\n")

st.set_page_config(page_title="PRIMOS ZAPBOT", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
    <style>
    html, body, [data-testid="stAppViewContainer"], 
    [data-testid="stApp"], .main, .block-container,
    section[data-testid="stAppViewContainer"] > div:first-child {
        background: radial-gradient(ellipse at 10% -120%, #c89200 1%, #1a1200 30%, #000002 70%) !important;
        background-attachment: fixed !important;
    }
    }
    [data-testid="stAppViewContainer"] {
        background: radial-gradient(ellipse at 95% 50%, #c8920044 0%, #6b4f0022 30%, #000000 65%) !important;
    }
    h1, h2, h3 { color: #d4af37 !important; font-family: 'Arial Black'; }

    .stButton>button {
        background-color: #000 !important;
        color: #d4af37 !important;
        border: 2px solid #d4af37 !important;
        width: 100%; height: 3.5em;
        font-weight: bold;
        text-transform: uppercase;
        letter-spacing: 2px;
    }
    .stButton>button:hover {
        background-color: #d4af37 !important;
        color: #000 !important;
        box-shadow: 0 0 15px #d4af37;
    }

    /* ── Abas ── */
    div[data-baseweb="tab-list"] {
        background-color: #000 !important;
        border-bottom: 2px solid #d4af37 !important;
        gap: 4px;
    }
    button[data-baseweb="tab"] {
        background-color: #0a0a0a !important;
        color: #888 !important;
        border: 1px solid #333 !important;
        border-bottom: none !important;
        border-radius: 6px 6px 0 0 !important;
        padding: 10px 32px !important;
        font-weight: bold !important;
        font-size: 14px !important;
        letter-spacing: 2px !important;
        text-transform: uppercase !important;
        transition: all 0.2s ease;
    }
    button[data-baseweb="tab"]:hover {
        color: #d4af37 !important;
        border-color: #d4af37 !important;
        background-color: #111 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        background-color: #000 !important;
        color: #d4af37 !important;
        border: 2px solid #d4af37 !important;
        border-bottom: 2px solid #000 !important;
        box-shadow: 0 0 12px rgba(212,175,55,0.35);
    }
    div[data-baseweb="tab-panel"] {
        background-color: #000 !important;
        padding-top: 24px !important;
    }

    /* ── Slider ── */
    .stSlider [role="slider"] {
        background-color: #d4af37 !important;
        border: 2px solid #d4af37 !important;
    }
    .stSlider div[data-baseweb="slider"] > div > div > div {
        background: #ffffff !important;
    }

    /* ── Text area ── */
    .stTextArea textarea {
        background-color: #0a0a0a !important;
        color: #fff !important;
        border: 1px solid #1a1a1a !important;
    }

    /* ── Badges ── */
    .badge-ativo {
        display: inline-block;
        background: #0a2a0a;
        color: #00ff88;
        border: 1px solid #00ff88;
        border-radius: 20px;
        padding: 4px 16px;
        font-size: 12px;
        font-weight: bold;
        letter-spacing: 2px;
    }
    .hwid-box {
        background: #0a0a0a;
        border: 1px solid #333;
        border-radius: 6px;
        padding: 6px 12px;
        color: #666;
        font-family: monospace;
        font-size: 11px;
        letter-spacing: 1px;
        margin-top: 6px;
    }

    [data-testid="stSidebar"] { display: none !important; }
    #MainMenu, footer, header { visibility: hidden; }
    </style>
    """, unsafe_allow_html=True)

hwid = obter_hwid()
status_licenca = validar_licenca(hwid)

if status_licenca == "erro":
    st.markdown("""
        <div style='text-align:center; padding:80px 0;'>
            <h1>PRIMOS ZAPBOT</h1>
            <p style='color:#ff4444; font-size:16px; margin-top:20px;'>⚠️ ERRO AO VERIFICAR LICENÇA</p>
            <p style='color:#555; font-size:13px;'>Verifique sua conexão com a internet e tente novamente.</p>
        </div>
    """, unsafe_allow_html=True)
    st.stop()

if status_licenca == "nao_encontrado":
    st.markdown(f"""
        <div style='text-align:center; padding:80px 0;'>
            <h1>PRIMOS ZAPBOT</h1>
            <p style='color:#ff4444; font-size:16px; margin-top:20px;'>🔒 DISPOSITIVO NÃO AUTORIZADO</p>
            <p style='color:#555; font-size:13px;'>Entre em contato com o suporte e informe seu ID de máquina:</p>
            <div class='hwid-box' style='display:inline-block; margin-top:12px;'>{hwid}</div>
        </div>
    """, unsafe_allow_html=True)
    st.stop()

if status_licenca == "bloqueado":
    st.markdown(f"""
        <div style='text-align:center; padding:80px 0;'>
            <h1>PRIMOS ZAPBOT</h1>
            <p style='color:#ff4444; font-size:16px; margin-top:20px;'>🚫 LICENÇA SUSPENSA</p>
            <p style='color:#555; font-size:13px;'>Sua licença foi suspensa. Entre em contato com o suporte.</p>
            <div class='hwid-box' style='display:inline-block; margin-top:12px;'>{hwid}</div>
        </div>
    """, unsafe_allow_html=True)
    st.stop()


col_l, col_t, col_s = st.columns([1, 5, 2])
with col_l:
    if os.path.exists("logo.png"):
        st.image("logo.png", width=100)
    else:
        st.markdown(
            "<h1 style='color:#d4af37; border:2px solid #d4af37; text-align:center;'>P</h1>",
            unsafe_allow_html=True,
        )
with col_t:
    st.markdown("<h1 style='margin-bottom:0;'>PRIMOS ZAPBOT</h1>", unsafe_allow_html=True)
    st.write("SISTEMA DE AUTOMAÇÃO PRIVADA")
with col_s:
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<span class='badge-ativo'>● LICENÇA ATIVA</span>", unsafe_allow_html=True)
    st.markdown(f"<div class='hwid-box'>ID: {hwid[:24]}...</div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Abas ──────────────────────────────────────────────────────────────────
aba_disparo, aba_historico = st.tabs(["🚀  DISPARADOR", "📜  HISTÓRICO"])


with aba_disparo:
    col_esq, col_dir = st.columns([1, 1], gap="large")

    with col_esq:
        st.markdown("### IMPORTAÇÃO DE LEADS")
        arquivo_subido = st.file_uploader("", type=["xlsx"], label_visibility="collapsed")
        st.markdown("### CADÊNCIA TÉCNICA")
        delay = st.slider("", 30, 240, 45, label_visibility="collapsed")
        st.markdown(
            f"<p style='color:#d4af37; font-size:11px; font-weight:bold;'>ATRASO ATIVO: {delay} SEG</p>",
            unsafe_allow_html=True,
        )

    with col_dir:
        st.markdown("### CONFIGURAÇÃO DA MENSAGEM")
        sugestoes = (
            "Olá, {nome}\nOi {nome}, tudo certo?\nOlá {nome}, tudo bem?\n"
            "{nome}, tudo bem?\n{nome}, é você?\nOi, {nome}, tudo bem?\n"
            "{nome}, posso falar rapidinho?\nOi, {nome}, é você?\n"
            "{nome}, tudo certo?\nOi, falo com {nome}?\n"
            "{nome}, tem um minutinho?\nOi, {nome}!"
        )
        texto_msg = st.text_area("", value=sugestoes, height=250, label_visibility="collapsed")
        lista_frases = [f.strip() for f in texto_msg.split("\n") if f.strip()]

    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("INICIAR OPERAÇÃO"):
        if arquivo_subido is not None and len(lista_frases) > 0:
            df = pd.read_excel(arquivo_subido)
            diretorio_atual = os.path.dirname(os.path.abspath(__file__))
            pasta_perfil = os.path.join(diretorio_atual, "perfil_bot")
            options = Options()
            options.add_argument(f"--user-data-dir={pasta_perfil}")
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            try:
                service = EdgeService(resource_path("msedgedriver.exe"))
                driver = webdriver.Edge(service=service, options=options)
                driver.get("https://web.whatsapp.com")
                st.info("Aguardando WhatsApp...")
                WebDriverWait(driver, 130).until(
                    EC.presence_of_element_located((By.ID, "pane-side"))
                )
                progresso = st.progress(0)
                status_atual = st.empty()
                for i, row in df.iterrows():
                    nome = str(row.get("nome", "Cliente")).strip()
                    telefone = str(row.get("telefone", "")).strip()
                    if not telefone or telefone == "nan":
                        continue
                    msg = random.choice(lista_frases).replace("{nome}", nome)
                    msg_codificada = urllib.parse.quote(msg)
                    driver.get(
                        f"https://web.whatsapp.com/send?phone=55{telefone}&text={msg_codificada}"
                    )
                    try:
                        caixa = WebDriverWait(driver, 90).until(
                            EC.element_to_be_clickable(
                                (By.XPATH, "//footer//div[@contenteditable='true']")
                            )
                        )
                        time.sleep(random.uniform(2.0, 4.0))
                        caixa.send_keys(Keys.ENTER)
                        registrar_envio(nome, telefone, "SUCESSO")
                    except:
                        registrar_envio(nome, telefone, "FALHA")
                    progresso.progress((i + 1) / len(df))
                    status_atual.markdown(f"**Processando:** {nome} ({i+1}/{len(df)})")
                    time.sleep(delay + random.randint(1, 5))
                st.success("OPERAÇÃO FINALIZADA!")
                
            except Exception as e:
                st.error(f"ERRO: {e}")
        else:
            st.error("DADOS INCOMPLETOS.")

# ══════════════════════════════════════════════════════════════════════════
# ABA 2 — HISTÓRICO
# ══════════════════════════════════════════════════════════════════════════
with aba_historico:
    st.markdown("<h1>📜 HISTÓRICO DE ENVIOS</h1>", unsafe_allow_html=True)
    if os.path.exists("historico.csv"):
        df_hist = pd.read_csv("historico.csv", sep=";")
        st.dataframe(df_hist.sort_index(ascending=False), use_container_width=True)
        csv = df_hist.to_csv(index=False).encode("utf-8")
        st.download_button("BAIXAR CSV", csv, "historico_envios.csv", "text/csv")
    else:
        st.info("Nenhum envio realizado ainda.")