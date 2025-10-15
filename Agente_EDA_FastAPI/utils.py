import os, zipfile, tempfile, shutil
from typing import Optional, List
import pandas as pd

def save_upload_to_temp(upload_bytes, tmp_dir: str) -> str:
    """Salva bytes de upload em disco e retorna o caminho."""
    path = os.path.join(tmp_dir, "upload.bin")
    with open(path, "wb") as f:
        f.write(upload_bytes)
    return path

def extract_first_csv_from_zip(zip_path: str, tmp_dir: str) -> str:
    """Extrai um ZIP e retorna o caminho do primeiro CSV encontrado."""
    with zipfile.ZipFile(zip_path, "r") as z:
        z.extractall(tmp_dir)
    for root, _, files in os.walk(tmp_dir):
        for name in files:
            if name.lower().endswith(".csv"):
                return os.path.join(root, name)
    raise FileNotFoundError("Nenhum arquivo CSV encontrado no ZIP.")

def ensure_csv_path(file_path: str, tmp_dir: str) -> str:
    """
    Se for ZIP com CSV, retorna o CSV; se for CSV, retorna o próprio caminho.
    Caso contrário, lança erro.
    """
    lower = file_path.lower()
    if lower.endswith(".zip"):
        return extract_first_csv_from_zip(file_path, tmp_dir)
    elif lower.endswith(".csv"):
        return file_path
    raise ValueError("Formato não suportado. Envie um .csv ou .zip contendo CSV.")

def load_csv(csv_path: str) -> pd.DataFrame:
    """Tenta carregar um CSV com separadores e encodings comuns."""
    errs = []
    for sep in [",", ";", "\t", "|"]:
        for enc in ["utf-8", "latin1", "cp1252"]:
            try:
                df = pd.read_csv(csv_path, sep=sep, encoding=enc, low_memory=False)
                df = df.loc[:, ~df.columns.astype(str).str.contains("^Unnamed")]
                return df
            except Exception as e:
                errs.append((sep, enc, str(e)))
    raise RuntimeError(f"Falha ao ler CSV. Exemplos de erros: {errs[:3]}")
