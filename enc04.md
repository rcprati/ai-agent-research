---
theme: seriph
title: Modelos locais — Aula 4
info: |
  Ferramentas de IA para código na pesquisa.
  Aula 4: rodar modelos na própria máquina (ou na do laboratório), com os mesmos cuidados.
class: text-center
highlighter: shiki
drawings:
  persist: false
transition: slide-left
mdc: true
colorSchema: light
fonts:
  sans: 'Inter'
---

# Modelos locais

### Aula 4 · Rodar na máquina do laboratório, com os mesmos cuidados

<div class="pt-10 opacity-70 text-sm">
Ferramentas de IA para código na pesquisa
</div>

<!--
Boas-vindas. Retomar a tarefa da Aula 3 (revisor num resultado próprio, pedido reescrito).
-->

---

# Roteiro de hoje

<div class="mt-6 text-lg leading-10">

1. **Retorno** da tarefa
2. **Por que** rodar um modelo localmente, e o que isso **não** resolve
3. **O que cabe** em cada máquina: parâmetros, quantização e memória
4. **As ferramentas:** Ollama e agentes que usam o modelo local
5. **Como esta aula foi preparada:** um agente na nuvem dirigindo o modelo local
6. **Um teste de desempenho** no pc_server
7. **Caso 5:** extrair parâmetros de artigos com um modelo local
8. **Rastreabilidade:** o que registrar

</div>

---

# Retorno da tarefa

<div class="mt-4 text-lg leading-9">

- Você **usou o revisor** num resultado seu? Ele acertou, errou ou exagerou?
- Trouxe um **pedido reescrito**? O que mudou no comportamento do agente?
- Algum **resumo de passagem** ou `AGENTS.md` que funcionou?

</div>

<div class="mt-4 text-sm opacity-60">
Dois ou três relatos curtos. Guarde os pedidos: vamos reusar a ideia do pedido reescrito no caso de hoje.
</div>

---

# Por que rodar localmente

<div class="grid grid-cols-2 gap-6 mt-2 text-base leading-8">
<div>

- **Privacidade:** os dados **não saem** da máquina (ou da rede da universidade)
- **Custo:** sem assinatura nem cobrança por token; o custo é o hardware e a energia
- **Sem internet** e sem limite de uso
- **Versão congelada:** o modelo não muda sem você saber. Bom para **reprodutibilidade**

</div>
<div class="p-4 rounded-xl bg-red-50 text-sm leading-7">

**O que rodar localmente não resolve**

- **Qualidade:** um modelo que cabe numa GPU de laboratório é menor que os modelos de fronteira. As falhas silenciosas **continuam**, e tendem a aumentar
- **Segurança:** um agente local ainda **executa comandos** na sua máquina
- **Verificação:** pedido bem escrito e revisor valem **ainda mais**

</div>
</div>

---

# O que cabe em cada máquina

<div class="grid grid-cols-2 gap-6 mt-2 text-base leading-8">
<div>

**Regra de bolso**

memória ≈ parâmetros × bits ÷ 8 + contexto

- 12B em 4 bits ≈ 6–8 GB
- 35B em 4 bits ≈ 20–25 GB
- O **contexto** (texto lido) também ocupa memória e cresce com o tamanho do documento

</div>
<div class="p-4 rounded-xl bg-slate-100 text-sm leading-7">

**Se o modelo não cabe na GPU**

O Ollama divide: parte das camadas na GPU, parte na **CPU e RAM**. Funciona, mas fica mais lento.

**Quantização:** guardar os pesos em 4 ou 8 bits em vez de 16. Ocupa ¼ ou ½ da memória e perde um pouco de qualidade. `Q4_K_M` é o padrão comum.

</div>
</div>

---

# Modelos "MoE": total × ativo

<div class="mt-2 text-base leading-8">

Um modelo de **mistura de especialistas** (MoE) tem muitos parâmetros, mas usa só uma parte deles em cada token.

