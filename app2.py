import os
import json
import time
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from dotenv import load_dotenv
from google import genai

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="TerraGuard Command Center", layout="wide", page_icon="🚨")
load_dotenv()

# MODELO 1.5-FLASH: Máxima compatibilidade
MODEL_ID = 'gemini-1.5-flash' 
api_key = os.environ.get("GOOGLE_API_KEY")
client = genai.Client(api_key=api_key)

# --- CARREGAMENTO DE DADOS ---
try:
    with open('alerta_incendio.json', 'r', encoding='utf-8') as f:
        alerta_fogo = json.load(f)
    df_pop = pd.read_csv('populacao_sintetica.csv')
    df_abrigos = pd.read_csv('abrigos.csv')
except Exception as e:
    st.error(f"Erro ao carregar ficheiros: {e}")
    st.stop()

# Coordenadas do Foco (Coimbra Norte)
lat_fogo, lon_fogo = 40.2350, -8.4100
df_pop['Distancia_km'] = ((df_pop['Latitude'] - lat_fogo)**2 + (df_pop['Longitude'] - lon_fogo)**2)**0.5 * 111

# --- ESTADO DA SESSÃO ---
if 'rotas' not in st.session_state:
    st.session_state.rotas = []

# --- INTERFACE ---
st.title("🚨 TerraGuard: Gestão Geográfica Agêntica")
st.subheader("Dashboard de Comando - Operação Coimbra")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Status", "ALERTA ATIVO", delta_color="inverse")
k2.metric("Pessoas em Risco", len(df_pop[df_pop['Distancia_km'] <= 10]))
k3.metric("Foco", "Coimbra Norte")
k4.metric("Sistema", "Gemini 1.5 Active")

st.markdown("---")

col_map, col_ops = st.columns([2, 1])

with col_ops:
    st.subheader("🤖 Operações de Emergência")
    
    if st.button("🚀 EXECUTAR PROTOCOLO E TRAÇAR ROTAS", type="primary", width="stretch"):
        with st.spinner('Agentes a calcular alocação e rotas...'):
            prompt = f"""
            Analisa as pessoas em risco: {df_pop[df_pop['Distancia_km'] <= 10].to_string()}
            Abrigos e Camas: {df_abrigos.to_string()}
            Estradas Cortadas: {alerta_fogo['estradas_cortadas_pela_GNR']}
            
            Tarefa:
            1. Aloca cada pessoa ao abrigo SEGURO mais próximo com camas disponíveis.
            2. Responde APENAS em JSON:
            {{ "alocacoes": [ {{ "nome": "Nome", "lat_origem": 0.0, "lon_origem": 0.0, "abrigo_destino": "Nome", "lat_dest": 0.0, "lon_dest": 0.0, "sms": "..." }} ] }}
            """
            
            try:
                # Chamada direta
                response = client.models.generate_content(model=MODEL_ID, contents=prompt)
                json_text = response.text.replace('```json', '').replace('```', '').strip()
                dados = json.loads(json_text)
                st.session_state.rotas = dados['alocacoes']
                
                with open("cache_demo.json", "w") as f:
                    json.dump(dados, f)
                st.success("✅ Protocolo Ativado!")
                
            except Exception as e:
                if "429" in str(e):
                    st.warning("⚠️ Limite atingido. Usando Cache...")
                    try:
                        with open("cache_demo.json", "r") as f:
                            st.session_state.rotas = json.load(f)['alocacoes']
                    except:
                        st.error("Erro: Cache vazio.")
                else:
                    st.error(f"Erro inesperado: {e}")

    if st.session_state.rotas:
        for r in st.session_state.rotas:
            with st.expander(f"📍 SMS para {r['nome']}"):
                st.write(r['sms'])

with col_map:
    fig = go.Figure()

    # Camadas do Mapa (Usando o novo padrão Scattermap de 2026 para evitar avisos)
    fig.add_trace(go.Scattermap(
        lat=df_pop['Latitude'], lon=df_pop['Longitude'],
        mode='markers', marker=dict(size=10, color='blue'),
        text=df_pop['Nome'], name="População"
    ))

    fig.add_trace(go.Scattermap(
        lat=df_abrigos['Latitude'], lon=df_abrigos['Longitude'],
        mode='markers', marker=dict(size=18, color='green'),
        text=df_abrigos['Nome_Abrigo'], name="Abrigos"
    ))

    fig.add_trace(go.Scattermap(
        lat=[lat_fogo], lon=[lon_fogo],
        mode='markers', marker=dict(size=30, color='red'),
        name="FOGO"
    ))

    if st.session_state.rotas:
        for rota in st.session_state.rotas:
            fig.add_trace(go.Scattermap(
                mode="lines",
                lat=[rota['lat_origem'], rota['lat_dest']],
                lon=[rota['lon_origem'], rota['lon_dest']],
                line=dict(width=3, color='orange'),
                showlegend=False
            ))

    fig.update_layout(
        map=dict(style="carto-positron", center=dict(lat=40.21, lon=-8.41), zoom=11),
        margin={"r":0,"t":0,"l":0,"b":0}, height=700
    )
    st.plotly_chart(fig, width="stretch")

st.table(df_abrigos)