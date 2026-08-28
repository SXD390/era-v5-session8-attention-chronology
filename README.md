# How attention works now — a chronology

**ERA V5 · Session 8 · Modern Attention Variants**

A web app that explains every attention mechanism from the session, arranged **in the order the techniques were actually launched** rather than the order they were taught, so the progression is visible: what existed, what problem people hit, what somebody changed, what got cheaper, what got worse, and what the next paper then had to fix.

- **Live:** https://era-v5-s8-attention.netlify.app
- **Repository:** https://github.com/SXD390/era-v5-session8-attention-chronology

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
| `vendor_release` / `community_post` | 2 | no paper exists; a dated primary source is cited, quoted and archived, and the entry states its own evidence boundary |

The `course_record` category — an entry with no resolvable public source at all — exists in the schema and is **currently empty**. It had one member: DroPE, which this page initially recorded as having no paper. It has one (see Corrections), so every mechanism on this timeline now resolves to a primary source.

Five further gates run alongside. The cost model must reproduce §10's own worked cache figure of 6.44 GB (it gives **6.4425 GB**). Every card must state what the mechanism gives up, because §18 says a method with no meaningful downside has not been investigated. The problem-to-response chain must point strictly backward in time and have exactly one root, which must be standard attention. Every correction, retraction and confirmation must cite a source. And every record must carry the fields the page renders, so a half-written entry cannot ship as a blank.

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

### drope-has-a-paper — substantive

**The claim** (LMS §9): §9: 'What the available record does not establish: the exact DroPE algorithm or which rotary dimensions it changes.' The section is built around DroPE having no resolvable public source, and its widget 'deliberately does not simulate an unverified DroPE mechanism.'

**What the sources say:** A paper named exactly DroPE, on exactly this problem, exists and predates the session by eight months: arXiv 2512.12167, v1 2025-12-13, 'Extending the Context of Pretrained LLMs by Dropping Their Positional Embeddings' (Gelberg, Eguchi, Akiba, Cetin, Sakana AI). Its abstract: 'we break this key bottleneck by Dropping the Positional Embeddings of LMs after training (DroPE)'. The method is the inverse of the extension work above it — rather than repairing the positional signal so it survives further out, it removes the signal after pretraining following a short recalibration, and reports zero-shot context extension with no long-context finetuning. One detail does argue against the identification, and it is kept rather than smoothed over: §9 records V4 applying DroPE 'before annealing', inside training, while the paper drops positional embeddings *after* pretraining. So this page describes the published method and does NOT claim that V4's DroPE is that method.

**Why it matters:** §9's caution is about the V4 cookbook, and as a statement about V4 it stands — nothing public establishes what V4's step did. What does not stand is the broader impression the section leaves, that a reader who wants the mechanism has nowhere to look. There is a citation, and this page's job was to find it. It is also the entry where this page most nearly repeated the instructor's own failure mode: the first draft of this card asserted 'no public paper exists' without checking, which is precisely the confident sentence §18 warns about.

**Source:** arXiv 2512.12167, v1 date verified against the arXiv API by src/verify.py like every other date here; abstract fetched from https://arxiv.org/abs/2512.12167

### delta-rule-date — substantive

**The claim** (Session 8 transcript, §6 discussion): The delta rule dates from 2024. (Session transcript: 'that is how are this whole thing what we discuss is the delta net that paper came out in 2024'.)

**What the sources say:** Two different results are being collapsed into one date. The delta rule entered linear attention in 'Linear Transformers Are Secretly Fast Weight Programmers' (Schlag, Irie, Schmidhuber), arXiv v1 2021-02-22. That paper infers 'a memory capacity limitation of recent linearised softmax attention variants', proposes to 'replace the purely additive outer products by a delta rule-like programming instruction', and writes the update as read-then-write-the-difference — exactly the 40 to 55 arithmetic the lesson demonstrates. The 2024 paper (Yang et al., arXiv v1 2024-06-10) is titled 'Parallelizing Linear Transformers with the Delta Rule over Sequence Length', and opens by saying existing algorithms 'do not parallelize over sequence length' — it made the rule trainable at scale, which is why it was usable from 2024 and not from 2021. The 2024 paper credits the origin itself: 'Schlag et al. propose DeltaNet'. The rule is older than both: Widrow and Hoff, 1960, cited in the 2021 paper.

**Why it matters:** The three-year gap is the interesting part of the story rather than a rounding error — a clean case of an idea being correct and unusable at the same time, with the bottleneck in the training algorithm and not the mechanism. One precision note in the other direction: the fused spelling 'DeltaNet' appears in neither 2021 paper (Schlag et al. write 'Delta Network'), so it is the *rule* that dates to February 2021, not the name.

**Source:** arXiv API v1 dates: 2102.11174 = 2021-02-22, 2406.06484 = 2024-06-10, both checked on every build. Quotes from the two abstracts and from §5 of arXiv 2406.06484.

### nsa-which-bill — clarification

**The claim** (LMS §12): 'compression -> fewer entries stored' — §12 presents sequence compression as reducing what is stored, alongside top-k reducing what is read.

**What the sources say:** Not an error — a distinction worth drawing, because the published mechanism closest to §12's description does not behave the way the sentence would suggest. §12 attributes the mechanism to DeepSeek-V4's Compressed Sparse Attention and describes top-k running over the block *summaries*, ranked by a small low-rank indexer. For that mechanism as described, 'fewer entries stored' is internally coherent: if only summaries are retained for long-range history, storage genuinely falls. But the published paper nearest to it, Native Sparse Attention (arXiv 2502.11089), works differently in the way that matters here: its selected branch attends to the *original* tokens in the chosen blocks, so those tokens have to remain in the cache, and the block summaries are an addition to what is stored rather than a replacement for it. Its abstract claims speedups across decoding, forward and backward propagation and never claims a storage reduction; the paper frames the decode saving as how much KV cache must be *loaded*, and explicitly distinguishes itself from methods that focus on KV-cache reduction.