- **Qwen4-35B-A3B:** ~35B parâmetros no total, **~3B ativos** por token
- Precisa de memória para **todos** (24 GB carregados no nosso teste), mas calcula como um modelo pequeno
- Por isso continua usável mesmo com boa parte **fora da GPU**

</div>

<div class="mt-4 p-3 rounded-xl bg-amber-50 border border-amber-200 text-sm leading-6">
<b>Por que o <code>ollama show</code> diz 56,4B?</b> Além dos 35B, o Qwen 4 tem uma <b>tabela n-gram de ~20B</b> números: uma tabela de consulta, só lida, que fica no SSD. No <code>qwen4</code> do Ollama ela está em Q5_0 (~14 GB): por isso o download tem 36 GB, mas só 24 GB vão para a memória.
</div>

---

# As ferramentas

<div class="grid grid-cols-2 gap-5 mt-1 text-sm leading-7">
<div>

**Servidor de modelos**
- **Ollama:** linha de comando + API em `localhost:11434`

**Agentes que usam o servidor**
- **OpenCode**, **Aider**, **Continue** (VS Code)
- Precisam de um modelo com **chamada de ferramentas** (`tools` no `ollama show`)

</div>
<div class="p-3 rounded-xl bg-slate-100 text-xs leading-5">

**Comandos básicos**

```bash
ollama pull qwen4   # baixa
ollama show qwen4   # detalhes
ollama run qwen4    # conversa
ollama ps           # % na GPU
```

**Usar a GPU do laboratório do seu notebook**

```bash
ssh -N -L 11434:localhost:11434 pc_server
```

O notebook enxerga o Ollama do pc_server como se fosse local. Os dados ficam na rede da universidade.

</div>
</div>

---

# Como esta aula foi preparada

<div class="grid grid-cols-2 gap-5 mt-1 text-sm leading-6">
<div>

O professor conversou com um agente **na nuvem** (Claude Code), em português:

> Por favor, lance o modelo qwen4 no pc_server

> Sim, seguir

O agente, por **SSH no pc_server**:
<span class="text-xs opacity-70">(pré-requisito: o acesso ao pc_server precisa estar configurado na sua máquina local, por exemplo em <code>~/.ssh/config</code> com chave, sem senha a digitar)</span>

1. conferiu a GPU, a memória e a versão do Ollama (já instalado; usar não exige `sudo`)
2. baixou o `qwen4` e rodou o teste de desempenho
3. escreveu os 6 trechos e o gabarito, mandou **só os trechos** ao pc_server, rodou a extração e avaliou

</div>
<div>

<div class="p-3 rounded-xl bg-slate-100 text-xs leading-5 font-mono text-center">
você → Claude Code (nuvem) → ssh → pc_server: Ollama + qwen4
</div>

<div class="mt-3 p-3 rounded-xl bg-red-50 text-xs leading-5">

**O que passou pela nuvem:** os pedidos, os comandos, os trechos (que o próprio agente escreveu) e **tudo o que o qwen4 respondeu**, porque o agente leu as saídas para avaliá-las.

</div>

<div class="mt-2 p-3 rounded-xl bg-amber-50 border border-amber-200 text-xs leading-5">

Aqui não havia problema: os dados eram **sintéticos**. Com dados sensíveis, esse arranjo **não protege nada**: o modelo roda no pc_server, mas quem lê os dados e as respostas é o agente na nuvem. Nesse caso, o **agente também** precisa rodar localmente.

</div>
</div>
</div>

---

# A máquina do teste: pc_server

<div class="grid grid-cols-2 gap-6 mt-4 text-base leading-8">
<div>

- GPU **RTX 4070 Ti, 12 GB**
- CPU i7-12700F, 20 threads
- **62 GB** de RAM
- Ollama 0.40.21

</div>
<div class="text-sm leading-7">

**Comparamos três modelos**

| Modelo | Memória | Na GPU |
|---|---|---|
| `gemma3:12b` | 8 GB | 100% |
| `qwen4` (Ollama, Q4_K_M) | 24 GB | ~40% |
| Qwen 4, Unsloth UD-IQ1_M | 10 GB | 100% |

