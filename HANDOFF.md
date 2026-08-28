# Session 8 — HANDOFF (paused 28 Aug 2026)

Everything below is on disk and committed. Nothing is running. Nothing is
provisioned, nothing is deployed, nothing is pushed. **$0.00 spent** — this
assignment is entirely local, no GPU, no EC2.

    cd Session_8/assignment
    python3 src/verify.py      # PASS: 32 records, 18/18 required, 30 arXiv dates verified
    python3 -m http.server -d site 8080

---

## State: BUILT AND PASSING, one edit half-finished

The deliverable works end to end. The site renders (verified in Chrome: 32 cards,
8 era bands, 4/4 in-page assertions PASS, 18 audit rows, 32 source rows, no
console errors, canvas painted). Artifacts rebuild byte-identically.

### Resolved 28 Aug 2026 — the corrections block is rewritten

The adversarial pass broke 3 of my 4 corrections. All of them are now dealt
with, and the record carries the outcome rather than quietly dropping it:

- `rope-sign` **RETRACTED** into a new `RETRACTIONS` list, rendered on the page
  and in the README. The RoPE paper states the dependence as `m-n` while
  deriving `R(theta, n-m)` and uses both signs in one document, so the
  accusation held the lesson to a standard the field's own reference does not
  meet.
- `nsa-which-bill` **downgraded to a clarification.** LMS section 12 never
  mentions NSA — it attributes the mechanism to DeepSeek-V4 and describes top-k
  over *summaries* via a low-rank indexer, which is DSA lineage. For the
  mechanism as the lesson describes it, "fewer entries stored" is coherent. The
  NSA-specific caution stands and is now framed as a distinction between two
  things that share a name, not as an error.
- `drope-boundary` **promoted from a confirmation to the strongest correction on
  the page** — the paper exists (arXiv 2512.12167).
- `alibi-metric` sourcing fixed: the title names no metric, and the
  40,000-token retrieval claim is labelled as this page's inference from the
  slope schedule rather than a quoted result.
- `delta-rule-date` **survived all four attacks** and is unchanged apart from a
  precision note: the fused spelling "DeltaNet" is in neither 2021 paper, so it
  is the *rule* that dates to Feb 2021, not the name.

Two rendering bugs found and fixed at the same time: the record writes emphasis
as `*word*` and 63 of those were rendering as literal asterisks; and the
corrections heading no longer described a section that now also retracts and
confirms. The emphasis fix escapes HTML first and promotes asterisk pairs
second, which is adversarially tested — a `<script>` in a record field stays
inert while `*word*` becomes `<em>`.

**Nothing is pending.** Deploy and push remain yours.

## What the adversarial pass found (D11 — keep this, it is the record)

Three validators ran against primary sources. **They broke 8 things.** All the
card-level and attribution fixes are APPLIED and verified. Only the corrections
block is outstanding.

### APPLIED — mechanism/content errors

| # | what was wrong | fixed to |
|---|---|---|
| 1 | MLA card said DeepSeek-V2 uses "32 heads x 128 dims = 4,096" of full K/V. **The 4,096 was fabricated** and the head count is wrong. | 128 heads at 128 dims → 2x128x128 = **32,768** numbers/token/layer vs MLA's 512+64 = **576**, about **57x** narrower |
| 2 | MLA card credited "93.3% cache / 42.5% training cost / 5.76x throughput" to MLA. **These are whole-model DeepSeek-V2 (236B MoE) vs DeepSeek 67B (dense, 95 layers vs 60)** — they bundle in the MoE change and a layer-count change, and the paper attributes the training saving to sparsity. | Now uses Table 1's per-token-per-layer figure, which isolates MLA. Added a "WATCH THE DENOMINATOR" note explaining the trap. |
| 3 | ALiBi card said the paper measured "sinusoidal, rotary and learned encodings". The third baseline is **T5's learned *relative* bias**; learned absolute isn't in it (nothing to evaluate past the table) — which contradicted my own learned-absolute card. | corrected |
| 4 | ALiBi card said "evaluates at 2,048 and beyond with no degradation". **Overstated** — perplexity bottoms out around 2x training length then rises; the paper's claim is *parity* with a sinusoidal model trained at 2048. | restated as the paper states it |
| 5 | YaRN card said the temperature "folds into the existing 1/sqrt(d_k)". **Wrong mechanism** — the paper scales the cached complex RoPE embeddings by sqrt(1/t). | corrected |
| 6 | Longformer card called dilated windows a widening of reach "for free". Dilation is 2 heads, upper layers, char-level LM only, and the paper reports it **hurting** in pretrain-finetune. | corrected |