**Why it matters:** §3 is careful to separate the two bills, so which one a mechanism pays down is the whole question. Two mechanisms that both get called 'compressed sparse attention' can pay different bills: NSA banks compute and bandwidth, while DeepSeek's later DSA does get a memory saving — by sitting on top of MLA's latent cache, not from the sparsity.

**Source:** arXiv 2502.11089 §3.3.2 and §5.2, and its abstract. LMS §12 checked directly: the text contains no occurrence of 'NSA' or 'native sparse', and attributes the mechanism to DeepSeek-V4.

### alibi-metric — context

**The claim** (Required mechanism absent from the lesson body): Not an error in the lesson — a caveat this page adds, because ALiBi is on the required list and is usually described only by its headline result.

**What the sources say:** ALiBi's 'train short, test long' result is a perplexity result. The abstract states it that way: the model 'extrapolates to input sequences of length 2048, achieving the same perplexity as a sinusoidal position embedding model trained on inputs of length 2048'. Perplexity is dominated by the many easy local predictions and barely moves when one distant lookup fails.

**Why it matters:** This is §15's own warning running the other way. The lesson says a needle-in-a-haystack pass is not a complete long-context evaluation; the converse is that a perplexity pass is not either, and perplexity is the metric the whole extrapolation literature was built on. The further claim that a monotone recency penalty is structurally unable to retrieve something tens of thousands of tokens back is this page's inference from the mechanism, not a result quoted from the paper — at ALiBi's smallest head slope of 2^-8, a 40,000-token gap carries about 156 logits of penalty. The paper's own sliding-window analysis points the same way, conceding ALiBi 'might not be using contexts longer than the ones it was trained on'.

**Source:** Press, Smith & Lewis, arXiv 2108.12409 — abstract (the title names no metric) and the paper's sliding-window analysis. The 156-logit figure is arithmetic from the published slope schedule, labelled here as inference rather than a quoted result.

### Retracted

An independent model was pointed at every correction above and told to refute it, not confirm it. It killed the following. They are kept because a page that lists only the checks that found something is not reporting a check.

**rope-sign — what was claimed:** An earlier draft of this page accused §8 of an internal sign inconsistency: it derives R(iθ)q · R(jθ)k = q · R((j−i)θ)k and then states that the positional part of the score depends on i − j. The draft called it 'the kind of slip that survives review'.

**What refuted it:** The RoPE paper does the same thing, in the same document. It states its headline requirement as an inner product equal to g(x_m, x_n, m−n) — query minus key, the lesson's i − j — while its own derivation produces the opposite-signed rotation R(Θ, n−m), and it uses n−m as g's third argument elsewhere. Dependence on (i−j) and dependence on (j−i) are the same statement about the same quantity, and the lesson's actual claim — that the score depends on the distance between the tokens and is unchanged when both move together — is correct either way.

**Why it was withdrawn:** The accusation held the lesson to a standard the field's own canonical reference does not meet. That is not a correction, it is a pedantry, and publishing it would have been unfair. It is kept here rather than deleted because a page that lists only the checks that found something is not reporting a check — and because this is what the adversarial pass was for: it was an independent model, prompted to refute rather than confirm, that killed this one.

**Source:** arXiv 2104.09864, §3.2 and §3.4.2.

### Checked and confirmed

A page that publishes only the discrepancies is not reporting a check. These were verified too, and they hold.

- **§10: 48 layers, 8 KV heads, head_dim 128, bf16, 32,768 tokens -> one user ≈ 6.44 GB; eight users ≈ 51.54 GB.** Correct. Recomputed from the formula on every build: 2 x 48 x 8 x 128 x 32,768 x 2 = 6,442,450,944 bytes = 6.4425 GB, and 51.54 GB at eight. The build refuses to draw the cost plane if that ever stops matching. _(src/chronology.py kv_bytes(); gate_cost_model() in src/verify.py.)_
- **§11: with 8 query heads, GQA at 2 KV heads 'stores one quarter as many K/V heads as MHA', so its KV cache is four times smaller.** Correct, and it is the cleanest statement of why GQA is a baseline rather than an answer: it changes the constant, not the growth. _(§10's formula is linear in kv_heads; 2/8 = 1/4.)_
- **§2 and §3: six hundred tokens give 360,000 scores; T=10,000 gives 100,000,000; T=100,000 gives 10,000,000,000.** Correct. Also checked in the other direction — the page's own engine computes the full T x T score matrix and the causal mask leaks exactly zero weight to the future, which is assertion A2. _(Arithmetic, and site/engine.js assertion A2.)_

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
| `src/verify.py` | the seven gates — dates, required coverage, lesson audit, cost model, honest trade, response chain, and sourced findings |
| `src/build_data.py` | evaluates the cost curves and emits `site/data.js`; refuses on an unverified record |
| `src/build_readme.py` | emits this README |
| `site/engine.js` | the one attention layer every mechanism configures, and the four assertions |
| `site/plot.js` | the two-bills plane |
| `site/app.js` | rendering; contains no facts about any mechanism |
| `output/verification.json` | what was checked, and what each date was checked against |
| `output/lesson_audit.json` | the derived lesson-coverage scan, with the matched text |

---

_Generated by `src/build_readme.py` from a record that passed `src/verify.py`. 32 mechanisms; 30 dates verified against the arXiv API; 2 with no arXiv record, each stating its own evidence boundary._
