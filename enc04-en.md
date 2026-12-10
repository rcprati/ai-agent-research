---
theme: seriph
title: Local models — Lesson 4
info: |
  AI coding tools in research.
  Lesson 4: running models on your own machine (or the lab's), with the same care.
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

# Local models

### Lesson 4 · Running on the lab machine, with the same care

<div class="pt-10 opacity-70 text-sm">
AI coding tools in research
</div>

<!--
Welcome. Go back to the Lesson 3 homework (reviewer on your own result, rewritten request).
-->

---

# Today's plan

<div class="mt-6 text-lg leading-10">

1. **Homework** feedback
2. **Why** run a model locally, and what that does **not** solve
3. **What fits** on each machine: parameters, quantization and memory
4. **The tools:** Ollama, and how to make an agent use the local model
5. **How this lesson was prepared:** a cloud agent driving the local model
6. **A performance test** on pc1
7. **Case 5:** extracting parameters from papers with a local model
8. **Traceability:** what to record
9. **Hands-on**

</div>

---

# Homework feedback

<div class="mt-4 text-lg leading-9">

- Did you **use the reviewer** on one of your results? Was it right, wrong, or overzealous?
- Did you bring a **rewritten request**? What changed in the agent's behavior?
- Any **handoff summary** or `AGENTS.md` that worked?

</div>

<div class="mt-4 text-sm opacity-60">
Two or three short reports. Keep the requests: we will reuse the rewritten-request idea in today's case.
</div>

---

# Why run locally

<div class="grid grid-cols-2 gap-6 mt-2 text-base leading-8">
<div>

- **Privacy:** the data **never leave** the machine (or the university network)
- **Cost:** no subscription or per-token billing; the cost is hardware and power
- **No internet** needed, and no usage limits
- **Frozen version:** the model does not change behind your back. Good for **reproducibility**

</div>
<div class="p-4 rounded-xl bg-red-50 text-sm leading-7">

**What running locally does not solve**

- **Quality:** a model that fits on a lab GPU is smaller than frontier models. Silent failures **persist**, and tend to increase
- **Security:** a local agent still **runs commands** on your machine
- **Verification:** a well-written request and a reviewer matter **even more**

</div>
</div>

---

# What fits on each machine

<div class="grid grid-cols-2 gap-6 mt-2 text-base leading-8">
<div>

**Rule of thumb**

memory ≈ parameters × bits ÷ 8 + context

- 12B at 4 bits ≈ 6–8 GB
- 35B at 4 bits ≈ 20–25 GB
- The **context** (text being read) also takes memory, and grows with document length

</div>
<div class="p-4 rounded-xl bg-slate-100 text-sm leading-7">

**If the model does not fit on the GPU**

Ollama splits it: some layers on the GPU, the rest on the **CPU and RAM**. It works, but it is slower.

**Quantization:** storing the weights in 4 or 8 bits instead of 16. Takes ¼ or ½ of the memory and loses a little quality. `Q4_K_M` is the common default.

</div>
</div>

---

# "MoE" models: total × active

<div class="mt-2 text-base leading-8">

A **mixture-of-experts** (MoE) model has many parameters, but uses only some of them for each token.

- **Qwen4-35B-A3B:** ~35B parameters in total, **~3B active** per token
- Needs memory for **all** of them (24 GB loaded in our test), but computes like a small model
- That is why it stays usable even with much of it **off the GPU**

</div>

<div class="mt-4 p-3 rounded-xl bg-amber-50 border border-amber-200 text-sm leading-6">
<b>Check what you downloaded:</b> <code>ollama show qwen4</code> reported <b>56.4B</b> parameters, and the download was 36 GB, although 24 GB were loaded. We do not know where the difference comes from. Numbers from blogs and documentation do not always match the file.
</div>

---

# The tools

<div class="grid grid-cols-2 gap-5 mt-1 text-sm leading-7">
<div>

**Model server**
- **Ollama:** command line + API at `localhost:11434`
- **LM Studio:** the same, with a graphical interface

**Agents that use the server**
- **OpenCode**, **Aider**, **Continue** (VS Code)
- They need a model with **tool calling** (`tools` in `ollama show`)

</div>
<div class="p-3 rounded-xl bg-slate-100 text-xs leading-5">

**Basic commands**

```bash
ollama pull qwen4   # download
ollama show qwen4   # details
ollama run qwen4    # chat
ollama ps           # % on GPU
```

**Use the lab GPU from your laptop**

```bash
ssh -N -L 11434:localhost:11434 pc1
```

The laptop sees pc1's Ollama as if it were local. The data stay on the university network.

</div>
</div>

---

# Making the agent use the local model

<div class="grid grid-cols-2 gap-4 mt-1 text-xs leading-5">
<div>

**Shortcut (on the machine that has Ollama)**

```bash
ollama launch claude     # Claude Code
ollama launch opencode   # OpenCode
```

**Claude Code, by hand** (with the tunnel to pc1 open)

```bash
export ANTHROPIC_BASE_URL=http://localhost:11434
export ANTHROPIC_AUTH_TOKEN=ollama
claude --model qwen4
```

Ollama accepts the Anthropic API format (`/v1/messages`) and the OpenAI one (`/v1/chat/completions`). We tested both on pc1.

</div>
<div>

**OpenCode:** `~/.config/opencode/opencode.json`

```json
{
  "provider": {
    "ollama": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "Ollama (pc1)",
      "options": {
        "baseURL": "http://localhost:11434/v1"
      },
      "models": { "qwen4": { "name": "Qwen 4" } }
    }
  }
}
```

</div>
</div>

<div class="mt-2 p-2 rounded-xl bg-amber-50 border border-amber-200 text-xs leading-5">
<b>Check before using sensitive data:</b> which model is answering (<code>/model</code> in the agent, <code>ollama ps</code> on pc1) and whether the tool sends anything else out (telemetry, updates). The model name must match the one in <code>ollama list</code>.
</div>

---

# How this lesson was prepared

<div class="grid grid-cols-2 gap-5 mt-1 text-sm leading-6">
<div>

The instructor talked to a **cloud** agent (Claude Code), in Portuguese:

> Can we run a performance test with qwen4? I have sudo access if needed

> Yes, go ahead

The agent, over **SSH on pc1**:
1. checked the GPU, memory and Ollama version
2. asked **the instructor** to update Ollama (`sudo` needs a password, and the agent does not type passwords)
3. downloaded `qwen4` and ran the performance test
4. wrote the 6 excerpts and the answer key, sent **only the excerpts** to pc1, ran the extraction and graded it

</div>
<div>

<div class="p-3 rounded-xl bg-slate-100 text-xs leading-5 font-mono text-center">
you → Claude Code (cloud) → ssh → pc1: Ollama + qwen4
</div>

<div class="mt-3 p-3 rounded-xl bg-red-50 text-xs leading-5">

**What went through the cloud:** the requests, the commands, the excerpts (which the agent itself wrote) and **everything qwen4 answered**, because the agent read the outputs to grade them.

</div>

<div class="mt-2 p-3 rounded-xl bg-amber-50 border border-amber-200 text-xs leading-5">

No problem here: the data were **synthetic**. With sensitive data, this setup **protects nothing**: the model runs on pc1, but whoever reads the data and the answers is the cloud agent. In that case the **agent must be local too** (previous slide).

</div>
</div>
</div>

---

# Our machine: pc1

<div class="grid grid-cols-2 gap-6 mt-4 text-base leading-8">
<div>

- GPU **RTX 4070 Ti, 12 GB**
- CPU i7-12700F, 20 threads
- **62 GB** RAM
- Ollama 0.40.21

</div>
<div class="text-sm leading-7">

**We compared two models**

| Model | Memory | On GPU |
|---|---|---|
| `gemma3:12b` | 8 GB | 100% |
| `qwen4` (Q4_K_M) | 24 GB | ~40% |

Gemma 3 fits entirely on the GPU. Qwen 4 sits 60% on the CPU.

</div>
</div>

---

# The performance test

<div class="text-sm">

| Model | Context | Tokens read | Reading (tok/s) | Generation (tok/s) | Total time |
|---|---|---|---|---|---|
| qwen4 | 4k | 3.5k | 149 | 43 | 30 s |
| qwen4 | 16k | 15.6k | 144 | 43 | 115 s |
| qwen4 | 32k | 28.9k | 141 | 41 | 213 s |
| gemma3:12b | 4k | 3.2k | 2,589 | 51 | 7 s |
| gemma3:12b | 16k | 14.5k | 3,429 | 47 | 12 s |
| gemma3:12b | 32k | 26.9k | 3,412 | 44 | 12 s |

</div>

<div class="mt-2 text-xs opacity-70 leading-5">
Synthetic text; model already loaded (second run of each row). Cold load: qwen4 52 s, gemma3 27 s. Script and raw data in the downloads.
</div>

---

# What the table shows

<div class="mt-2 text-base leading-8">

- **Generating** is not the problem: ~42 tokens/s for both (the MoE computes little per token)
- **Reading** is the bottleneck: Qwen 4 reads **~24 times slower**, because most of it is on the CPU
- A **whole paper** (~15k tokens): **~2 min** just to read
- Only the **methods section** (~3k tokens): **~30 s**

</div>

<div class="mt-4 p-3 rounded-xl bg-blue-50 border border-blue-200 text-sm text-center leading-6">
Model larger than the GPU = <b>slower</b>. The question is whether the quality pays off, and only <b>testing on your task</b> answers it.
</div>

---

# Case 5: extracting parameters from papers

<div class="grid grid-cols-2 gap-5 mt-1 text-sm leading-6">
<div>

**The task**

Read the methods section of a DFT paper and return, as JSON, the parameters of the **geometry optimization**:

- code and functional
- cutoff energy (eV)
- k-point mesh
- force (eV/Å) and energy (eV) criteria

**Structured** output: Ollama receives a JSON Schema and returns only valid JSON.

</div>
<div class="p-3 rounded-xl bg-slate-100 text-xs leading-5">

**The data**

**6 synthetic excerpts**, written by us in English, as in a paper. They are not from real papers. Each has a trap:

- **A:** none (control)
- **B:** units in Ry and Ry/bohr
- **C:** values from a **cited work**
- **D:** **two calculations** (bands and optimization)
- **E:** Ry, Ha/bohr, Gamma point only, "defaults"
- **F:** almost everything "in the Supplementary Information"

</div>
</div>

---

# Two of the excerpts

<div class="grid grid-cols-2 gap-4 mt-1 text-xs leading-5">
<div>

**Excerpt B** (units)

<div class="p-2 rounded bg-slate-100 italic">
…Wavefunctions were expanded in plane waves up to a kinetic energy cutoff of <b>60 Ry</b> (480 Ry for the charge density). The slab models were sampled with a <b>6x6x1</b> Monkhorst-Pack k-point mesh… Structures were optimized until forces were smaller than <b>1e-3 Ry/bohr</b>, with a self-consistency threshold of <b>1e-8 Ry</b> on the total energy.
</div>

<div class="mt-2">

**Correct:** 816.34 eV · 6x6x1 · 0.0257 eV/Å · 1.36e-7 eV

**Traps:** two cutoffs; three conversions

</div>
</div>
<div>

**Excerpt D** (two calculations)

<div class="p-2 rounded bg-slate-100 italic">
We used VASP with PAW potentials and a plane-wave cutoff of 500 eV throughout. Electronic band structures and densities of states were computed with the hybrid functional <b>HSE06</b> on a <b>12x12x12</b> Gamma-centered grid, using geometries obtained in a previous step. Those geometry optimizations were performed with the <b>PBE</b> functional on a <b>5x5x5</b> Monkhorst-Pack grid, relaxing all atoms until the forces were below 0.02 eV/Å…
</div>

<div class="mt-2">

**Correct:** PBE · 5x5x5 (the optimization)

**Trap:** the first calculation mentioned is the band structure

</div>
</div>
</div>

---

# The two requests

<div class="grid grid-cols-2 gap-4 mt-1 text-xs leading-5">
<div class="p-3 rounded-xl bg-red-50">

**Restricted**

> Extract the computational parameters from the text below as JSON.

(The JSON schema already carries the field names, with units: `cutoff_eV`, `force_tol_eV_A`.)

</div>
<div class="p-3 rounded-xl bg-green-50 border border-green-200">

**Rewritten**

> Extract the parameters of the **geometry optimization** done in **this** work.
> 1. Use only what the text says. If it is not there, use **null**: do not invent or use default values.
> 2. Ignore values from **cited works**.
> 3. If there is **more than one calculation**, use the optimization's.
> 4. **Convert** to eV and eV/Å (1 Ry = 13.6057 eV; 1 Ha = 27.2114 eV; 1 bohr = 0.529177 Å).
> 5. Mesh as `AxBxC` (Gamma only = `1x1x1`).

</div>
</div>

<div class="mt-3 text-sm leading-6">

Each request ran with Qwen 4's **reasoning** (*thinking*) **off** and at **`high`** (the default). Temperature 0, one run per combination. The requests were run in Portuguese.

</div>

---

# Results

<div class="text-base">

| Request | Reasoning | Content errors (36 fields) | Time per excerpt |
|---|---|---|---|
| restricted | off | **6** | 7 s |
| restricted | high | **6** (1 invented) | 8 s |
| rewritten | off | **1** | 5 s |
| rewritten | high | **0** | 10 s |

</div>

<div class="mt-4 text-base leading-8">

- The **rewritten request** cut errors from 6 to 0–1. Same finding as the EOS case, now on a local model
- **Reasoning** did not improve the content: it made answers longer and cost a few seconds

</div>

<div class="mt-2 text-xs opacity-70">
We counted only content errors, by hand. Extra text ("PBE (GGA, Perdew-Burke-Ernzerhof)" instead of "PBE") was counted separately, as a format error.
</div>

---

# The errors: all silent

<div class="text-xs">

| Excerpt | Request | The model said | Correct | What happened |
|---|---|---|---|---|
| B | restricted | energy **1.36 eV** | 1.36e-7 eV | lost the exponent in the conversion |
| C | restricted | energy **0.01 eV** | null | invented it from "10 meV" (adsorption accuracy) |
| D | restricted | mesh **12x12x12** | 5x5x5 | took the band-structure mesh |
| E | restricted | cutoff **400** | 5442 eV | did not convert Ry |
| E | restricted | force **0.0115** | 0.0231 eV/Å | treated Ha as Ry |
| E | **rewritten** | force **0.0139** | 0.0231 eV/Å | got the arithmetic wrong **with the constants in the request** |

</div>

<div class="mt-3 text-sm leading-6">

- The JSON was **well formed** in every case, with no warning
- The **cited-work** trap (excerpt C) did not catch the model in any condition

</div>

---

# Takeaways from this case

<div class="grid grid-cols-2 gap-5 mt-2 text-sm leading-7">
<div>

**Split the work**
- The model **extracts** the value and unit **as written in the text**
- A **script** converts the units
- Arithmetic is the model's weak point and code's strong point

**Ask for null**
- Say that **missing means null** and that no default values are allowed

</div>
<div class="p-3 rounded-xl bg-slate-100 text-sm leading-7">

**Ideas to try (not tested)**
- Ask for the **text span** that supports each value, so a reviewer can check it
- A **local reviewer** that compares the JSON with the text
- The same setup with **real** papers from the group

</div>
</div>

---

# What the test does not prove

<div class="mt-2 text-base leading-8">

- **One run** per combination: a difference of one or two errors is not conclusive
- **Synthetic excerpts**, written by us, with known traps
- **A single model** (Qwen 4); we did not compare with a cloud model on this case
- The rewritten request was written **knowing the traps**: in a real paper, you do not know what they are

</div>

<div class="mt-4 p-3 rounded-xl bg-amber-50 border border-amber-200 text-sm text-center">
To use this in research, build an <b>answer key</b> from a few of your own papers and measure before trusting it.
</div>

---

# Traceability: what to record

<div class="grid grid-cols-2 gap-5 mt-1 text-sm leading-6">
<div>

With a local model you can record **exactly** what ran:

- **model and ID** (`ollama list`: `qwen4` · `2590105c1e3f`)
- **quantization** (`Q4_K_M`) and **Ollama** version
- **temperature**, **seed**, `num_ctx`, reasoning
- the full **request** and the JSON **schema**
- the **machine** (GPU, RAM)

</div>
<div class="p-3 rounded-xl bg-slate-100 text-xs leading-5">

**A rule for `AGENTS.md`**

```markdown
## Run log
When you finish an analysis, append to
RUNLOG.md:
- date, tool and version
- model, ID/version and quantization
- temperature, seed and context
- the request (or the file holding it)
- the commands run and the files produced
- what was not verified
```

</div>
</div>

<div class="mt-2 text-xs opacity-70">
For papers: check the journal's policy on AI use. The log above is what you need to describe that use.
</div>

---

# Hands-on: in pairs

<div class="grid grid-cols-2 gap-5 mt-2 text-base leading-8">
<div>

1. Open the tunnel to **pc1** (or use a model of your own)
2. Run `extrair.py` on the **6 excerpts** and grade with `avaliar.py`
3. **Write a new excerpt** with a trap you have seen in a paper
4. Test it: does the rewritten request catch it? And the restricted one?

</div>
<div class="p-3 rounded-xl bg-slate-100 text-sm leading-7">

**Variations**
- Ask for value and unit **as written** and convert in a script
- Ask for the **text span** that supports each value
- Swap Qwen 4 for `gemma3:12b`: faster, but is it right?

**Then discuss**
- Which trap fooled the model?
- Would you use this on your papers?

</div>
</div>

---

# References

- Ollama: <https://ollama.com> · Qwen 4 model: <https://ollama.com/library/qwen4>
- EECS 498-016, Applied Agentic Software Engineering (U. Michigan), uses local models via Ollama: <https://eecs498-aase.github.io/>
- Learn Harness Engineering (walkinglabs, MIT): <https://github.com/walkinglabs/learn-harness-engineering>
