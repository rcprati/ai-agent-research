# Desempenho de modelos locais no pc_server (2026-12-10)

Máquina: pc_server, RTX 4070 Ti (12 GB), i7-12700F (20 threads), 62 GB de RAM. Ollama 0.40.21.
Script: `bench.py` (API `/api/generate`, temperatura 0, 300 tokens gerados, texto sintético de métodos de DFT).
Dados brutos: `bench-resultados.jsonl`. Cada contexto foi rodado duas vezes; a tabela usa a segunda (modelo já carregado).

| Modelo | Memória | Na GPU | Contexto | Tokens do prompt | Leitura (tok/s) | Geração (tok/s) | Tempo total |
|---|---|---|---|---|---|---|---|
| qwen4 (Q4_K_M, `ollama show`: 56,4B; *thinking* padrão `high`) | 24 GB | ~40% | 4k | 3,5k | 149 | 43 | 30 s |
| | | | 16k | 15,6k | 144 | 43 | 115 s |
| | | | 32k | 28,9k | 141 | 41 | 213 s |
| gemma3:12b | 8 GB | 100% | 4k | 3,2k | 2.589 | 51 | 7 s |
| | | | 16k | 14,5k | 3.429 | 47 | 12 s |
| | | | 32k | 26,9k | 3.412 | 44 | 12 s |

Carga a frio: qwen4 52 s; gemma3:12b 27 s. Trocar o `num_ctx` recarrega o modelo (~9–10 s).

## Observações
- No qwen4, a geração é rápida (~42 tok/s, o MoE ativa poucos parâmetros), mas a leitura do prompt é ~24× mais lenta que a do gemma3:12b, porque 60% do modelo fica na CPU. Num artigo inteiro (~15k tokens) são ~2 min só para ler.
- Os 300 tokens gerados pelo qwen4 foram, em boa parte, raciocínio (*thinking*): numa extração real a resposta virá depois dele. Testar `think` baixo ou desligado.
- Discrepância a entender: download de 36 GB, mas 24 GB carregados; `ollama show` diz 56,4B, os blogs dizem 35B-A3B.
- Primeira tentativa a 32k falhou (HTTP 400): o texto passou de 32.768 tokens. Corrigido reduzindo o texto.

## Qwen 4 da Unsloth, UD-IQ1_M (2026-12-11)
Arquivos `UD-IQ1_M` de huggingface.co/unsloth/Qwen4-35B-A3B-GGUF, juntados com `llama-gguf-split --merge` e importados com `ollama create` (mesmos RENDERER/PARSER do `qwen4`). Camadas em IQ1_M; tabela n-gram em IQ4_NL. Dados: `bench-unsloth.jsonl`.

| Contexto | Tokens | Na GPU | Leitura (tok/s) | Geração (tok/s) | Tempo total |
|---|---|---|---|---|---|
| 4k | 3,5k | 100% (10 GB) | 3.191 | 111 | 4 s |
| 16k | 15,5k | 100% (10 GB) | 3.355 | 107 | 8 s |
| 32k | 28,9k | 47% (22 GB) | 3.117 | 100 | 13 s |
