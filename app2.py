import os
import json
import time
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from dotenv import load_dotenv
from google import genai

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="TerraGuard OS - GIS Edition", layout="wide", page_icon="🚨")
load_dotenv()

# Inicialização do Cliente Gemini 
# Usamos o 2.0-flash que é o mais estável para a biblioteca google-genai
MODEL_ID = 'gemini-2.0-flash' 
api_key = os.environ.get("GOOGLE_API_KEY")
client = genai.Client(api_key=api_key)

# --- CARREGAMENTO DE DADOS ---
with open('alerta_incendio.json', 'r', encoding='utf-8') as f:
    alerta_fogo = json.load(f)

# Coordenadas do Foco (Coimbra Norte)
lat_fogo, lon_fogo = 40.2350, -8.4100
df_pop = pd.read_csv('populacao_sintetica.csv')
df_abrigos = pd.read_csv('abrigos.csv')

# Cálculo de distância inicial (KM)
df_pop['Distancia_km'] = ((df_pop['Latitude'] - lat_fogo)**2 + (df_pop['Longitude'] - lon_fogo)**2)**0.5 * 111

# --- ESTADO DA SESSÃO ---
if 'rotas' not in st.session_state:
    st.session_state.rotas = []

# --- INTERFACE ---
st.title("🚨 TerraGuard: Gestão Geográfica Agêntica")
st.markdown("---")

col_map, col_ops = st.columns([2, 1])

with col_ops:
    st.subheader("🤖 Gestão de Evacuação")
    
    # Botão com a nova sintaxe width='stretch' para evitar avisos
    if st.button("🚀 EXECUTAR PROTOCOLO E TRAÇAR ROTAS", type="primary", width="stretch"):
        with st.spinner('Agentes a calcular alocação por lotação e rotas...'):
            
            # Prompt focado em Geometria e Lotação
            prompt = f"""
            Analisa as pessoas em risco: {df_pop[df_pop['Distancia_km'] <= 10].to_string()}
            Base de abrigos e Camas: {df_abrigos.to_string()}
            Estradas Cortadas: {alerta_fogo['estradas_cortadas_pela_GNR']}
            
            TAREFA:
            1. Aloca cada pessoa ao abrigo SEGURO mais próximo que ainda tenha camas (respeita a lotação).
            2. Gera uma rota direta (origem -> destino).
            3. Responde APENAS em JSON estruturado como este exemplo:
            {{
              "alocacoes": [
                {{
                  "nome": "Nome",
                  "lat_origem": 40.0, "lon_origem": -8.0,
                  "abrigo_destino": "Nome",
                  "lat_dest": 40.1, "lon_dest": -8.1,
                  "sms": "Mensagem curta de alerta com rota e kit"
                }}
              ]
            }}
            """
            
            try:
                # Chamada direta ao modelo 2.0
                response = client.models.generate_content(model=MODEL_ID, contents=prompt)
                
                # Limpeza do JSON
                json_text = response.text.replace('```json', '').replace('```', '').strip()
                dados = json.loads(json_text)
                st.session_state.rotas = dados['alocacoes']
                st.success("✅ Alocação concluída com sucesso!")
            except Exception as e:
                st.error(f"Erro na comunicação com o Agente: {e}")

    # Exibição dos Relatórios Individuais
    if st.session_state.rotas:
        st.markdown("### 📱 Alertas Enviados")
        for r in st.session_state.rotas:
            with st.expander(f"📍 {r['nome']} -> {r['abrigo_destino']}"):
                st.write(f"**SMS:** {r['sms']}")

with col_map:
    # Construção do Mapa com Plotly Graph Objects (go)
    fig = go.Figure()

    # 1. População (Pontos Azuis)
    fig.add_trace(go.Scattermapbox(
        lat=df_pop['Latitude'], lon=df_pop['Longitude'],
        mode='markers',
        marker=dict(size=10, color='blue'),
        text=df_pop['Nome'], name="Cidadãos"
    ))

    # 2. Abrigos (Pontos Verdes)
    fig.add_trace(go.Scattermapbox(
        lat=df_abrigos['Latitude'], lon=df_abrigos['Longitude'],
        mode='markers',
        marker=dict(size=18, color='green'),
        text=df_abrigos['Nome_Abrigo'], name="Abrigos (Seguros)"
    ))

    # 3. Fogo (Ponto Vermelho)
    fig.add_trace(go.Scattermapbox(
        lat=[lat_fogo], lon=[lon_fogo],
        mode='markers',
        marker=dict(size=30, color='red'),
        name="FOCO DE INCÊNDIO"
    ))

    # 4. Desenho das Linhas de Evacuação (Caminhos)
    if st.session_state.rotas:
        for rota in st.session_state.rotas:
            fig.add_trace(go.Scattermapbox(
                mode="lines+markers",
                lat=[rota['lat_origem'], rota['lat_dest']],
                lon=[rota['lon_origem'], rota['lon_dest']],
                line=dict(width=3, color='orange'),
                name=f"Rota: {rota['nome']}",
                showlegend=False
            ))

    # Configuração de Estilo do Mapa
    fig.update_layout(
        mapbox=dict(
            style="carto-positron", 
            center=dict(lat=40.21, lon=-8.41), 
            zoom=11
        ),
        margin={"r":0,"t":0,"l":0,"b":0}, 
        height=700, 
        showlegend=True
    )
    
    st.plotly_chart(fig, width="stretch")

# Tabela de Lotação Final
st.subheader("📊 Monitorização de Capacidade dos Abrigos")
st.table(df_abrigos)