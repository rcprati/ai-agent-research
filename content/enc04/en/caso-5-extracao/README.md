# Caso 5: extrair parâmetros de DFT com um modelo local

Seis trechos **sintéticos** de seções de métodos (`trechos/`), escritos para o exercício. Não são de artigos reais.

## Como rodar
1. Tenha o Ollama respondendo em `localhost:11434`: na sua máquina, ou por túnel até o pc_server:
   `ssh -N -L 11434:localhost:11434 pc_server`
2. Extraia (2 pedidos × raciocínio desligado/`high` em cada trecho):
   `python3 extrair.py qwen4 trechos resultados.jsonl`
   O raciocínio só existe em modelos que o têm; para outros, apague `"high"` da lista `THINK` no script.
3. Avalie contra o gabarito (download separado, `gabarito-extracao`):
   `python3 avaliar.py resultados.jsonl GABARITO.json`

O avaliador conta como erro também o texto a mais ("PBE (GGA)" em vez de "PBE"). Leia as linhas e separe erro de conteúdo de erro de formato.

**Não deixe o gabarito na pasta em que um agente trabalha.**