### APPLIED — attribution errors

| # | what was wrong | fixed to |
|---|---|---|
| 7 | NSA authors given as "DeepSeek-AI". **The paper is not corporately authored** — 15 named people, first author Jingyang Yuan. | "Yuan et al."; venue also updated to ACL 2025 **Best Paper Award** |
| 8 | DeltaNet-parallel authors "Yang, Wang, Zhang, Kim" — **drops Yikang Shen** while reading as a complete list | "Yang, Wang, Zhang, Shen, Kim" |
| 9 | Diacritics: Lebron, Re | Lebrón, Ré |
| 10 | learned_absolute venue "NeurIPS 2017" attributed ConvS2S to NeurIPS | "NeurIPS 2017 (transformer); ICML 2017 (ConvS2S)" |

### APPLIED — two upgrades that made the record stronger

**NTK-aware scaling now has an exact, archived timestamp.** It was dated to the
month with a "cannot machine-verify" caveat. A Wayback snapshot of the thread
taken 37 minutes after posting embeds the post's own element:

    created-timestamp="2023-06-29T08:21:29.413000+0000" author="bloc97"

I fetched and confirmed that snapshot myself. Date is now **2023-06-29** — two
days after the Position Interpolation paper it corrects. Still `community_post`
(no paper exists), but the evidence is now a primary artifact, not a citation.
Snapshot URL is in the record.

🔴 **DroPE has a real paper, and my card said it didn't.** I had written the
DroPE entry as `course_record` / "no public paper exists" and built an evidence
boundary around that. **It is false.** The paper is:

> **arXiv 2512.12167**, v1 **2025-12-13** — *"Extending the Context of
> Pretrained LLMs by Dropping Their Positional Embeddings"*, Gelberg, Eguchi,
> Akiba, Cetin (Sakana AI). Abstract: *"we break this key bottleneck by
> Dropping the Positional Embeddings of LMs after training (DroPE)"*.

Verified against the arXiv API directly, and the abstract fetched. Eight months
before the session. The card is rewritten to describe the published method.

**The wrinkle, which is kept explicitly and must not be flattened:** §9 says V4
applied DroPE *"before annealing"* — inside training — while this paper drops
PEs *after* pretraining and makes zero-shot extension its headline. So the page
describes the published method and **does not claim V4's DroPE is this method**.
§9's caution about the V4 record stands; what does not stand is "no paper exists".

Result: `course_record` count went 1 → 0. All 30 non-forum dates now verify
against arXiv.

---

## PENDING EDITS — do these first on resume

All in `src/chronology.py`, in the `CORRECTIONS` / `CONFIRMATIONS` block near
the bottom. Then rerun verify + both builds + commit.

### 1. RETRACT `rope-sign` entirely

My correction accused §8 of a sign inconsistency: it derives `R((j-i)θ)` then
states the dependence as `i-j`. **The RoPE paper itself does the same thing.**
arXiv 2104.09864 states the headline as `⟨f_q(x_m,m), f_k(x_n,n)⟩ = g(x_m, x_n,
m−n)` (query minus key, i.e. the lesson's `i-j`) while its own derivation
produces `R_{Θ,n−m}` — and it uses `n−m` as g's third argument elsewhere in the
same document. Dependence on `(i-j)` and on `(j-i)` are the same statement.

Calling this "the kind of slip that survives review" accuses the instructor of
an error the canonical paper commits by the same standard. **Retract it.**

Do not simply delete it — move it to a new `RETRACTIONS` list and render it on
the page. That is the honest version and it is the more interesting one: I
thought this was a slip, checked the primary source, and found the field's own
reference does it too. (D12 — put the falsification in the deliverable.)

*If anything there is imprecise it is "That is the distance between the tokens"
— distance is unsigned, the score depends on the signed offset. Optional, minor,
and my correction did not flag it.*

### 2. REVISE `nsa-which-bill`

The NSA *facts* survived (§3.3.2 keeps original keys/values; §5.2 frames the
saving as KV-cache **loading**; the abstract claims decode/forward/backward
speedups and never claims storage reduction; the paper explicitly distinguishes
itself from KV-cache-reduction methods).

**But the premise is wrong.** §12 never mentions NSA — grep the LMS: zero hits
for "NSA" or "native sparse". It attributes the mechanism to *DeepSeek-V4's
Compressed Sparse Attention* and describes top-k over **summaries** via "a small
low-rank indexer" — that is DSA lineage, not NSA (whose selected branch reads
original tokens). For the mechanism **as the lesson describes it**, "compression
→ fewer entries stored" is internally coherent.

