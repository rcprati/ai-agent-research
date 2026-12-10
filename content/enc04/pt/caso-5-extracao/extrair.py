#!/usr/bin/env python3
"""Extrai parâmetros de DFT de trechos de métodos com um modelo do Ollama (saída estruturada).
Uso: python3 extrair.py MODELO PASTA_TRECHOS saida.jsonl
Roda 2 pedidos (restrito, reescrito) x 2 modos de raciocínio (desligado, high) em cada trecho."""
import json, pathlib, sys, time, urllib.request

MODEL, PASTA, OUT = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3]
API = "http://localhost:11434/api/chat"

num_or_null = {"type": ["number", "null"]}
str_or_null = {"type": ["string", "null"]}
SCHEMA = {
    "type": "object",
    "properties": {
        "code": str_or_null, "functional": str_or_null, "cutoff_eV": num_or_null,
        "kmesh": str_or_null, "force_tol_eV_A": num_or_null, "energy_tol_eV": num_or_null,
    },
    "required": ["code", "functional", "cutoff_eV", "kmesh", "force_tol_eV_A", "energy_tol_eV"],
}

PEDIDOS = {
    "restrito": "Extraia os parâmetros computacionais do texto abaixo em JSON.\n\n{texto}",
    "reescrito": (
        "Extraia do trecho abaixo os parâmetros da OTIMIZAÇÃO DE GEOMETRIA feita NESTE trabalho.\n"
        "Regras:\n"
        "1. Use só o que o texto diz. Se um parâmetro não aparece, use null: não invente nem use valores padrão.\n"
        "2. Ignore valores de trabalhos citados.\n"
        "3. Se houver mais de um cálculo (por exemplo, bandas e otimização), use os da otimização.\n"
        "4. Converta: corte de energia para eV, critério de força para eV/Å, critério de energia (autoconsistência) para eV. "
        "1 Ry = 13,6057 eV; 1 Ha = 27,2114 eV; 1 bohr = 0,529177 Å.\n"
        "5. Malha de k-pontos no formato 'AxBxC' (só o ponto Gama = '1x1x1').\n"
        "Campos: code, functional, cutoff_eV, kmesh, force_tol_eV_A, energy_tol_eV.\n\n"
        "Trecho:\n{texto}"
    ),
}
THINK = [False, "high"]

with open(OUT, "a") as f:
    for trecho in sorted(PASTA.glob("*.txt")):
        texto = trecho.read_text()
        for nome, modelo_pedido in PEDIDOS.items():
            for think in THINK:
                body = {"model": MODEL, "stream": False, "think": think, "format": SCHEMA,
                        "messages": [{"role": "user", "content": modelo_pedido.format(texto=texto)}],
                        "options": {"temperature": 0, "seed": 1, "num_ctx": 8192}}
                req = urllib.request.Request(API, data=json.dumps(body).encode(),
                                             headers={"Content-Type": "application/json"})
                t0 = time.time()
                with urllib.request.urlopen(req, timeout=3600) as r:
                    d = json.load(r)
                msg = d.get("message", {})
                try:
                    saida = json.loads(msg.get("content", ""))
                except json.JSONDecodeError:
                    saida = {"_erro_json": msg.get("content", "")}
                row = {"model": MODEL, "trecho": trecho.stem, "pedido": nome, "think": think,
                       "saida": saida, "thinking_chars": len(msg.get("thinking") or ""),
                       "gen_tokens": d.get("eval_count"), "wall_s": round(time.time() - t0, 1)}
                print(json.dumps(row, ensure_ascii=False), flush=True)
                row["thinking"] = msg.get("thinking")
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
