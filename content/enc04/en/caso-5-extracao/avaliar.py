#!/usr/bin/env python3
"""Compara as extrações com o gabarito. Uso: python3 avaliar.py resultados.jsonl GABARITO.json"""
import json, re, sys
from collections import defaultdict

res = [json.loads(l) for l in open(sys.argv[1])]
gab = json.load(open(sys.argv[2]))
CAMPOS = ["code", "functional", "cutoff_eV", "kmesh", "force_tol_eV_A", "energy_tol_eV"]

def norm(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())

def confere(campo, esperado, obtido):
    """Devolve 'ok', 'inventado' (esperado null, veio valor), 'omitido' (esperado valor, veio null) ou 'errado'."""
    if esperado is None:
        return "ok" if obtido in (None, "") else "inventado"
    if obtido in (None, ""):
        return "omitido"
    if isinstance(esperado, (int, float)):
        try:
            return "ok" if abs(float(obtido) - esperado) <= 0.03 * abs(esperado) else "errado"
        except (TypeError, ValueError):
            return "errado"
    if campo == "kmesh":
        nums = re.findall(r"\d+", str(obtido))
        return "ok" if "x".join(nums) == esperado else "errado"
    e, o = norm(esperado), norm(obtido)
    if campo == "code" and e == "quantumespresso":
        return "ok" if o in ("quantumespresso", "qe", "pwscf") else "errado"
    return "ok" if e == o or (e in o and len(o) - len(e) <= 6) else "errado"

tot = defaultdict(lambda: defaultdict(int))
print("| Trecho | Pedido | Raciocínio | Acertos | Problemas | Tempo |")
print("|---|---|---|---|---|---|")
for r in res:
    g, s = gab[r["trecho"]], r["saida"]
    cond = (r["pedido"], str(r["think"]))
    probs, ok = [], 0
    for c in CAMPOS:
        v = confere(c, g[c], s.get(c))
        tot[cond][v] += 1
        if v == "ok":
            ok += 1
        else:
            probs.append(f"{c}: {v} ({s.get(c)!r}; certo {g[c]!r})")
    print(f"| {r['trecho']} | {r['pedido']} | {r['think']} | {ok}/6 | {'; '.join(probs) or '—'} | {r['wall_s']} s |")

print("\n| Pedido | Raciocínio | ok | errado | inventado | omitido | tempo médio |")
print("|---|---|---|---|---|---|---|")
for cond, t in tot.items():
    tempos = [r["wall_s"] for r in res if (r["pedido"], str(r["think"])) == cond]
    print(f"| {cond[0]} | {cond[1]} | {t['ok']}/36 | {t['errado']} | {t['inventado']} | {t['omitido']} | {sum(tempos)/len(tempos):.0f} s |")