Rewrite as a *clarification, not a correction*: the caution applies specifically
to NSA, the published mechanism closest to §12's description; §12's own described
mechanism does store fewer entries. Drop the implication that the lesson erred.

### 3. Replace the `drope-boundary` CONFIRMATION with a correction

It currently praises §9 for drawing the boundary well, on the premise there is
no resolvable source. That premise is false (see above). Rewrite as a
correction — a paper of exactly that name on exactly that problem exists and
predates the session — while preserving the genuine wrinkle (before-annealing vs
after-training) and crediting §9's caution about the *V4 record*, which stands.

This is now the strongest and most useful finding on the page: it hands the
instructor a citation for something he told the cohort had none.

### 4. Fix `alibi-metric` sourcing

- Source line says the perplexity framing is "stated in the paper's **title** and
  abstract". The title contains no metric. Abstract only.
- "structurally unable to retrieve something 40,000 tokens back" is my inference
  (min slope 2^-8 x 40,000 ≈ 156 logits of penalty — the arithmetic is
  defensible), not a quoted result. **Label it as inference.**

### 5. `delta-rule-date` — SURVIVED, one precision nit

All four attacks failed; keep it. But: the literal string **"DeltaNet" appears
in neither 2021 paper** — Schlag et al. write "Delta Network", Irie et al.
(2106.06295, June 2021) write "Delta Net"; the fused spelling is later. Do not
claim the *name* dates to Feb 2021 — claim the *rule* does. Note that the 2024
paper itself says "Schlag et al. propose DeltaNet", which is what makes the
correction land.

### 6. Add a `RETRACTIONS` gate

`gate_findings()` in `src/verify.py` requires a source on every correction and
confirmation. Extend it to the new `RETRACTIONS` list, and require each entry to
carry what was claimed, what refuted it, and the source.

---

## Also still open (not blocking)

- **Deploy + push are yours.** `netlify.toml` is written (`publish = "site"`,
  no build command). README has two placeholders: `_add the deploy URL here_`
  and `_add the repository URL here_`. Per S5/S7 precedent I built and committed
  locally and left publishing to you.
- **Screenshots of the page come back ~600px stale** — a capture artifact, not a
  layout bug. Verified rendering instead via DOM geometry, computed styles,
  hit-testing every viewport band, and reading canvas pixels back (33,621
  painted, 1,443 of the accent colour). I have no picture of the middle of the
  page to show you.
- The NSA "COULD NOT VERIFY" residue: nothing inside the V4 record itself
  (LightningLM V4 / DeepSeek-V4) was checkable — no public tech report.

---

## What is built

`src/chronology.py` is the whole record — 32 mechanisms, the 18 required slugs
transcribed verbatim from §18, the cost model, the findings. Nothing about any
mechanism is written anywhere else; the site, README and audit tables are all
generated from it (D19).

**Six gates, every one negative-tested (D28):**

| gate | stops | proven to fail on |
|---|---|---|
| required coverage | shipping without one of the 18 | removing `alibi` from `covers` |
| dates | a wrong launch date | RoPE moved one day |
| lesson audit | hand-labelling the coverage claim | derived by scanning the lesson text |
| cost model | a plane drawn from a formula that misses §10 | unknown cost kind raises |
| honest trade | a mechanism with no downside (§18's own rule) | thin `gives_up` |
| chain | a problem→response edge pointing forward in time | Reformer → NSA |

**Lesson-coverage audit (computed, not asserted): 9 of 18 required mechanisms
have no lesson content** — 6 absent (sinusoidal, ALiBi, sliding window,
attention sinks, Gated DeltaNet, MLA), 3 named-only (absolute learned, NTK-aware,
YaRN). The matched text is published beside each verdict.

**Four in-page assertions, recomputed on every load:** §4 regrouping identity
holds to 1.8e-15 with softmax off and breaks by 8.28 with it on; causal mask
leaks exactly 0; RoPE shift-invariance to 4.4e-16; add-only returns 95 where the
delta rule returns 55.

## File map

| path | what |
|---|---|
| `src/chronology.py` | the record — 32 mechanisms, 18 required slugs, cost model, findings |
| `src/verify.py` | the six gates |
| `src/build_data.py` | cost curves → `site/data.js`; refuses on an unverified record |
| `src/build_readme.py` | → `README.md` |
| `site/engine.js` | the one attention layer every mechanism configures + the 4 assertions |
| `site/plot.js` | the two-bills plane |
| `site/app.js` | rendering only; contains no facts |
| `output/verification.json` | what was checked and against what |
| `output/lesson_audit.json` | the derived coverage scan with matched text |