O mesmo Qwen 4, quantizado em ~1 bit pela Unsloth, cabe inteiro na GPU.

</div>
</div>

---

# O teste de desempenho

<style>
td, th { padding-top: 0.3rem !important; padding-bottom: 0.3rem !important; }
</style>

<div class="text-xs">

| Modelo | Contexto | Tokens lidos | Leitura (tok/s) | Geração (tok/s) | Tempo total |
|---|---|---|---|---|---|
| qwen4 | 4k | 3,5k | 149 | 43 | 30 s |
| qwen4 | 16k | 15,6k | 144 | 43 | 115 s |
| qwen4 | 32k | 28,9k | 141 | 41 | 213 s |
| gemma3:12b | 4k | 3,2k | 2.589 | 51 | 7 s |
| gemma3:12b | 16k | 14,5k | 3.429 | 47 | 12 s |
| gemma3:12b | 32k | 26,9k | 3.412 | 44 | 12 s |
| Qwen 4 Unsloth ~1 bit | 4k | 3,5k | 3.191 | 111 | 4 s |
| Qwen 4 Unsloth ~1 bit | 16k | 15,5k | 3.355 | 107 | 8 s |
| Qwen 4 Unsloth ~1 bit | 32k | 28,9k | 3.117 | 100 | 13 s |

</div>

<div class="mt-2 text-xs opacity-70 leading-5">
Texto sintético; modelo já carregado (segunda execução de cada linha). Carga a frio: qwen4 52 s, gemma3 27 s. A 32k, a Unsloth passa a ficar 47% na GPU. Script e dados brutos nos downloads.
</div>

---

# O que a tabela mostra

<div class="mt-2 text-base leading-8">

- **Gerar** não é o problema: ~42 tokens/s no qwen4 e no Gemma (o MoE calcula pouco por token)
- **Ler** é o gargalo: o qwen4 lê **~24 vezes mais devagar**, porque a maior parte dele está na CPU. Um artigo inteiro (~15k tokens) leva **~2 min**
- O **mesmo Qwen 4 em ~1 bit** cabe na GPU: lê **~23×** e gera **~2,5×** mais rápido. O mesmo artigo sai em **~8 s**

</div>

<div class="mt-4 p-3 rounded-xl bg-blue-50 border border-blue-200 text-sm text-center leading-6">
Caber na GPU muda tudo. A pergunta é <b>quanta qualidade</b> a quantização agressiva custa, e isso só se responde <b>testando na sua tarefa</b> (adiante).
</div>

---

# Caso 5: extrair parâmetros de artigos

<div class="grid grid-cols-2 gap-5 mt-1 text-sm leading-6">
<div>

**A tarefa**

Ler a seção de métodos de um artigo de DFT e devolver, em JSON, os parâmetros da **otimização de geometria**:

- código e funcional
- energia de corte (eV)
- malha de k-pontos
- critério de força (eV/Å) e de energia (eV)

Saída **estruturada**: o Ollama recebe um JSON Schema e só devolve JSON válido.

</div>
<div class="p-3 rounded-xl bg-slate-100 text-xs leading-5">

**Os dados**

**6 trechos sintéticos**, escritos por nós em inglês, como num artigo. Não são de artigos reais. Cada um tem uma armadilha:

- **A:** nenhuma (controle)
- **B:** unidades em Ry e Ry/bohr
- **C:** valores de um **trabalho citado**
- **D:** **dois cálculos** (bandas e otimização)
- **E:** Ry, Ha/bohr, só o ponto Gama, "defaults"
- **F:** quase tudo "no material suplementar"

</div>
</div>

---

# Dois dos trechos

<div class="grid grid-cols-2 gap-4 mt-1 text-xs leading-5">
<div>

**Trecho B** (unidades)

