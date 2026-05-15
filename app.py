import os
import json
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from google import genai
from twilio.rest import Client as TwilioClient

# Configuração da Página
st.set_page_config(page_title="TerraGuard OS", page_icon="🚨", layout="wide")
load_dotenv()
client_gemini = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))

# def send_sms(message_text):
#     try:
#         twilio_client = TwilioClient(os.environ.get("TWILIO_ACCOUNT_SID"), os.environ.get("TWILIO_AUTH_TOKEN"))
#         message = twilio_client.messages.create(
#             body=message_text, from_=os.environ.get("TWILIO_PHONE_NUMBER"), to=os.environ.get("MY_PHONE_NUMBER")
#         )
#         return True, message.sid
#     except Exception as e:
#         return False, str(e)

# --- INTERFACE ---
st.title("🚨 SOS Agent: Resposta Agêntica Ativa")
st.markdown("---")

# Inputs simulados
with open('alerta_incendio.json', 'r', encoding='utf-8') as f:
    alerta_fogo = json.load(f)
df_populacao = pd.read_csv('populacao_sintetica.csv')
df_abrigos = pd.read_csv('abrigos.csv')

if st.button("🔥 EXECUTAR PROTOCOLO DE EMERGÊNCIA", type="primary", use_container_width=True):
    
    # AGENTE 1: APENAS IDENTIFICA QUEM ESTÁ EM PERIGO
    with st.spinner('Agente 1 (Radar) a localizar populações em risco...'):
        prompt1 = f"""
        Analisa este alerta: {json.dumps(alerta_fogo)}.
        Cruza com esta população: {df_populacao.to_string()}.
        Retorna apenas uma lista clara de quem está a <= 10km de distância e a zona onde eles se encontram atualmente.
        """
        resp1 = client_gemini.models.generate_content(model='gemini-2.5-flash', contents=prompt1)
    
    st.success("✅ Triagem Geográfica concluída (Agente 1).")
    st.info(f"**População Identificada:**\n{resp1.text}")

    # AGENTE 2: RESERVA ABRIGO, CALCULA ROTA E ESCREVE O SMS
    with st.spinner('Agente 2 (Logística, Roteamento e Segurança) a preparar o envio...'):
        prompt2 = f"""
        Recebeste a lista de pessoas em perigo do Agente 1: {resp1.text}
        Tens esta base de dados de abrigos: {df_abrigos.to_string()}
        Estradas cortadas: {alerta_fogo['estradas_cortadas_pela_GNR']}
        
        A tua tarefa:
        1. Escolhe o abrigo seguro e aloca as camas.
        2. Gera o SMS_FINAL seguindo exatamente este modelo:
        
        SMS_FINAL: Alerta [Nome]: Fogo a [Distância]km. Vá para [Abrigo] via rotas seguras. EVITE: [Estradas]. 
        KIT EMERGÊNCIA: Leve documentos, medicação, muda de roupa e carregador. 
        CASA: Feche janelas/portas e desligue o gás antes de sair!
        
        3. Mantém o SMS_FINAL o mais conciso possível para ser lido rapidamente.
        """
        resp2 = client_gemini.models.generate_content(model='gemini-2.5-flash', contents=prompt2)
    
    st.warning(f"**Plano de Logística e Rotas (Agente 2):**\n\n{resp2.text}")

    # EXTRAIR O SMS GERADO PARA ENVIAR
    texto_gerado = resp2.text
    sms_para_enviar = "ALERTA: Evacue imediatamente." # Fallback
    if "SMS_FINAL:" in texto_gerado:
        sms_para_enviar = texto_gerado.split("SMS_FINAL:")[1].strip()

    st.success(f"📱 **Pré-visualização do SMS a enviar:**\n{sms_para_enviar}")

    # ENVIO TWILIO (Descomentar para a Demo)
    # with st.spinner('A enviar rotas seguras por SMS...'):
    #     sucesso, resultado = send_sms(sms_para_enviar)
    # if sucesso:
    #     st.toast("SMS de Rota Enviado!", icon="📱")
    # else:
    #     st.error(f"Falha ao enviar SMS: {resultado}")
    
    st.info("📱 [MODO DE TESTE] Twilio desativado. O sistema enviaria a rota acima agora.")
    st.balloons()