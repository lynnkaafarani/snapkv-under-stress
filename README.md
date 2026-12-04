# When Does SnapKV Know What You Are Looking For?
### Stress-testing prompt-conditioned KV-cache eviction


SnapKV compresses a model's KV cache once, right after the prompt is read. It keeps the positions that the last prompt tokens (usually the question) attend to. This project re-implements SnapKV, checks it against the official code, and tests SnapKV's assumption that the question's attention finds the evidence. The tests use LongBench and NoLiMa. In NoLiMa, the same document is queried with a direct, a one-hop or a two-hop question.

## Main results

| | Finding |
|---|---|
| Reproduction | LongBench (Mistral-7B): all 20 cells of the SnapKV paper's Table 1 reproduced within 0.13 points. The claim also holds on Llama-3.1-8B |
| Memory | On GQA models, the official per-query-head code stores each KV head 4 times (512 vs 128 MiB at k = 1024), with no clear accuracy gain |
| Wording | At k = 256 (about 6% of a 4K-token prompt), SnapKV keeps 38.7 / 23.7 / 18.6% of the evidence for direct / one-hop / two-hop questions (Llama) |
| Answers | At k = 256, 22.4% of correct two-hop answers break, against 0% of direct answers |
| Ablation | None of the 9 SnapKV settings tested closes the wording gap |
| Why KVPress wins | Averaging the scores of the query heads that share a KV head brings two-hop failures from 22.4% down to 6.1% |
| Allocation | PyramidKV and Ada-KV do not help. The wording gap appears in all 8 settings tested |

## Repository layout

```
Notebooks/   the Kaggle notebooks that produced every result, with their outputs
Scripts/     redact_nolima_outputs.py (removes NoLiMa text from saved outputs)
```

| Notebook | In the paper | Model | Data |
|---|---|---|---|
| `01_longbench_mistral_reproduction` | Results 1–2, Table I, Fig. 2 | Mistral-7B-Instruct-v0.2 | LongBench, 4 tasks, 750 examples |
| `02_longbench_llama` | Results 1–2, Table I | Llama-3.1-8B-Instruct | LongBench, 160 examples |
| `03_nolima_mistral` | Results 3–4 (Mistral replication) | Mistral-7B | NoLiMa, 224 placements |
| `04_nolima_llama` | Results 3–4 | Llama-3.1-8B | NoLiMa, 224 placements |
| `05_nolima_llama_twohop` | Results 3–4, Fig. 3 (pooled with 04) | Llama-3.1-8B | NoLiMa two-hop needles, 320 placements |
| `06_nolima_ablation_mistral` | Result 5, Table III | Mistral-7B | NoLiMa, 224 placements |
| `07_kvpress_pyramid_adakv` | Results 6–7, Table IV, Fig. 4 | Llama-3.1-8B | NoLiMa, 320 placements |
| `08_make_paper_figures` | All tables and figures | – | outputs of 01–07 |

Notebooks 01–07 are the executed experiment runs. Notebook 08 recomputes every number reported in the paper from their outputs and compares them with the paper's numbers. Its saved output ends with **380/380 checks pass**. It also draws the paper's figures (`fig_memory.pdf`, `fig_budget.pdf`, `fig_decomp.pdf`).

## Re-running the experiments (Kaggle)

Each notebook installs its dependencies, writes its own code (`%%writefile` cells), downloads its data and runs.

**Notebooks 01–07**
1. Upload the notebook to Kaggle. Settings: **Accelerator GPU T4 ×2**, **Internet on**.
2. Add a Kaggle secret named `HF_TOKEN` with access to the gated Llama-3.1 model (Add-ons → Secrets), and enable it for the notebook. The token is never written into the notebook.
3. Run it with **Save Version → Save & Run All**. Runs take 1–4 hours. Results are saved after every item, so a re-run resumes where it stopped.

Notebook 05 reads the output of notebook 04, so add notebook 04's output as an input of notebook 05 (Add Input → Your Work → Notebooks).

**Notebook 08**
1. Add the outputs of notebooks 01–07 as inputs (Add Input → Your Work → Notebooks). No GPU is needed.
2. Run All. Every check prints PASS or FAIL, and the last line gives the total. The figures appear in the Output tab.

Software: Python 3, PyTorch, Hugging Face Transformers 5.2.0, KVPress 0.5.5 (`pip install "kvpress==0.5.5"`). Notebook 08 needs only numpy, pandas and matplotlib.

## Data and licences

- **NoLiMa** (Modarressi et al., ICML 2025): the data and placement code are under the **Adobe Research License**, for non-commercial research use only. The notebooks download them at run time and the repository does **not** redistribute them. Output lines that printed NoLiMa text (needle templates, questions, example items) were removed from notebooks 03–07 with `Scripts/redact_nolima_outputs.py`. The script edits only cell outputs and checks that the code is unchanged. Every number is kept, and each edited output says where text was removed.
- **LongBench** (Bai et al., ACL 2024) is downloaded at run time from Hugging Face.
- Models are downloaded from Hugging Face under their own licences: the Llama 3.1 Community License, and Apache-2.0 for Mistral-7B-Instruct-v0.2.

## Citation

```
L. Kaafarani, "When Does SnapKV Know What You Are Looking For? Stress-Testing Prompt-Conditioned
KV-Cache Eviction," COE549 final paper, Lebanese American University, 2026.
```