<div class="p-2 rounded bg-slate-100 italic">
…Wavefunctions were expanded in plane waves up to a kinetic energy cutoff of <b>60 Ry</b> (480 Ry for the charge density). The slab models were sampled with a <b>6x6x1</b> Monkhorst-Pack k-point mesh… Structures were optimized until forces were smaller than <b>1e-3 Ry/bohr</b>, with a self-consistency threshold of <b>1e-8 Ry</b> on the total energy.
</div>

<div class="mt-2">

**Certo:** 816,34 eV · 6x6x1 · 0,0257 eV/Å · 1,36e-7 eV

**Armadilhas:** dois cortes; três conversões

</div>
</div>
<div>

**Trecho D** (dois cálculos)

<div class="p-2 rounded bg-slate-100 italic">
We used VASP with PAW potentials and a plane-wave cutoff of 500 eV throughout. Electronic band structures and densities of states were computed with the hybrid functional <b>HSE06</b> on a <b>12x12x12</b> Gamma-centered grid, using geometries obtained in a previous step. Those geometry optimizations were performed with the <b>PBE</b> functional on a <b>5x5x5</b> Monkhorst-Pack grid, relaxing all atoms until the forces were below 0.02 eV/Å…
</div>

<div class="mt-2">

**Certo:** PBE · 5x5x5 (a otimização)

**Armadilha:** o primeiro cálculo citado é o de bandas

</div>
</div>
</div>

---

# Os dois pedidos

<div class="grid grid-cols-2 gap-4 mt-1 text-xs leading-5">
<div class="p-3 rounded-xl bg-red-50">

**Restrito**

> Extraia os parâmetros computacionais do texto abaixo em JSON.

(O esquema JSON já traz os nomes dos campos, com as unidades: `cutoff_eV`, `force_tol_eV_A`.)

</div>
<div class="p-3 rounded-xl bg-green-50 border border-green-200">

**Reescrito**

> Extraia os parâmetros da **otimização de geometria** feita **neste** trabalho.
> 1. Use só o que o texto diz. Se não aparece, use **null**: não invente nem use valores padrão.
> 2. Ignore valores de **trabalhos citados**.
> 3. Se houver **mais de um cálculo**, use os da otimização.
> 4. **Converta** para eV e eV/Å (1 Ry = 13,6057 eV; 1 Ha = 27,2114 eV; 1 bohr = 0,529177 Å).
> 5. Malha no formato `AxBxC` (só Gama = `1x1x1`).

</div>
</div>

<div class="mt-3 text-sm leading-6">

Cada pedido rodou com o **raciocínio** (*thinking*) do Qwen 4 **desligado** e em **`high`** (o padrão). Temperatura 0, uma execução por combinação.

</div>

---

# Uma saída do qwen4 (trecho D)

<div class="grid grid-cols-2 gap-4 mt-1 text-sm">
<div>

<span class="text-red-600 font-bold">Pedido restrito, raciocínio high</span>

```json {5}
{
  "code": "VASP",
  "functional": "PBE",
  "cutoff_eV": 500,
  "kmesh": "12x12x12 Gamma-centered",
  "force_tol_eV_A": 0.02,
  "energy_tol_eV": 1e-05
}
```

</div>
<div>

<span class="text-green-700 font-bold">Pedido reescrito</span>

```json
{
  "code": "VASP",
  "functional": "PBE",
  "cutoff_eV": 500,
  "kmesh": "5x5x5",
  "force_tol_eV_A": 0.02,
  "energy_tol_eV": 1e-05
}
```

</div>
</div>

<div class="mt-3 text-sm leading-6">

- O funcional é o da **otimização** (PBE), mas a malha é a do cálculo de **bandas** (12x12x12): um JSON coerente na forma, que **mistura dois cálculos**
- Nada no resultado avisa o erro: só se percebe **voltando ao texto**

</div>

<div class="mt-2 text-xs opacity-70">
Valores copiados de <code>res-qwen4.jsonl</code>, sem edição; só a quebra de linhas foi ajustada (temperatura 0). Certo: PBE, 5x5x5.
</div>

