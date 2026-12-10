#!/usr/bin/env python3
"""Mede desempenho de um modelo no Ollama local: carga, prefill e geração, por tamanho de contexto.
Uso: python3 bench.py MODELO [saida.jsonl]"""
import json, random, subprocess, sys, time, urllib.request

MODEL = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else f"bench-{MODEL.replace(':', '_')}.jsonl"
API = "http://localhost:11434"

FUNC = ["PBE", "PBEsol", "SCAN", "HSE06", "B3LYP", "r2SCAN"]
CODES = ["VASP", "Quantum ESPRESSO", "CP2K", "ORCA", "GPAW"]
ELEM = ["Cu", "Al", "Pt", "Ni", "Fe", "Ti", "Si", "Ga", "N", "O"]

def paragraph(rng):
    e1, e2 = rng.sample(ELEM, 2)
    return (f"Os cálculos para o sistema {e1}{e2} foram feitos com o código {rng.choice(CODES)} "
            f"e o funcional {rng.choice(FUNC)}. A energia de corte foi de {rng.choice([400, 450, 500, 520, 600])} eV "
            f"e a zona de Brillouin foi amostrada com uma malha {rng.randint(3,12)}x{rng.randint(3,12)}x{rng.randint(1,8)}. "
            f"O critério de convergência eletrônica foi de 1e-{rng.randint(5,8)} eV e as forças foram relaxadas até "
            f"{rng.choice([0.01, 0.02, 0.05])} eV/Å. A constante de rede obtida foi {rng.uniform(3,6):.3f} Å, "
            f"em acordo com o experimento ({rng.uniform(3,6):.3f} Å). ")

def make_text(target_tokens, seed):
    rng = random.Random(seed)
    parts, approx = [], 0
    while approx < target_tokens:
        p = paragraph(rng); parts.append(p); approx += len(p) / 3.2  # ~3,2 caracteres por token em pt
    return "".join(parts)

def call(prompt, num_ctx, num_predict=300):
    body = {"model": MODEL, "prompt": prompt, "stream": False,
            "options": {"num_ctx": num_ctx, "temperature": 0, "num_predict": num_predict, "seed": 1}}
    req = urllib.request.Request(f"{API}/api/generate", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=3600) as r:
        d = json.load(r)
    d["wall_s"] = time.time() - t0
    return d

def ps():
    try:
        return json.load(urllib.request.urlopen(f"{API}/api/ps"))
    except Exception as e:
        return {"erro": str(e)}

def gpu_mem():
    try:
        return subprocess.run(["nvidia-smi", "--query-gpu=memory.used,utilization.gpu", "--format=csv,noheader"],
                              capture_output=True, text=True).stdout.strip()
    except Exception as e:
        return str(e)

# (num_ctx, tamanho aproximado do texto em tokens)
CASES = [(4096, 3000), (16384, 14000), (32768, 26000)]
if len(sys.argv) > 3:
    CASES = [c for c in CASES if c[0] >= int(sys.argv[3])]
with open(OUT, "a") as f:
    for num_ctx, ntok in CASES:
        for rep in range(2):  # rep 0 inclui a carga do modelo com este num_ctx
            text = make_text(ntok, seed=1000 * num_ctx + rep)
            prompt = (f"[execução {num_ctx}-{rep}-{time.time()}]\n" + text +
                      "\n\nListe, em JSON, os funcionais e códigos citados no texto acima e quantas vezes cada um aparece.")
            d = call(prompt, num_ctx)
            p = ps()
            m = next((x for x in p.get("models", []) if x.get("name", "").startswith(MODEL.split(":")[0])), {})
            size, vram = m.get("size", 0), m.get("size_vram", 0)
            row = {
                "model": MODEL, "num_ctx": num_ctx, "rep": rep,
                "load_s": d.get("load_duration", 0) / 1e9,
                "prompt_tokens": d.get("prompt_eval_count"),
                "prefill_tok_s": d.get("prompt_eval_count", 0) / max(d.get("prompt_eval_duration", 1) / 1e9, 1e-9),
                "gen_tokens": d.get("eval_count"),
                "gen_tok_s": d.get("eval_count", 0) / max(d.get("eval_duration", 1) / 1e9, 1e-9),
                "wall_s": d["wall_s"],
                "model_mem_gb": size / 1e9, "vram_gb": vram / 1e9,
                "pct_gpu": round(100 * vram / size, 1) if size else None,
                "nvidia_smi": gpu_mem(),
            }
            print(json.dumps(row, ensure_ascii=False), flush=True)
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
