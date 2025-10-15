import os, io, numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")  # backend headless
import matplotlib.pyplot as plt

from typing import Dict, Any, List

def _save_current_fig(out_path: str) -> str:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close()
    return out_path

def plot_histograms(df: pd.DataFrame, out_dir: str, max_cols: int = 8) -> List[str]:
    paths = []
    nums = df.select_dtypes(include="number").columns.tolist()[:max_cols]
    for col in nums:
        plt.figure()
        df[col].dropna().hist(bins=30)
        plt.title(f"Distribuição: {col}")
        plt.xlabel(col); plt.ylabel("Frequência")
        p = os.path.join(out_dir, f"hist_{col}.png")
        _save_current_fig(p)
        paths.append(p)
    return paths

def plot_correlation(df: pd.DataFrame, out_path: str) -> str:
    nums = df.select_dtypes(include="number")
    if nums.shape[1] < 2:
        raise ValueError("Menos de 2 colunas numéricas para correlação.")
    corr = nums.corr(numeric_only=True)
    plt.figure(figsize=(6,5))
    plt.imshow(corr, interpolation="nearest")
    plt.title("Matriz de Correlação")
    plt.colorbar()
    plt.xticks(range(corr.shape[1]), corr.columns, rotation=90)
    plt.yticks(range(corr.shape[1]), corr.columns)
    return _save_current_fig(out_path)

def plot_scatter(df: pd.DataFrame, x: str, y: str, out_path: str) -> str:
    if x not in df.columns or y not in df.columns:
        raise ValueError("Colunas informadas não existem no dataset.")
    plt.figure()
    plt.scatter(df[x], df[y], s=10, alpha=0.7)
    plt.xlabel(x); plt.ylabel(y); plt.title(f"Dispersão: {x} vs {y}")
    return _save_current_fig(out_path)

def plot_box_numeric(df: pd.DataFrame, out_dir: str, max_cols: int = 6) -> List[str]:
    paths = []
    nums = df.select_dtypes(include="number").columns.tolist()[:max_cols]
    for col in nums:
        plt.figure()
        plt.boxplot(df[col].dropna(), vert=True, labels=[col])
        plt.title(f"Outliers (Boxplot): {col}")
        p = os.path.join(out_dir, f"box_{col}.png")
        _save_current_fig(p)
        paths.append(p)
    return paths

def describe_basic(df: pd.DataFrame) -> str:
    buf = io.StringIO()
    info = []
    info.append(f"Linhas: {df.shape[0]} | Colunas: {df.shape[1]}")
    nums = df.select_dtypes(include='number').columns.tolist()
    cats = df.select_dtypes(exclude='number').columns.tolist()
    info.append(f"Numéricas: {len(nums)} -> {nums[:12]}")
    info.append(f"Categóricas: {len(cats)} -> {cats[:12]}")
    desc = df.describe(include='all', datetime_is_numeric=True).transpose()
    buf.write("\n".join(info))
    buf.write("\n\n=== DESCRIBE ===\n")
    buf.write(desc.to_string(max_cols=12, max_rows=30))
    return buf.getvalue()

def top_values(df: pd.DataFrame, col: str, n: int = 10) -> str:
    if col not in df.columns:
        raise ValueError("Coluna não existe para 'topo'.")
    vc = df[col].value_counts(dropna=False).head(n)
    return f"Top {n} valores em '{col}':\n" + vc.to_string()

def route_question(df: pd.DataFrame, pergunta: str, out_dir: str) -> Dict[str, Any]:
    p = (pergunta or "").lower().strip()
    graficos: List[str] = []
    conclusoes: List[str] = []
    mensagens: List[str] = []

    try:
        if p == "" or p in ["auto", "automatica", "automático"]:
            mensagens.append("EDA automática executada: describe + hist + correlação + boxplots.")
            mensagens.append(describe_basic(df))

            graficos += plot_histograms(df, out_dir)
            try:
                graficos.append(plot_correlation(df, os.path.join(out_dir, "correlacao.png")))
                conclusoes.append("Matriz de correlação gerada para colunas numéricas.")
            except Exception as e:
                mensagens.append(f"[Aviso] Correlação: {e}")

            graficos += plot_box_numeric(df, out_dir)
            conclusoes.append("Boxplots gerados para avaliar outliers.")
            return {"ok": True, "mensagem": "EDA automática executada.", "graficos": graficos, "conclusoes": conclusoes, "texto": "\n".join(mensagens)}

        if p.startswith("describe"):
            mensagens.append(describe_basic(df))
            return {"ok": True, "mensagem": "Describe gerado.", "graficos": graficos, "conclusoes": conclusoes, "texto": "\n".join(mensagens)}

        if p.startswith("distrib"):
            graficos += plot_histograms(df, out_dir)
            conclusoes.append("Distribuições geradas para colunas numéricas (amostra).")
            return {"ok": True, "mensagem": "Distribuições geradas.", "graficos": graficos, "conclusoes": conclusoes}

        if p.startswith("correl"):
            graficos.append(plot_correlation(df, os.path.join(out_dir, "correlacao.png")))
            conclusoes.append("Matriz de correlação gerada.")
            return {"ok": True, "mensagem": "Correlação gerada.", "graficos": graficos, "conclusoes": conclusoes}

        if p.startswith("outlier") or p.startswith("box"):
            graficos += plot_box_numeric(df, out_dir)
            conclusoes.append("Boxplots gerados para avaliação de outliers.")
            return {"ok": True, "mensagem": "Boxplots gerados.", "graficos": graficos, "conclusoes": conclusoes}

        if p.startswith("dispers") or p.startswith("scatter"):
            x = y = None
            parts = p.replace(",", " ").split()
            for token in parts:
                if token.startswith("x="):
                    x = token.split("=",1)[1]
                if token.startswith("y="):
                    y = token.split("=",1)[1]
            if not x or not y:
                raise ValueError("Informe como: dispersao x=COLUNA_X y=COLUNA_Y")
            graficos.append(plot_scatter(df, x, y, os.path.join(out_dir, f"disp_{x}_vs_{y}.png")))
            conclusoes.append(f"Gráfico de dispersão gerado para {x} vs {y}.")
            return {"ok": True, "mensagem": "Dispersão gerada.", "graficos": graficos, "conclusoes": conclusoes}

        if p.startswith("topo"):
            col = None; n = 10
            parts = p.replace(",", " ").split()
            for token in parts:
                if token.startswith("coluna=") or token.startswith("col="):
                    col = token.split("=",1)[1]
                if token.startswith("n="):
                    try:
                        n = int(token.split("=",1)[1])
                    except:
                        pass
            if not col:
                raise ValueError("Informe como: topo coluna=NOME_DA_COLUNA n=10")
            mensagens.append(top_values(df, col, n))
            return {"ok": True, "mensagem": "Top valores gerado.", "graficos": graficos, "conclusoes": conclusoes, "texto": "\n".join(mensagens)}

        if p.startswith("resumo"):
            return {"ok": True, "mensagem": "Resumo solicitado (use o campo 'conclusoes' da última resposta).", "graficos": graficos, "conclusoes": conclusoes}

        mensagens.append("Comando não reconhecido. Use: describe | distribuicao | correlacao | outliers | dispersao x=.. y=.. | topo coluna=.. n=.. | auto")
        return {"ok": False, "mensagem": "\n".join(mensagens), "graficos": graficos, "conclusoes": conclusoes}

    except Exception as e:
        return {"ok": False, "mensagem": f"Erro: {e}", "graficos": graficos, "conclusoes": conclusoes}
