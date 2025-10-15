# 📊 Agente EDA (Exploração de Dados) – FastAPI

Um agente simples de **EDA (Exploratory Data Analysis)** que recebe um **CSV** ou **ZIP contendo CSVs**, 
executa análises comuns (descrição, distribuições, correlação, outliers e dispersão) e **gera gráficos automaticamente (PNG)**.  
Não usa OpenAI — **sem dependências de LLM** e **sem limite de cota**.

---

## 🚀 Como rodar

1) Crie e ative um ambiente virtual (opcional, mas recomendado):
```bash
python -m venv venv
# Windows
.\venv\Scripts\activate
# Linux/Mac
# source venv/bin/activate
```

2) Instale as dependências:
```bash
pip install -r requirements.txt
```

3) Rode o servidor:
```bash
uvicorn main:app --reload --port 8080
```

4) Abra a interface no navegador:
- Swagger UI: http://127.0.0.1:8080/docs

---

## 🧠 Como usar (Swagger → **Try it out**)

Endpoint: `POST /eda/`  
Campos:
- **file**: escolha um CSV diretamente **OU** um ZIP contendo 1+ CSVs.
- **pergunta** (texto livre, opcional): pode direcionar a análise. Exemplos:
  - `describe`
  - `distribuicao`
  - `correlacao`
  - `outliers`
  - `dispersao x=coluna_x y=coluna_y`
  - `topo coluna=VALOR NOTA FISCAL n=10`
  - `resumo` (mostra a memória de conclusões da requisição)

> Se não enviar `pergunta`, o agente executa um **pipeline automático** (describe + distribuições + correlação + outliers), e retorna links de gráficos.

---

## 🖼️ Saída (exemplo)
```json
{
  "ok": true,
  "mensagem": "EDA automática executada.",
  "graficos": [
    "/static/plots/hist_preco.png",
    "/static/plots/corr.png"
  ],
  "conclusoes": [
    "Distribuições calculadas para 5 colunas numéricas.",
    "Correlação forte entre A e B."
  ]
}
```

---

## 📁 Estrutura
```text
agent_eda.py       # Lógica de EDA (pandas + matplotlib)
main.py            # API FastAPI (upload, roteamento de perguntas, memória da requisição)
utils.py           # Utilitários (detectar CSV em ZIP, salvar arquivo, normalizar nomes)
static/plots/      # PNGs gerados em runtime
requirements.txt
.gitignore
README.md
```

---

## 🔒 Observações
- Os gráficos são gerados em `static/plots/` e **não são versionados** (ignorados no .gitignore).
- Não faz uso de nenhum serviço pago / chave de API.
- Foi pensado para arquivos **até dezenas de MB**; para arquivos muito grandes, considere chunking/pyarrow/dask.
