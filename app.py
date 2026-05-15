import os
import json
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from google import genai

# Configuração da Página da Interface
st.set_page_config(page_title="TerraGuard OS", page_icon="🚨", layout="wide")

# 1. Carregar chave e cliente
load_dotenv()
api_key = os.environ.get("GOOGLE_API_KEY")
if not api_key:
    st.error("ERRO: Chave GOOGLE_API_KEY não encontrada no ficheiro .env")
    st.stop()

client = genai.Client(api_key=api_key)

# 2. Interface de Utilizador (UI)
st.title("🚨 TerraGuard: Sistema de Resposta Agêntica")
st.write("Monitorização de Catástrofes em Tempo Real")
st.markdown("---")

# Carregar Dados
with open('alerta_incendio.json', 'r', encoding='utf-8') as f:
    alerta_fogo = json.load(f)
df_populacao = pd.read_csv('populacao_sintetica.csv')
df_abrigos = pd.read_csv('abrigos.csv')

# Mostrar os dados de Input na Interface (O Júri adora ver isto)
col1, col2 = st.columns(2)
with col1:
    st.subheader("Gatilho (Sensor IoT)")
    st.json(alerta_fogo)
with col2:
    st.subheader("Base de Dados de Abrigos")
    st.dataframe(df_abrigos)

st.markdown("---")

# O Botão que inicia a magia
if st.button("🔥 INICIAR PROTOCOLO DE EVACUAÇÃO (AGENTES IA)", type="primary", use_container_width=True):
    
    with st.spinner('Agente de Evacuação a analisar o perímetro...'):
        prompt_agente1 = f"""
        És um Agente de Evacuação de Emergência.
        Recebeste este alerta: {json.dumps(alerta_fogo)}
        População: {df_populacao.to_string()}
        Tarefa: Identificar quem está a <= 10km do alerta. Retornar nomes, número de pessoas e texto para SMS de evacuação (máx 160 char).
        """
        resposta_agente1 = client.models.generate_content(model='gemini-2.5-flash', contents=prompt_agente1)
    
    st.success("✅ Agente 1 concluiu a triagem de evacuação!")
    st.info(f"**Relatório do Agente 1:**\n\n{resposta_agente1.text}")
    
    with st.spinner('Agente de Logística a reservar abrigos...'):
        prompt_agente2 = f"""
        És um Agente de Logística de Emergência.
        Relatório do Agente 1: {resposta_agente1.text}
        Abrigos: {df_abrigos.to_string()}
        Tarefa: Escolher abrigo Seguro com camas suficientes. Gerar relatório de alocação (nome do abrigo, camas reservadas, camas sobrantes).
        """
        resposta_agente2 = client.models.generate_content(model='gemini-2.5-flash', contents=prompt_agente2)

    st.success("✅ Agente 2 concluiu a reserva de logística!")
    st.warning(f"**Relatório Oficial de Alocação (Agente 2):**\n\n{resposta_agente2.text}")
    
    st.balloons() # Efeito visual festivo no fim para a Demo!