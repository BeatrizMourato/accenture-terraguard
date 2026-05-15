import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# 1. Carrega a chave do ficheiro .env
load_dotenv()

# 2. Verifica se a chave foi carregada corretamente
if not os.environ.get("GOOGLE_API_KEY"):
    print("Erro: Chave API não encontrada!")
else:
    print("Chave API carregada com sucesso!")

# 3. Inicializa o LLM (Vamos usar o Gemini 1.5 Flash por ser muito rápido e ótimo para agentes)
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    temperature=0.1 # Temperatura baixa (0.1) para o modelo ser focado e lógico, ideal para logística!
)

# 4. Faz um teste rápido
resposta = llm.invoke("Diz-me apenas 'Sistema Operacional!' se me estiveres a ouvir.")
print("Resposta do Gemini:", resposta.content)