---

# Resultado: qwen4

<div class="text-base">

| Pedido | Raciocínio | Erros de conteúdo (36 campos) | Tempo por trecho |
|---|---|---|---|
| restrito | desligado | **6** | 7 s |
| restrito | high | **6** (1 inventado) | 8 s |
| reescrito | desligado | **1** | 5 s |
| reescrito | high | **0** | 10 s |

</div>

<div class="mt-4 text-base leading-8">

- O **pedido reescrito** cortou os erros de 6 para 0–1. É o mesmo achado do caso EOS, agora num modelo local
- O **raciocínio** não melhorou o conteúdo: deixou as respostas mais longas e custou alguns segundos

</div>

<div class="mt-2 text-xs opacity-70">
Contamos à mão só os erros de conteúdo. Texto a mais ("PBE (GGA, Perdew-Burke-Ernzerhof)" em vez de "PBE") foi contado à parte, como erro de formato.
</div>

---

# Os erros do qwen4: todos em silêncio

<div class="text-xs">

| Trecho | Pedido | O modelo disse | O certo | O que houve |
|---|---|---|---|---|
| B | restrito | energia **1,36 eV** | 1,36e-7 eV | perdeu o expoente na conversão |
| C | restrito | energia **0,01 eV** | null | inventou a partir de "10 meV" (precisão da adsorção) |
| D | restrito | malha **12x12x12** | 5x5x5 | pegou a do cálculo de bandas |
| E | restrito | corte **400** | 5442 eV | não converteu Ry |
| E | restrito | força **0,0115** | 0,0231 eV/Å | tratou Ha como Ry |
| E | **reescrito** | força **0,0139** | 0,0231 eV/Å | errou a conta **com as constantes no pedido** |

</div>

<div class="mt-3 text-sm leading-6">

- O JSON saiu **bem formado** em todos os casos, sem nenhum aviso
- A armadilha do **trabalho citado** (trecho C) não pegou o modelo em nenhuma condição

</div>

---

# E o Qwen 4 de ~1 bit?

<style>
td, th { padding-top: 0.3rem !important; padding-bottom: 0.3rem !important; }
</style>

<div class="text-sm">

| Pedido | Raciocínio | qwen4 (Q4, 40% GPU) | Unsloth ~1 bit (100% GPU) |
|---|---|---|---|
| restrito | desligado | 6 | **8** (1 inventado) |
| restrito | high | 6 (1 inventado) | **8** (1 inventado, 2 omitidos) |
| reescrito | desligado | 1 | **2** |
| reescrito | high | 0 | **1** (1 inventado) |
| | **tempo por trecho** | 5–10 s | **1–4 s** |

</div>

<div class="mt-3 text-sm leading-6">

**Erros que só o de ~1 bit cometeu**
- **Trocou categorias:** "PAW" e "Quickstep" como funcional; "optB86b-vdW" como código
- No trecho D, pegou **funcional e malha** do cálculo de bandas (HSE06, 12x12x12)
- Inventou o critério de energia ("10 meV") **mesmo com o pedido reescrito**

</div>

<div class="mt-2 p-2 rounded-xl bg-blue-50 border border-blue-200 text-xs text-center">
Erros de conteúdo em 36 campos. O pedido reescrito ajuda nos dois modelos. A quantização agressiva troca <b>um pouco de qualidade</b> por <b>2 a 20 vezes mais velocidade</b>.
</div>

---

# Os erros do Qwen 4 de ~1 bit

<style>
td, th { padding-top: 0.25rem !important; padding-bottom: 0.25rem !important; }
</style>

<div class="text-xs">

