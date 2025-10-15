from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import tempfile, os, shutil

from utils import ensure_csv_path, save_upload_to_temp, load_csv
from agent_eda import route_question

app = FastAPI(title="Agente EDA - CSV", description="EDA automática com pandas + matplotlib (sem OpenAI)")

# Monta estáticos
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def root():
    return {"mensagem": "API EDA ativa. Use POST /eda/ (via Swagger /docs)."}

@app.post("/eda/")
async def eda(file: UploadFile = File(...), pergunta: str = Form(default="auto")):
    tmp_dir = tempfile.mkdtemp()
    plots_dir = os.path.join("static", "plots")
    os.makedirs(plots_dir, exist_ok=True)

    try:
        # Salvar upload em disco
        saved_path = save_upload_to_temp(await file.read(), tmp_dir)

        # Achar/garantir CSV
        csv_path = ensure_csv_path(saved_path, tmp_dir)

        # Carregar DataFrame
        df = load_csv(csv_path)

        # Out dir (por requisição, para não colidir)
        req_dir = os.path.join(plots_dir, os.path.basename(tmp_dir))
        os.makedirs(req_dir, exist_ok=True)

        # Rodar pergunta
        result = route_question(df, pergunta, req_dir)

        # Converter paths absolutos -> URLs /static/...
        def to_url(p):
            p = os.path.abspath(p)
            static_abs = os.path.abspath("static")
            if p.startswith(static_abs):
                return "/static/" + os.path.relpath(p, static_abs).replace("\\", "/")
            return p

        result["graficos"] = [to_url(p) for p in result.get("graficos", [])]
        return JSONResponse(result)

    except Exception as e:
        return JSONResponse({"ok": False, "mensagem": f"Erro ao processar: {e}"}, status_code=400)
    finally:
        # Mantemos os PNGs em static/plots, mas limpamos os temporários de upload
        shutil.rmtree(tmp_dir, ignore_errors=True)
