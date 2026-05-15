import os
import json
import pandas as pd
from dotenv import load_dotenv
from google import genai # Usando a biblioteca NOVA e correta

# 1. Carregar chave e configurar o cliente
load_dotenv()
api_key = os.environ.get("GOOGLE_API_KEY")

if not api_key:
    print("ERRO: Chave GOOGLE_API_KEY não encontrada no ficheiro .env")
    exit()

# Inicializar o cliente corretamente com a nova biblioteca
client = genai.Client(api_key=api_key)

print("🚨 SISTEMA TERRAGUARD INICIADO 🚨\n" + "-"*30)

# 2. Carregar os Inputs
with open('alerta_incendio.json', 'r', encoding='utf-8') as f:
    alerta_fogo = json.load(f)

df_populacao = pd.read_csv('populacao_sintetica.csv')
df_abrigos = pd.read_csv('abrigos.csv')

# ---------------------------------------------------------
# 🤖 AGENTE 1: COORDENADOR DE EVACUAÇÃO
# ---------------------------------------------------------
print(">> Agente 1 (Evacuação) a analisar o perímetro de perigo...")

prompt_agente1 = f"""
És um Agente de Evacuação de Emergência.
Recebeste este alerta de incêndio: {json.dumps(alerta_fogo)}

Aqui está a lista da população:
{df_populacao.to_string()}

A tua tarefa:
1. Identificar quem está a uma distância MENOR ou IGUAL ao 'raio_perigo_km' (10km) do alerta.
2. Escrever uma mensagem de SMS curta (máx 160 caracteres) para enviar a essas pessoas.
3. Retornar apenas um resumo claro de quantas pessoas estão em perigo, os seus nomes, e o texto do SMS.
"""

# Chamada com a sintaxe nova e o modelo atualizado
resposta_agente1 = client.models.generate_content(
    model='gemini-2.5-flash',
    contents=prompt_agente1
)

print("\n[DECISÃO DO AGENTE 1]:")
print(resposta_agente1.text)

# ---------------------------------------------------------
# 📦 AGENTE 2: GESTOR DE LOGÍSTICA
# ---------------------------------------------------------
print("\n" + "-"*30)
print(">> Agente 2 (Logística) a procurar abrigos seguros...")

prompt_agente2 = f"""
És um Agente de Logística de Emergência.
O Agente de Evacuação enviou-te este relatório: 
{resposta_agente1.text}

Aqui está a lista de abrigos disponíveis:
{df_abrigos.to_string()}

A tua tarefa:
1. Com base no número de pessoas que o Agente 1 identificou em perigo, escolhe o abrigo mais adequado (que tenha 'Seguro' como 'Sim' e camas suficientes).
2. Gera um relatório final de alocação confirmando o nome do abrigo escolhido, quantas camas foram reservadas e quantas sobram.
"""

# Chamada com a sintaxe nova e o modelo atualizado
resposta_agente2 = client.models.generate_content(
    model='gemini-2.5-flash',
    contents=prompt_agente2
)

print("\n[DECISÃO DO AGENTE 2]:")
print(resposta_agente2.text)
print("\n✅ PROCESSO AGÊNTICO CONCLUÍDO.")

# Guardar o output num ficheiro de texto (Regra do Defined Output)
with open("relatorio_alocacao_oficial.txt", "w", encoding="utf-8") as f:
    f.write("RELATÓRIO OFICIAL DE LOGÍSTICA - TERRAGUARD\n")
    f.write("="*40 + "\n")
    f.write(resposta_agente2.text)

print("📄 Ficheiro 'relatorio_alocacao_oficial.txt' gerado com sucesso na pasta!")