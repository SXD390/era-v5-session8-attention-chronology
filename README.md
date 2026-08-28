# How attention works now — a chronology

**ERA V5 · Session 8 · Modern Attention Variants**

A web app that explains every attention mechanism from the session, arranged **in the order the techniques were actually launched** rather than the order they were taught, so the progression is visible: what existed, what problem people hit, what somebody changed, what got cheaper, what got worse, and what the next paper then had to fix.

- **Live:** _add the deploy URL here_
- **Repository:** _add the repository URL here_

---

## The two things that can zero this assignment, and what was done about each

The brief names both out loud, so neither is left to vigilance. Both are enforced by `src/verify.py`, which runs before anything is generated and **raises rather than falling back to a default**.

### 1. Missing a mechanism

> *"It'll make something but you don't know it missed something and if it did miss something I'm going to score you zero."*

The eighteen required mechanisms are transcribed verbatim from §18 into `REQUIRED` in `src/chronology.py`. Every card declares which of them it covers. The build asserts all eighteen are claimed and **`build_data.py` refuses to write `site/data.js` if one is not**. Deleting a required mechanism does not produce a page with a gap in it — it produces no page.

```
$ python src/verify.py
VERIFICATION FAILED — 1 problem(s):
  [coverage] REQUIRED MECHANISM NOT COVERED: ALiBi (alibi)
```

### 2. Getting a date wrong

> *"check every launch date against the actual paper, release or primary source. Do not accept a date because an agent gave it confidently. I got a mechanism wrong in Session 7 by trusting a confident sentence."*

Every date in the record carries a `date_kind` that says how it is evidenced. `src/verify.py` queries the arXiv API for each paper's **v1 submission date** and compares it against the value written in `src/chronology.py`. A mismatch fails the build.

```
$ python src/verify.py
VERIFICATION FAILED — 1 problem(s):
  [dates] rope_2021: claims 2021-04-21, arXiv v1 says 2021-04-20 (2104.09864)
```

| how the date is evidenced | count | what it means |
|---|---:|---|
| `arxiv_v1` | 30 | fetched from the arXiv API and compared, every build |
| `vendor_release` / `community_post` | 2 | no paper exists; a dated primary source is cited and quoted, and the entry states its own evidence boundary |
| `course_record` | 0 | no public source at all; the card says so on the page |

Three further gates run alongside: the cost model must reproduce §10's own worked cache figure of 6.44 GB (it gives **6.4425 GB**); every card must state what the mechanism gives up, because §18 says a method with no meaningful downside has not been investigated; and every correction below must cite a source.

---

## What the lesson covered, and what it required

The assignment names eighteen mechanisms as a minimum. Scanning the lesson text finds that **9 of the eighteen are explained in it**; 3 are named without being explained and 6 do not appear in the lesson body at all.

This is generated, not asserted: `verify.py` scans the lesson HTML and derives each verdict, distinguishing a mechanism being *explained* from one merely *named* — a raw keyword count cannot, because the lesson says "a stored absolute position table is out" and describes RoPE as replacing "a finite lookup table", which is four mentions of absolute positions and no explanation of one. The matched text is published beside every verdict on the page so the reader can check it.

| required mechanism | in the lesson | covered here by |
|---|---|---|
| Standard attention | explained | `mha_2017` |
| Absolute learned positions | **named only** | `learned_absolute_2017` |
| Sinusoidal | **not in the lesson** | `sinusoidal_2017` |
| RoPE | explained | `rope_2021` |
| ALiBi | **not in the lesson** | `alibi_2021` |
| MQA | explained | `mqa_2019` |
| GQA | explained | `gqa_2023` |
| Sliding window | **not in the lesson** | `longformer_2020`, `mistral_swa_2023` |
| Attention sinks | **not in the lesson** | `attention_sinks_2023` |
| NTK-aware scaling | **named only** | `ntk_aware_2023` |
| YaRN | **named only** | `yarn_2023` |
| Linear attention | explained | `linear_attention_2020` |
| The delta rule | explained | `delta_rule_2021` |
| Gated DeltaNet | **not in the lesson** | `gated_deltanet_2024` |
| MLA | **not in the lesson** | `mla_2024` |
| Sparse and top-k attention | explained | `sparse_transformer_2019`, `nsa_2025` |
| DeepSeek's compressed sparse attention | explained | `nsa_2025`, `dsa_2025` |
| DroPE | explained | `drope` |