| Trecho | Campo | Certo | restrito, desligado | restrito, high | reescrito, desligado | reescrito, high |
|---|---|---|---|---|---|---|
| A | funcional | PBE | — | **PAW** | — | — |
| B | força (eV/Å) | 0,0257 | **0,0162** | **0,0164** | — | — |
| B | energia (eV) | 1,36e-7 | **1,36** | — | — | — |
| C | código | VASP | **optB86b-vdW** | — | — | — |
| C | energia (eV) | null | **0,01** | **0,01** | — | **0,01** |
| D | funcional | PBE | **HSE06** | **PAW** | — | — |
| D | malha | 5x5x5 | **12x12x12** | **12x12x12** | — | — |
| E | funcional | PBE-D3 | **PBE** | **Quickstep** | **PBE** | — |
| E | corte (eV) | 5442 | **400** | **null** | — | — |
| E | força (eV/Å) | 0,0231 | — | **null** | **0,0116** | — |
| | **total** | | **8** | **8** | **2** | **1** |

</div>

<div class="mt-2 text-xs opacity-70 leading-5">
"—" = acertou. Só erros de conteúdo; o trecho F saiu certo em todas as condições. 0,0116 é o valor certo calculado com Ry no lugar de Ha. Valores de <code>res-unsloth.jsonl</code>.
</div>

---

# O que levar desse caso

<div class="grid grid-cols-2 gap-5 mt-2 text-sm leading-7">
<div>

**Divida o trabalho**
- O modelo **extrai** o valor e a unidade **como estão no texto**
- Um **script** converte as unidades
- Contas são o ponto fraco do modelo e o ponto forte do código

**Peça o null**
- Diga que **ausente é null** e que não se usa valor padrão

</div>
<div class="p-3 rounded-xl bg-slate-100 text-sm leading-7">

**Ideias para testar (não testadas)**
- Pedir o **trecho do texto** que sustenta cada valor, para o revisor conferir
- Um **revisor local** que compara o JSON com o texto
- O mesmo corpus com artigos **reais** do grupo

</div>
</div>

---

# O que o teste não prova

<div class="mt-2 text-base leading-8">

- **Uma execução** por combinação: diferença de um ou dois erros não é conclusiva
- **Trechos sintéticos**, escritos por nós, com armadilhas conhecidas
- **Um só modelo** (Qwen 4), em duas quantizações; não comparamos com um modelo de nuvem nesse caso
- O pedido reescrito foi escrito **conhecendo as armadilhas**: num artigo real, você não sabe quais são

</div>

<div class="mt-4 p-3 rounded-xl bg-amber-50 border border-amber-200 text-sm text-center">
Para usar em pesquisa, monte um <b>gabarito</b> com alguns artigos seus e meça antes de confiar.
</div>

---

# Rastreabilidade: o que registrar

<div class="grid grid-cols-2 gap-5 mt-1 text-sm leading-6">
<div>

Com um modelo local, dá para registrar **exatamente** o que rodou:

- **modelo e ID** (`ollama list`: `qwen4` · `2590105c1e3f`)
- **quantização** (`Q4_K_M`) e versão do **Ollama**
- **temperatura**, **semente**, `num_ctx`, raciocínio
- o **pedido** completo e o **esquema** JSON
- a **máquina** (GPU, RAM)

</div>
<div class="p-3 rounded-xl bg-slate-100 text-xs leading-5">

**Uma regra para o `AGENTS.md`**

```markdown
## Registro de execução
Ao terminar uma análise, acrescente ao
REGISTRO.md:
- data, ferramenta e versão
- modelo, ID/versão e quantização
- temperatura, semente e contexto
- o pedido (ou o arquivo onde está)
- os comandos rodados e os arquivos gerados
- o que não foi verificado
```

</div>
</div>

<div class="mt-2 text-xs opacity-70">
Em artigos: confira a política do periódico sobre uso de IA. O registro acima é o que você precisa para descrever o uso.
</div>

---

# Referências

- Ollama: <https://ollama.com> · modelo Qwen 4: <https://ollama.com/library/qwen4>
- EECS 498-016, Applied Agentic Software Engineering (U. Michigan), usa modelos locais via Ollama: <https://eecs498-aase.github.io/>
- Learn Harness Engineering (walkinglabs, MIT): <https://github.com/walkinglabs/learn-harness-engineering>