The nine with no lesson content are where a confident agent invents a date, which is presumably the point of setting them.

---

## The chronology

32 mechanisms, 12 June 2017 to 13 December 2025. **18 are required by the assignment; 12 are additions** — §18 says finding a relevant mechanism not covered in class counts in your favour, and each addition meets the same standard: original date, motivation, mechanism, advantage, cost and a place in the timeline.

| date | mechanism | source | date verified how |
|---|---|---|---|
| `2017-06-12` | **MHA** — Scaled dot-product attention & multi-head attention <br>_(Standard attention)_ | [arXiv:1706.03762](https://arxiv.org/abs/1706.03762) | arXiv API `<published>` = **2017-06-12** |
| `2017-06-12` | **Learned absolute** — Absolute learned position embeddings <br>_(Absolute learned positions)_ | [arXiv:1706.03762](https://arxiv.org/abs/1706.03762) | arXiv API `<published>` = **2017-06-12** |
| `2017-06-12` | **Sinusoidal** — Sinusoidal position encoding <br>_(Sinusoidal)_ | [arXiv:1706.03762](https://arxiv.org/abs/1706.03762) | arXiv API `<published>` = **2017-06-12** |
| `2018-03-06` | **Relative positions** — Relative position representations <br>_(_addition_)_ | [arXiv:1803.02155](https://arxiv.org/abs/1803.02155) | arXiv API `<published>` = **2018-03-06** |
| `2019-01-09` | **Transformer-XL** — Segment recurrence (Transformer-XL) <br>_(_addition_)_ | [arXiv:1901.02860](https://arxiv.org/abs/1901.02860) | arXiv API `<published>` = **2019-01-09** |
| `2019-04-23` | **Sparse Transformer** — Factorised sparse attention <br>_(Sparse and top-k attention)_ | [arXiv:1904.10509](https://arxiv.org/abs/1904.10509) | arXiv API `<published>` = **2019-04-23** |
| `2019-11-06` | **MQA** — Multi-query attention <br>_(MQA)_ | [arXiv:1911.02150](https://arxiv.org/abs/1911.02150) | arXiv API `<published>` = **2019-11-06** |
| `2020-01-13` | **Reformer** — LSH attention (Reformer) <br>_(_addition_)_ | [arXiv:2001.04451](https://arxiv.org/abs/2001.04451) | arXiv API `<published>` = **2020-01-13** |
| `2020-04-10` | **Longformer** — Sliding window + global tokens <br>_(Sliding window)_ | [arXiv:2004.05150](https://arxiv.org/abs/2004.05150) | arXiv API `<published>` = **2020-04-10** |
| `2020-06-08` | **Linformer** — Low-rank sequence projection (Linformer) <br>_(_addition_)_ | [arXiv:2006.04768](https://arxiv.org/abs/2006.04768) | arXiv API `<published>` = **2020-06-08** |
| `2020-06-29` | **Linear attention** — Linear attention / transformers as RNNs <br>_(Linear attention)_ | [arXiv:2006.16236](https://arxiv.org/abs/2006.16236) | arXiv API `<published>` = **2020-06-29** |
| `2020-07-28` | **BigBird** — Window + global + random (BigBird) <br>_(_addition_)_ | [arXiv:2007.14062](https://arxiv.org/abs/2007.14062) | arXiv API `<published>` = **2020-07-28** |
| `2020-09-30` | **Performer** — Random-feature softmax approximation (Performer) <br>_(_addition_)_ | [arXiv:2009.14794](https://arxiv.org/abs/2009.14794) | arXiv API `<published>` = **2020-09-30** |
| `2021-02-22` | **Delta rule** — The delta rule in linear attention <br>_(The delta rule)_ | [arXiv:2102.11174](https://arxiv.org/abs/2102.11174) | arXiv API `<published>` = **2021-02-22** |
| `2021-04-20` | **RoPE** — Rotary position embedding (RoPE) <br>_(RoPE)_ | [arXiv:2104.09864](https://arxiv.org/abs/2104.09864) | arXiv API `<published>` = **2021-04-20** |
| `2021-08-27` | **ALiBi** — Attention with Linear Biases (ALiBi) <br>_(ALiBi)_ | [arXiv:2108.12409](https://arxiv.org/abs/2108.12409) | arXiv API `<published>` = **2021-08-27** |
| `2022-05-27` | **FlashAttention** — FlashAttention — exact attention, IO-aware <br>_(_addition_)_ | [arXiv:2205.14135](https://arxiv.org/abs/2205.14135) | arXiv API `<published>` = **2022-05-27** |
| `2023-05-22` | **GQA** — Grouped-query attention <br>_(GQA)_ | [arXiv:2305.13245](https://arxiv.org/abs/2305.13245) | arXiv API `<published>` = **2023-05-22** |
| `2023-05-22` | **RWKV** — RWKV — an RNN that trains like a transformer <br>_(_addition_)_ | [arXiv:2305.13048](https://arxiv.org/abs/2305.13048) | arXiv API `<published>` = **2023-05-22** |
| `2023-06-29` | **NTK-aware** — NTK-aware scaled RoPE <br>_(NTK-aware scaling)_ | [primary source](https://www.reddit.com/r/LocalLLaMA/comments/14lz7j5/ntkaware_scaled_rope_allows_llama_models_to_have/) | community post — dated primary source, quoted in full on the page |
| `2023-08-31` | **YaRN** — YaRN — NTK-by-parts plus attention temperature <br>_(YaRN)_ | [arXiv:2309.00071](https://arxiv.org/abs/2309.00071) | arXiv API `<published>` = **2023-08-31** |
| `2023-09-29` | **Attention sinks** — Attention sinks (StreamingLLM) <br>_(Attention sinks)_ | [arXiv:2309.17453](https://arxiv.org/abs/2309.17453) | arXiv API `<published>` = **2023-09-29** |
| `2023-10-03` | **Ring Attention** — Ring Attention <br>_(_addition_)_ | [arXiv:2310.01889](https://arxiv.org/abs/2310.01889) | arXiv API `<published>` = **2023-10-03** |
| `2023-10-10` | **Mistral SWA** — Sliding-window attention in a production decoder <br>_(Sliding window)_ | [arXiv:2310.06825](https://arxiv.org/abs/2310.06825) | arXiv API `<published>` = **2023-10-10** |
| `2023-12-01` | **Mamba** — Mamba — selective state space models <br>_(_addition_)_ | [arXiv:2312.00752](https://arxiv.org/abs/2312.00752) | arXiv API `<published>` = **2023-12-01** |
| `2023-12-11` | **GLA** — Gated Linear Attention <br>_(_addition_)_ | [arXiv:2312.06635](https://arxiv.org/abs/2312.06635) | arXiv API `<published>` = **2023-12-11** |
| `2024-05-07` | **MLA** — Multi-head Latent Attention (MLA) <br>_(MLA)_ | [arXiv:2405.04434](https://arxiv.org/abs/2405.04434) | arXiv API `<published>` = **2024-05-07** |
| `2024-06-10` | **DeltaNet** — DeltaNet made parallel <br>_(_addition_)_ | [arXiv:2406.06484](https://arxiv.org/abs/2406.06484) | arXiv API `<published>` = **2024-06-10** |
| `2024-12-09` | **Gated DeltaNet** — Gated DeltaNet <br>_(Gated DeltaNet)_ | [arXiv:2412.06464](https://arxiv.org/abs/2412.06464) | arXiv API `<published>` = **2024-12-09** |
| `2025-02-16` | **NSA** — Native Sparse Attention <br>_(Sparse and top-k attention, DeepSeek's compressed sparse attention)_ | [arXiv:2502.11089](https://arxiv.org/abs/2502.11089) | arXiv API `<published>` = **2025-02-16** |
| `2025-09-29` | **DSA** — DeepSeek Sparse Attention (V3.2-Exp) <br>_(DeepSeek's compressed sparse attention)_ | [primary source](https://api-docs.deepseek.com/news/news250929/) | vendor release — dated primary source, quoted in full on the page |
| `2025-12-13` | **DroPE** — DroPE — dropping positional embeddings after training <br>_(DroPE)_ | [arXiv:2512.12167](https://arxiv.org/abs/2512.12167) | arXiv API `<published>` = **2025-12-13** |

---

## Corrections

§18: *"If I have made one here, catch that too."* These came out of checking every date and every load-bearing claim against a primary source.

### delta-rule-date — substantive

**The claim** (Session 8 transcript, §6 discussion): The delta rule dates from 2024. (Session transcript: 'that is how are this whole thing what we discuss is the delta net that paper came out in 2024'.)

**What the sources say:** Two different results are being collapsed into one date. The delta rule entered linear attention in 'Linear Transformers Are Secretly Fast Weight Programmers' (Schlag, Irie, Schmidhuber), arXiv v1 2021-02-22 — that paper identifies the additive write as a fast-weight update, shows it overflows the state's capacity, and replaces it with the read-then-write-the-difference rule the lesson demonstrates with 40 -> 55. The 2024 paper (Yang et al., arXiv v1 2024-06-10) is what made that rule *parallelisable* over sequence length, which is why it was usable at scale from 2024 and not from 2021. The rule itself is older than either: it is the Widrow-Hoff delta rule from 1960.

**Why it matters:** The three-year gap is the interesting part of the story, not a rounding error. It is a clean example of an idea being correct and unusable at the same time, and of the bottleneck being the training algorithm rather than the mechanism.

**Source:** arXiv API v1 dates: 2102.11174 = 2021-02-22, 2406.06484 = 2024-06-10. Both checked by src/verify.py on every build.

### rope-sign — minor

**The claim** (LMS §8, immediately after deriving R(iθ)q · R(jθ)k = q · R((j-i)θ)k): 'The positional part of the score therefore depends on: i - j'

**What the sources say:** The derivation two lines above yields (j - i) and the text then states the dependence as (i - j). The section's actual claim — that the score depends on the distance between the tokens, and is unchanged when both move together — is correct either way, since the two differ only in sign. But the rotation the derivation produces is R((j-i)θ), and the sign matters as soon as you ask whether a head can tell 'six tokens ahead' from 'six behind'.

**Why it matters:** Small, and worth catching precisely because it is the kind of slip that survives review: both statements read as 'the distance', so nothing looks wrong.

**Source:** LMS §8 text, quoted above. Verified in this page's own engine: assertion A3 shows the score is invariant when i and j shift together and changes when the gap changes.

### nsa-which-bill — substantive

**The claim** (LMS §12): 'compression -> fewer entries stored' — §12 presents sequence compression as reducing what is stored, alongside top-k reducing what is read.

**What the sources say:** That is right for compression in general and needs care for the mechanism §12 attributes it to. NSA's abstract claims speedups on decoding, forward and backward propagation and does not claim a KV-cache storage reduction — and its selected branch attends to the *original* tokens in the chosen blocks, so those tokens have to still be in the cache. The block summaries are an addition to what is stored, not a replacement for it. The saving NSA actually banks is in how much is read and computed per query, which is the compute bill, not the memory bill.

**Why it matters:** These are the two separate bills §3 is careful to distinguish, so which one a mechanism pays down is the whole question. DeepSeek's later DSA gets a memory saving too, but it gets it by sitting on top of MLA — the latent cache — rather than from sparsity.

**Source:** NSA abstract (arXiv 2502.11089): 'substantial speedups over Full Attention on 64k-length sequences across decoding, forward propagation, and backward propagation'; no KV-cache storage claim. DeepSeek-V3.2-Exp announcement, 2025-09-29.

### alibi-metric — context

**The claim** (Required mechanism absent from the lesson body): Not an error in the lesson — a caveat this page adds, because ALiBi is on the required list and is usually described only by its headline result.

**What the sources say:** ALiBi's 'train short, test long' result is a *perplexity* result. Perplexity is dominated by the many easy local predictions and barely moves when one distant lookup fails, so a monotone recency penalty — which is what ALiBi is — can extrapolate beautifully on this metric while being structurally unable to retrieve something 40,000 tokens back.

**Why it matters:** This is §15's own warning running the other way. The lesson says a needle-in-a-haystack pass is not a complete long-context evaluation; the converse is that a perplexity pass is not either, and it is the metric the extrapolation literature was built on.

**Source:** Press, Smith & Lewis, arXiv 2108.12409 — the extrapolation evaluation is perplexity, as stated in the paper's title and abstract.

### Checked and confirmed

A page that publishes only the discrepancies is not reporting a check. These were verified too, and they hold.

- **§10: 48 layers, 8 KV heads, head_dim 128, bf16, 32,768 tokens -> one user ≈ 6.44 GB; eight users ≈ 51.54 GB.** Correct. Recomputed from the formula on every build: 6.4425 GB, and the build refuses to draw the cost plane if it ever stops matching. _(src/chronology.py kv_bytes(); gate_cost_model() in src/verify.py.)_
- **§11: with 8 query heads, GQA at 2 KV heads 'stores one quarter as many K/V heads as MHA', so its KV cache is four times smaller.** Correct, and it is the cleanest statement of why GQA is a baseline rather than an answer: it changes the constant, not the growth. _(§10's formula is linear in kv_heads; 2/8 = 1/4.)_
- **§9 states what the V4 record establishes about DroPE and what it does not, and its widget 'deliberately does not simulate an unverified DroPE mechanism'.** Correct, and it is the right handling. DroPE is the one entry on this timeline with no resolvable primary source, and this page draws the same boundary for the same reason rather than inventing a mechanism to fill the gap. _(LMS §9.)_

---

## What the page actually computes

Every mechanism is a **configuration of one live attention engine** (`site/engine.js`) running over a fixed eight-token sequence with a seeded PRNG, so the numbers are reproducible and identical for every reader. Position scheme, mask shape, KV-head sharing, top-k budget and softmax on/off are all knobs on the same layer.

The page also **checks four claims the lesson makes**, numerically, on every load. If one fails it says FAIL rather than continuing to animate a claim it cannot support:

| # | claim | lesson |
|---|---|---|
| A1 | With softmax off, visiting every key and reading one pre-built state give the same answer; with softmax on they diverge | §4 |
| A2 | The causal mask puts exactly zero weight on the future; without it, weight lands on tokens that have not happened | §2 |
| A3 | Under RoPE the score is unchanged when query and key shift together, and changes when the gap changes | §8 |
| A4 | An add-only state returns 95 where the delta rule returns 55 | §5 → §6 |

The **two-bills plane** places every cost-affecting mechanism by what it does to compute (query-key scores at T) and to KV-cache memory (bytes per sequence at T), both computed from §10's own formula on the lesson's own reference model — 48 layers, head_dim 128, bf16. The curves are evaluated once in Python by `build_data.py` and the browser only plots them, so there is exactly one implementation of the cost model.

Compute is reported as **two numbers, not one**: keys *scored* and values *combined*. §7 spends half its length on the difference — naive top-k reduces the second and not the first — and a single FLOP figure would hide exactly that.

**Position schemes are deliberately absent from the plane.** RoPE does not change your compute bill or your cache bill, and giving it a coordinate on those axes would be an invented number wearing the costume of a measurement. They appear instead on a *reach* table, which separates the two questions §9 separates: is the positional rule **defined** at the target length, and has the model **earned** the ability to use it there.

---

## Running it

No build step and no dependencies beyond the Python standard library.

```bash
uv venv --python 3.11 .venv          # never global-install

python src/verify.py --scan-lesson   # refresh the lesson audit (needs ../LMS present)
python src/verify.py                 # all gates; needs network for the arXiv API
python src/build_data.py             # -> site/data.js   (refuses if verification failed)
python src/build_readme.py           # -> README.md      (this file)

python -m http.server -d site 8080   # http://127.0.0.1:8080
```

`site/` is fully static — no bundler, no framework, no runtime dependency other than a Google Fonts stylesheet. Deploy it by pointing any static host at that directory.

## File map

| path | what |
|---|---|
| `src/chronology.py` | the whole record: 32 mechanisms, the 18 required slugs, the cost model, the corrections. Nothing about a mechanism is written anywhere else. |
| `src/verify.py` | the gates — dates, required coverage, lesson audit, cost model, honest-trade and source checks |
| `src/build_data.py` | evaluates the cost curves and emits `site/data.js`; refuses on an unverified record |
| `src/build_readme.py` | emits this README |
| `site/engine.js` | the one attention layer every mechanism configures, and the four assertions |
| `site/plot.js` | the two-bills plane |
| `site/app.js` | rendering; contains no facts about any mechanism |
| `output/verification.json` | what was checked, and what each date was checked against |
| `output/lesson_audit.json` | the derived lesson-coverage scan, with the matched text |

---

_Generated by `src/build_readme.py` from a record that passed `src/verify.py`. 32 mechanisms; 30 dates verified against the arXiv API; 2 with no arXiv record, each stating its own evidence boundary._
