"""
Session 8 — the chronology, as data.

Every mechanism on the page is one record here. Nothing about a mechanism is
written anywhere else: the site, the README and the audit tables are all
generated from this file (D19 — if a fact cannot be generated, it does not
appear).

Two fields are load-bearing and are checked by src/verify.py before anything
is emitted:

  covers      the instructor's own §18 slugs this card is responsible for.
              verify.py asserts all 18 are claimed. The failure he described —
              "you don't know it missed something" — is made structural.

  date_kind   how the date is evidenced. `arxiv_v1` dates are checked against
              the arXiv API and a mismatch raises. There is no fallback and no
              default (D31/D35): a date that cannot be verified cannot ship.
"""

# ---------------------------------------------------------------------------
# Where this is published. §18 asks for the live link and the repository, so
# they live in the record and are emitted into the README rather than typed
# into it (D19 — if a fact cannot be generated it does not appear).
# ---------------------------------------------------------------------------
DEPLOY = {
    "live": "https://era-v5-s8-attention.netlify.app",
    "repo": "https://github.com/SXD390/era-v5-session8-attention-chronology",
}

# ---------------------------------------------------------------------------
# The instructor's minimum coverage list, transcribed verbatim from LMS §18:
#
#   "Standard attention, absolute learned positions, sinusoidal, RoPE, ALiBi,
#    MQA, GQA, sliding window, attention sinks, NTK-aware scaling, YaRN, linear
#    attention, the delta rule and Gated DeltaNet, MLA, sparse and top-k
#    attention, DeepSeek's compressed sparse attention, and DroPE."
# ---------------------------------------------------------------------------
REQUIRED = [
    ("standard_attention",                   "Standard attention"),
    ("absolute_learned_positions",           "Absolute learned positions"),
    ("sinusoidal",                           "Sinusoidal"),
    ("rope",                                 "RoPE"),
    ("alibi",                                "ALiBi"),
    ("mqa",                                  "MQA"),
    ("gqa",                                  "GQA"),
    ("sliding_window",                       "Sliding window"),
    ("attention_sinks",                      "Attention sinks"),
    ("ntk_aware_scaling",                    "NTK-aware scaling"),
    ("yarn",                                 "YaRN"),
    ("linear_attention",                     "Linear attention"),
    ("delta_rule",                           "The delta rule"),
    ("gated_deltanet",                       "Gated DeltaNet"),
    ("mla",                                  "MLA"),
    ("sparse_and_topk_attention",            "Sparse and top-k attention"),
    ("deepseek_compressed_sparse_attention", "DeepSeek's compressed sparse attention"),
    ("drope",                                "DroPE"),
]

# Deciding, by scanning the lesson text itself, whether each required mechanism
# was actually EXPLAINED, merely NAMED, or is ABSENT from the lesson body.
#
# Two probe sets, because a raw keyword count cannot tell the two apart. The
# lesson says "A stored absolute position table is out" and describes RoPE as
# replacing "a finite lookup table" — four hits for absolute positions, none of
# which teach it. So `teach` probes look for the mechanism being *defined*, and
# `name` probes for any mention at all. verify.py also records the matching
# snippets, so every verdict on the published audit can be checked by reading
# what actually matched (D19 — the audit is derived, not asserted).
LESSON_PROBES = {
    "standard_attention": {
        "teach": ["scaled dot-product", "causal mask", "weighted sum"],
        "name":  ["attention"]},
    "absolute_learned_positions": {
        "teach": ["learned position embedding", "one row per position",
                  "trainable position table", "learned absolute"],
        "name":  ["absolute position", "lookup table", "lookup-table"]},
    "sinusoidal": {
        "teach": ["sinusoidal"], "name": ["sinusoidal", "sine and cosine"]},
    "rope": {
        "teach": ["rotate the arrow", "rotation angle", "relative rotation", "rotary"],
        "name":  ["RoPE"]},
    "alibi": {
        "teach": ["linear bias", "ALiBi"], "name": ["ALiBi"]},
    "mqa": {
        "teach": ["multi-query attention", "one K/V head"], "name": ["MQA"]},
    "gqa": {
        "teach": ["grouped-query attention", "share one K/V head", "shared K/V head"],
        "name":  ["GQA"]},
    "sliding_window": {
        "teach": ["sliding window", "sliding-window"], "name": ["sliding window", "window of"]},
    "attention_sinks": {
        "teach": ["attention sink"], "name": ["attention sink", "sink token"]},
    "ntk_aware_scaling": {
        "teach": ["NTK-aware scaling changes", "changing the base"],
        "name":  ["NTK-aware", "NTK aware"]},
    "yarn": {
        "teach": ["YaRN works", "by-parts"], "name": ["YaRN"]},
    "linear_attention": {
        "teach": ["linear attention", "running state", "fixed-size state"],
        "name":  ["linear attention"]},
    "delta_rule": {
        "teach": ["delta rule", "write only that difference", "write the correction"],
        "name":  ["delta rule", "delta"]},
    "gated_deltanet": {
        "teach": ["Gated DeltaNet", "gated delta"], "name": ["Gated DeltaNet"]},
    "mla": {
        "teach": ["latent attention", "Multi-head Latent"], "name": ["MLA", "latent attention"]},
    "sparse_and_topk_attention": {
        "teach": ["top-k attention", "keep the best k", "highest k survive"],
        "name":  ["sparse attention", "top-k"]},
    "deepseek_compressed_sparse_attention": {
        "teach": ["Compressed Sparse Attention", "block summaries", "sequence compression"],
        "name":  ["compressed sparse", "sequence compression"]},
    "drope": {
        "teach": ["DroPE"], "name": ["DroPE"]},
}

# ---------------------------------------------------------------------------
# Reference model for the two-bills plane. These are the lesson's own numbers:
# §10 uses "48 layers, 8 KV heads, head dimension 128 and bf16" as its yardstick
# and reports 6.44 GB for one user at 32,768 tokens. Our formula must reproduce
# that exactly, and verify.py asserts it does before the plane may be drawn.
# ---------------------------------------------------------------------------
REF = {
    "layers": 48,
    "q_heads": 32,          # d_model 4096 / head_dim 128 — §16 notes V4's geometry
    "head_dim": 128,        # "derived around a width of 4,096"
    "bytes_per_number": 2,  # bf16
    "d_model": 4096,
}
LESSON_CHECK = {"kv_heads": 8, "T": 32768, "expect_gb": 6.44}

# Log grid the plane is evaluated on. Computed once here in Python; the JS only
# plots the emitted numbers, so there is exactly one implementation of the cost
# model (D34: import the value, never restate it).
T_GRID = [2 ** e for e in range(10, 25)]   # 1K .. 16M


# ---------------------------------------------------------------------------
# The two bills, evaluated.
#
# §3 names them: compute (roughly T^2) and KV-cache memory (roughly T). Every
# cost-axis mechanism in the chronology moves one or both. Two deliberate
# choices here:
#
#  * COMPUTE is split into `score_pairs` and `value_pairs`. §7 makes exactly
#    this distinction — naive top-k reduces the values you combine but still
#    scores every key, so "it does not remove the cost of scoring every
#    candidate." A single FLOP number would hide the catch the lesson spends
#    half a section on.
#
#  * CACHE is bytes actually retained per sequence. A mechanism only gets a
#    cache saving if it genuinely stores less — see the note on `nsa_2025`,
#    where the compute saving is real and the storage saving is not.
# ---------------------------------------------------------------------------

def kv_bytes(kv_heads, T, ref=REF):
    """§10's formula: 2 x layers x kv_heads x head_dim x T x bytes_per_number."""
    return 2 * ref["layers"] * kv_heads * ref["head_dim"] * T * ref["bytes_per_number"]


def evaluate(rec, T, ref=REF):
    """Return {score_pairs, value_pairs, cache_bytes} for one record at length T.

    Raises on an unknown kind. A cost model that silently falls through to a
    default would put an invented coordinate on the plane (D31/D35).
    """
    c = rec.get("cost")
    if c is None:
        return None

    # ---- compute ---------------------------------------------------------
    comp, p = c["compute"]["kind"], c["compute"]
    full = T * (T + 1) / 2                      # causal: every query, every earlier key
    if comp == "full":
        score = value = full
    elif comp == "window":                      # each query sees min(T, w) keys
        score = value = T * min(T, p["w"])
    elif comp == "strided":                     # Sparse Transformer: O(T sqrt(T))
        score = value = T * (T ** 0.5)
    elif comp == "lsh":                         # Reformer: O(T log T), bucket-local
        score = value = T * max(1.0, __import__("math").log2(T)) * p.get("rounds", 4)
    elif comp == "low_rank":                    # Linformer: K,V projected T -> k
        score = value = T * p["k"]
    elif comp == "linear":                      # one state update + one read per token
        score = value = T
    elif comp == "topk_naive":                  # §7's catch, stated as arithmetic
        score, value = full, T * p["k"]
    elif comp == "nsa":                         # compress -> rank -> read selected + window
        m, n, w = p["m"], p["n"], p["w"]
        score = T * (T / m) + T * (n * m) + T * min(T, w)
        value = T * (n * m) + T * min(T, w) + T * (T / m)
    elif comp == "hybrid":                      # §13: a schedule, not a single layer
        g = p["attn_layers"] / p["total_layers"]
        score = value = g * full + (1 - g) * T
    else:
        raise ValueError("unknown compute kind: %r in %s" % (comp, rec["slug"]))

    # ---- cache -----------------------------------------------------------
    ck, q = c["cache"]["kind"], c["cache"]
    if ck == "kv":
        cache = kv_bytes(q["kv_heads"], T)
    elif ck == "kv_window":                     # rolling buffer + any pinned sinks
        cache = kv_bytes(q["kv_heads"], min(T, q["w"] + q.get("sinks", 0)))
    elif ck == "latent":                        # MLA: one compressed vector per token
        cache = ref["layers"] * q["dim"] * T * ref["bytes_per_number"]
    elif ck == "state":                         # fixed-size recurrent state, constant in T
        cache = ref["layers"] * q["dim"] * q["dim"] * ref["bytes_per_number"]
    elif ck == "kv_plus_blocks":                # full KV retained, plus block summaries
        cache = kv_bytes(q["kv_heads"], T) + kv_bytes(q["kv_heads"], T / q["m"])
    elif ck == "hybrid":
        g = q["attn_layers"] / q["total_layers"]
        cache = (g * kv_bytes(q["kv_heads"], T)
                 + (1 - g) * ref["layers"] * q["dim"] * q["dim"] * ref["bytes_per_number"])
    else:
        raise ValueError("unknown cache kind: %r in %s" % (ck, rec["slug"]))

    return {"score_pairs": score, "value_pairs": value, "cache_bytes": cache}


# ---------------------------------------------------------------------------
# THE CHRONOLOGY
#
# Ordered by the date the technique actually appeared, per §18: "Do not arrange
# the techniques in the order I taught them today. Do not group them into a
# neat taxonomy first." Cards sharing a date carry `order` to break the tie.
#
# `axis` decides where a card is drawn. Position schemes get no coordinate on
# the cost plane — inventing a compute or cache delta for RoPE would be exactly
# the confident-looking fabrication this assignment tests for. They render on a
# separate reach lane instead, which is also where §9's distinction between a
# length that is *defined* and one that is *earned* belongs.
# ---------------------------------------------------------------------------

MECHANISMS = [

# =========================== 2017: the baseline ============================
{
  "slug": "mha_2017", "short": "MHA", "order": 0,
  "name": "Scaled dot-product attention & multi-head attention",
  "date": "2017-06-12", "date_kind": "arxiv_v1", "arxiv_id": "1706.03762",
  "paper": "Attention Is All You Need", "authors": "Vaswani et al.",
  "venue": "NeurIPS 2017",
  "covers": ["standard_attention"], "axis": "cost", "lesson": "§2",
  "era": "The baseline",
  "problem":
    "Recurrent encoder-decoders processed a sequence one step at a time, so training could not be "
    "parallelised across the time axis and the path between two distant tokens ran through every step "
    "between them. Attention already existed as an add-on to those models (Bahdanau et al., 2014) for "
    "aligning a decoder to an encoder. What 2017 did was delete the recurrence and keep only the "
    "attention.",
  "responds_to": [],
  "mechanism":
    "Each token vector is projected three ways: a query (what am I looking for), a key (what do I "
    "contain), a value (what will I hand over if chosen). Score every query against every key with a "
    "dot product, divide by sqrt(d_k) so the scores do not grow with width, add a mask of -inf at every "
    "future position, softmax each row into weights that sum to one, and return the weighted sum of the "
    "values. Multi-head runs h of these in parallel over d_model/h-wide subspaces and concatenates, so "
    "different heads can attend on different grounds.",
  "buys":
    "Full parallelism across the sequence during training, and a constant-length path between any two "
    "positions — token 4,000 can read token 3 in one step. Softmax gives every query a fresh, "
    "query-specific distribution over the exact keys, which is the property every later approximation "
    "is measured against.",
  "gives_up":
    "Every token is compared with every token: T=1,000 is a million scores, T=100,000 is ten billion. "
    "And the mechanism is order-blind — two identical tokens at different positions produce identical "
    "queries, keys and values, so position has to be supplied from outside. Both bills in the session "
    "start here.",
  "choose_when":
    "Whenever T^2 is affordable. It remains the highest-quality option per unit of context; nine years "
    "of work has gone into approximating it, not improving it.",
  "next_problem":
    "Two separate bills, which grow at different rates and get paid at different moments: compute (~T^2, "
    "paid during training and prefill) and KV cache (~T, paid per user during generation).",
  "cost": {"compute": {"kind": "full"}, "cache": {"kind": "kv", "kv_heads": REF["q_heads"]}},
  "engine": {"posScheme": "none", "maskKind": "causal", "kvHeads": 8, "softmax": True, "stateRule": "none"},
},

{
  "slug": "learned_absolute_2017", "short": "Learned absolute", "order": 1,
  "name": "Absolute learned position embeddings",
  "date": "2017-06-12", "date_kind": "arxiv_v1", "arxiv_id": "1706.03762",
  "paper": "Attention Is All You Need (§3.5); earlier in Convolutional Sequence to Sequence "
           "Learning, arXiv 1705.03122, 2017-05-08",
  "authors": "Vaswani et al.; Gehring et al.",
  "venue": "NeurIPS 2017 (transformer); ICML 2017 (ConvS2S)",
  "covers": ["absolute_learned_positions"], "axis": "position", "lesson": "§16",
  "era": "The baseline",
  "problem":
    "Attention is permutation-equivariant. 'the cat sat' and 'sat cat the' produce the same set of "
    "outputs. Something has to tell the model which token came first.",
  "responds_to": ["mha_2017"],
  "mechanism":
    "A trainable table P with one row per position, added to the token embedding: x_i = E[token_i] + "
    "P[i]. Nothing else in the architecture changes. Worth noting for the chronology: this is not a "
    "transformer invention — ConvS2S used learned position embeddings a month earlier, and the "
    "transformer paper adopts it as one of two options it compares.",
  "buys":
    "The simplest thing that works. Zero mechanism, learns whatever positional structure the data "
    "actually has, and costs one embedding lookup.",
  "gives_up":
    "A hard wall at L_max: there is no row for position L_max+1, so the model cannot be evaluated one "
    "token beyond its table. And each row's effective learning rate is set by how often that position "
    "appears in training, so the far end of the table is systematically undertrained — a table with "
    "8,192 rows does not mean 8,192 usable positions.",
  "choose_when":
    "A fixed, known, modest context that will never be exceeded. Encoder classifiers, not "
    "long-context decoders.",
  "next_problem":
    "How do you get a position signal that is defined at a length you did not train on?",
  "reach": {"defined_beyond_training": False,
            "note": "No row exists past L_max. This is the wall §16 rules out for V5."},
  "engine": {"posScheme": "learned"},
},

{
  "slug": "sinusoidal_2017", "short": "Sinusoidal", "order": 2,
  "name": "Sinusoidal position encoding",
  "date": "2017-06-12", "date_kind": "arxiv_v1", "arxiv_id": "1706.03762",
  "paper": "Attention Is All You Need (§3.5)", "authors": "Vaswani et al.",
  "venue": "NeurIPS 2017",
  "covers": ["sinusoidal"], "axis": "position", "lesson": None,
  "era": "The baseline",
  "problem": "A learned table has no row past its last one.",
  "responds_to": ["learned_absolute_2017"],
  "mechanism":
    "Replace the table with a fixed function: PE(pos, 2i) = sin(pos / 10000^(2i/d)), PE(pos, 2i+1) = "
    "cos(pos / 10000^(2i/d)). Each dimension pair is a sinusoid of a different wavelength, so a "
    "position is encoded as a pattern across frequencies. Still added to the input embedding.",
  "buys":
    "Evaluable at any position — no table, no wall. And because PE(pos+k) is a fixed linear function of "
    "PE(pos), relative offsets are in principle linearly recoverable, which was the paper's stated "
    "reason for preferring it: it 'may allow the model to extrapolate to sequence lengths longer than "
    "the ones encountered during training.'",
  "gives_up":
    "That hypothesis did not hold. The signal is still absolute and still *added to the input*, so the "
    "relative structure has to survive the Q and K projections and every layer above them. The paper "
    "itself reports 'nearly identical results' to the learned table, and later work measuring "
    "extrapolation directly found sinusoidal degrades quickly past training length — that measurement "
    "is ALiBi's opening argument, four years later.",
  "choose_when":
    "Honestly, rarely now. Its historical importance is that it framed the goal — a position rule "
    "defined by a function rather than a table — which RoPE achieved by moving the rule out of the "
    "input and into the score.",
  "next_problem":
    "Being defined at any length is not the same as working at any length. That gap is still open in "
    "§9 of this lesson, eight years later.",
  "reach": {"defined_beyond_training": True, "earned_beyond_training": False,
            "note": "Defined everywhere; measured to degrade quickly past training length."},
  "engine": {"posScheme": "sinusoidal"},
},

# ==================== 2018-2019: the first responses =======================
{
  "slug": "relative_shaw_2018", "short": "Relative positions", "order": 0,
  "name": "Relative position representations",
  "date": "2018-03-06", "date_kind": "arxiv_v1", "arxiv_id": "1803.02155",
  "paper": "Self-Attention with Relative Position Representations",
  "authors": "Shaw, Uszkoreit, Vaswani", "venue": "NAACL 2018",
  "covers": [], "axis": "position", "lesson": None, "addition": True,
  "era": "The first responses",
  "problem":
    "Absolute encodings answer 'where am I' when what attention actually compares is a pair — what a "
    "query needs is 'how far away is that key'.",
  "responds_to": ["sinusoidal_2017", "learned_absolute_2017"],
  "mechanism":
    "Move position out of the input and into the attention operation itself: add a learned embedding "
    "indexed by the clipped relative offset (i - j) to the key (and optionally the value) inside the "
    "score computation.",
  "buys":
    "Position becomes a property of the pair, not of the token. Translation-invariant by construction, "
    "and it improved translation quality over both 2017 options.",
  "gives_up":
    "Offsets are clipped at a maximum distance, so it re-introduces a horizon. It adds a term to the "
    "attention inner loop, which costs memory and makes fused kernels harder — the reason T5's later "
    "variant simplified it to a scalar bias per bucket.",
  "choose_when":
    "Mostly of historical importance now, but it is the fork in the road: every position scheme after "
    "this is relative. RoPE and ALiBi are two different answers to the question this paper asked.",
  "next_problem":
    "Can you get relative position without adding a learned tensor to the score at all?",
  "reach": {"defined_beyond_training": True, "earned_beyond_training": False,
            "note": "Clipped at a maximum offset, so distances beyond the clip are indistinguishable."},
},

{
  "slug": "transformer_xl_2019", "short": "Transformer-XL", "order": 0,
  "name": "Segment recurrence (Transformer-XL)",
  "date": "2019-01-09", "date_kind": "arxiv_v1", "arxiv_id": "1901.02860",
  "paper": "Transformer-XL: Attentive Language Models Beyond a Fixed-Length Context",
  "authors": "Dai, Yang, Yang, Carbonell, Le, Salakhutdinov", "venue": "ACL 2019",
  "covers": [], "axis": "cost", "lesson": "§14", "addition": True,
  "era": "The first responses",
  "problem":
    "Training chops a long document into fixed segments and throws away the state at each boundary. A "
    "token at the start of segment 2 has no access to segment 1 at all — the paper calls this context "
    "fragmentation.",
  "responds_to": ["mha_2017"],
  "mechanism":
    "Cache the previous segment's hidden states and let the current segment attend to them, with a "
    "stop-gradient on the cached states so the training graph does not extend backwards through the "
    "whole document. Reusing states makes absolute positions ambiguous (both segments would start at "
    "position 0), so it also introduces a relative positional encoding.",
  "buys":
    "Context that outlives the segment, and much faster evaluation because you extend the cache instead "
    "of recomputing an overlapping window.",
  "gives_up":
    "Memory for the cached segment, and the recurrence is not trained through — the model learns to "
    "*read* carried state without ever getting a gradient for how that state was *written*.",
  "choose_when":
    "Any time you must chunk a document that is longer than your window.",
  "next_problem":
    "The carried state is a full segment of hidden states, so it grows with how much history you want.",
  "note":
    "This is the direct ancestor of §14's Memory Stream, which is the same idea compressed to a single "
    "model-width vector — and it keeps the same stop-gradient rule, for the same reason.",
  "cost": {"compute": {"kind": "window", "w": 4096},
           "cache": {"kind": "kv_window", "kv_heads": REF["q_heads"], "w": 4096}},
},

{
  "slug": "sparse_transformer_2019", "short": "Sparse Transformer", "order": 1,
  "name": "Factorised sparse attention",
  "date": "2019-04-23", "date_kind": "arxiv_v1", "arxiv_id": "1904.10509",
  "paper": "Generating Long Sequences with Sparse Transformers",
  "authors": "Child, Gray, Radford, Sutskever", "venue": "OpenAI, 2019",
  "covers": ["sparse_and_topk_attention"], "axis": "cost", "lesson": "§7",
  "era": "The first responses",
  "problem":
    "T^2. The paper wanted to model images and audio at tens of thousands of positions, where the dense "
    "score matrix does not fit.",
  "responds_to": ["mha_2017"],
  "mechanism":
    "Do not let every query see every key. Factorise the attention pattern across two head types — one "
    "attending locally, one attending at a fixed stride — so that any position can still reach any "
    "other in a small number of hops, while each individual head touches only O(sqrt(T)) positions.",
  "buys":
    "O(T sqrt(T)) instead of O(T^2), and it was demonstrated at sequence lengths of 12,288 on real "
    "generative tasks. The first serious demonstration that you do not need the full matrix.",
  "gives_up":
    "The pattern is fixed in advance and content-blind: it cannot decide that *this* query needs a key "
    "that the stride happens to skip. It needed custom GPU kernels, which in 2019 was a real barrier.",
  "choose_when":
    "Data with regular structure where a fixed geometric pattern is a good prior — images, audio, "
    "raster orders. Weaker for language, where the useful dependency is content-determined.",
  "next_problem":
    "If a fixed pattern is content-blind, can the pattern be chosen from the content? That is the "
    "question §7 asks, and it takes until 2025 to get a good answer.",
  "cost": {"compute": {"kind": "strided"},
           "cache": {"kind": "kv", "kv_heads": REF["q_heads"]}},
  "engine": {"maskKind": "strided"},
},

{
  "slug": "mqa_2019", "short": "MQA", "order": 2,
  "name": "Multi-query attention",
  "date": "2019-11-06", "date_kind": "arxiv_v1", "arxiv_id": "1911.02150",
  "paper": "Fast Transformer Decoding: One Write-Head is All You Need",
  "authors": "Noam Shazeer", "venue": "arXiv, 2019",
  "covers": ["mqa"], "axis": "cost", "lesson": "§11",
  "era": "The first responses",
  "problem":
    "Not compute — *bandwidth*. Generating one token requires reading the entire KV cache from memory, "
    "and at batch sizes that matter that read, not the arithmetic, is what sets the speed of decoding. "
    "This is the KV-cache bill being named four years before it became famous.",
  "responds_to": ["mha_2017"],
  "mechanism":
    "Keep all h query heads, but give the whole layer exactly one key head and one value head, shared "
    "by every query head. The queries still ask h different questions; there is only one set of "
    "keys and values to search.",
  "buys":
    "The cache shrinks by a factor of h — with 32 heads, a 32x cut — and the per-step memory traffic "
    "shrinks with it. Decoding gets dramatically faster.",
  "gives_up":
    "Quality. The paper itself reports a small degradation, and later work found MQA can be unstable to "
    "train and sensitive to how it is initialised. Every query head is now searching an index it did "
    "not get to specialise.",
  "choose_when":
    "Decode-throughput-critical serving where you can price the quality dip — or, in practice, when "
    "GQA's intermediate setting is unavailable.",
  "next_problem":
    "Is there something between 'every head has its own' and 'one for everybody'? The answer is "
    "obvious in hindsight and took until 2023.",
  "cost": {"compute": {"kind": "full"}, "cache": {"kind": "kv", "kv_heads": 1}},
  "engine": {"kvHeads": 1},
},

# ============= 2020: the efficient-transformer wave ========================
{
  "slug": "reformer_2020", "short": "Reformer", "order": 0,
  "name": "LSH attention (Reformer)",
  "date": "2020-01-13", "date_kind": "arxiv_v1", "arxiv_id": "2001.04451",
  "paper": "Reformer: The Efficient Transformer",
  "authors": "Kitaev, Kaiser, Levskaya", "venue": "ICLR 2020",
  "covers": [], "axis": "cost", "lesson": None, "addition": True,
  "era": "The efficient-transformer wave",
  "problem":
    "A fixed sparsity pattern is content-blind. But softmax weight is concentrated on a few keys — so "
    "the useful keys are the ones *nearest* the query in the dot-product sense. Can we find them "
    "without scoring everything?",
  "responds_to": ["sparse_transformer_2019"],
  "mechanism":
    "Locality-sensitive hashing. Hash queries and keys so that vectors with a large dot product land in "
    "the same bucket with high probability, sort by bucket, and attend only within a bucket. Several "
    "independent hash rounds reduce the chance of missing a neighbour. Reversible residual layers cut "
    "activation memory so depth stops costing storage.",
  "buys":
    "O(T log T), and it is the first *content-based* candidate selection — an early answer to the "
    "question §7 poses.",
  "gives_up":
    "LSH is probabilistic: a genuinely relevant key can land in the wrong bucket and simply be missed. "
    "It requires shared query/key projections, multiple rounds to be reliable, and a sort in the inner "
    "loop, and the constant factors mean it only pays off at very long sequences.",
  "choose_when":
    "Rarely today. Its interest is as the first serious attempt at learned candidate proposal, and as "
    "a case study in an approximation whose economics were destroyed by a faster exact baseline.",
  "next_problem":
    "Approximate selection can silently drop the key that mattered, and you cannot tell from the loss.",
  "cost": {"compute": {"kind": "lsh", "rounds": 4},
           "cache": {"kind": "kv", "kv_heads": REF["q_heads"]}},
},

{
  "slug": "longformer_2020", "short": "Longformer", "order": 1,
  "name": "Sliding window + global tokens",
  "date": "2020-04-10", "date_kind": "arxiv_v1", "arxiv_id": "2004.05150",
  "paper": "Longformer: The Long-Document Transformer",
  "authors": "Beltagy, Peters, Cohan", "venue": "arXiv, 2020",
  "covers": ["sliding_window"], "axis": "cost", "lesson": None,
  "era": "The efficient-transformer wave",
  "problem":
    "Documents are longer than 512 tokens and the useful context for most tokens is nearby — but not "
    "for all of them. A pure local window cannot answer a question posed at the top of the document.",
  "responds_to": ["sparse_transformer_2019"],
  "mechanism":
    "Each token attends to a window of w neighbours (with dilated windows on a couple of heads in the "
    "upper layers to widen the reach — the paper uses that for character-level modelling and reports "
    "dilation *hurting* in the pretrain-finetune setting, so it is not a free win), and a small "
    "hand-chosen set of *global* tokens attend to everything and are "
    "attended to by everything. The global set is task-specific: the question tokens in QA, the "
    "classification token in a classifier.",
  "buys":
    "O(T x w) — linear in T. Information still crosses long distances, because stacking L layers of "
    "width-w windows gives a receptive field of L x w, and the global tokens give a one-hop route for "
    "the positions that need it.",
  "gives_up":
    "Distant information now arrives *through* intermediate layers rather than directly, so it is "
    "summarised at each hop rather than read exactly. The global set has to be specified by a human who "
    "knows the task — which does not generalise to an open-ended decoder.",
  "choose_when":
    "Long documents where locality genuinely dominates and you can name the few anchors that need "
    "global reach. Still a sensible default for encoder tasks over long text.",
  "next_problem":
    "In a decoder you cannot know in advance which tokens deserve to be global.",
  "cost": {"compute": {"kind": "window", "w": 512},
           "cache": {"kind": "kv_window", "kv_heads": REF["q_heads"], "w": 512}},
  "engine": {"maskKind": "sliding", "w": 3},
},

{
  "slug": "linformer_2020", "short": "Linformer", "order": 2,
  "name": "Low-rank sequence projection (Linformer)",
  "date": "2020-06-08", "date_kind": "arxiv_v1", "arxiv_id": "2006.04768",
  "paper": "Linformer: Self-Attention with Linear Complexity",
  "authors": "Wang, Li, Khabsa, Fang, Ma", "venue": "arXiv, 2020",
  "covers": [], "axis": "cost", "lesson": None, "addition": True,
  "era": "The efficient-transformer wave",
  "problem":
    "The paper's observation is that the attention matrix is empirically close to low-rank — so most of "
    "the T x T matrix is redundant.",
  "responds_to": ["mha_2017"],
  "mechanism":
    "Project K and V down along the *sequence* axis with learned matrices, from T positions to a fixed "
    "k, then attend normally against the k projected positions.",
  "buys":
    "O(T x k), linear, with no sparsity pattern to design and no custom kernel.",
  "gives_up":
    "The projection matrix has a shape tied to T, so the model is welded to one sequence length — and "
    "mixing across the sequence axis breaks causality, which makes it unusable for autoregressive "
    "decoding without contortions. It also does not reduce the KV cache in any useful sense, because "
    "the projection needs the positions it is projecting.",
  "choose_when":
    "Fixed-length encoder workloads. It is on this timeline because it is a *dead end*, and a "
    "chronology that shows only the winners is not showing the field thinking.",
  "next_problem":
    "Linear cost is achievable, but not by any method that needs the whole sequence present at once.",
  "cost": {"compute": {"kind": "low_rank", "k": 256},
           "cache": {"kind": "kv", "kv_heads": REF["q_heads"]}},
},

{
  "slug": "linear_attention_2020", "short": "Linear attention", "order": 3,
  "name": "Linear attention / transformers as RNNs",
  "date": "2020-06-29", "date_kind": "arxiv_v1", "arxiv_id": "2006.16236",
  "paper": "Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention",
  "authors": "Katharopoulos, Vyas, Pappas, Fleuret", "venue": "ICML 2020",
  "covers": ["linear_attention"], "axis": "cost", "lesson": "§4",
  "era": "The efficient-transformer wave",
  "problem":
    "Every method so far still stores a key and a value for every past token, so decoding memory grows "
    "without bound. The obstacle is softmax: because its denominator is a sum over all the scores for "
    "*this* query, you cannot know any single weight until you have seen every key.",
  "responds_to": ["mha_2017"],
  "mechanism":
    "Replace exp(q.k) with a factorisable similarity phi(q).phi(k) for a feature map phi (the paper "
    "uses elu(x)+1). Once the similarity factorises, the sum regroups exactly as §4 does with "
    "ordinary numbers: sum_j (phi(q_i).phi(k_j)) v_j becomes phi(q_i) . sum_j phi(k_j) v_j^T. The "
    "right-hand sum does not involve the query, so it can be accumulated as the tokens arrive. Causally, "
    "that accumulation is a running state S updated once per token — which makes the model a recurrent "
    "network with a matrix-valued state, hence the title.",
  "buys":
    "Linear-time training, and at decode a state whose size does not depend on how much history it has "
    "seen: after 10 tokens, after a million tokens, the same d x d matrix. The KV cache stops growing. "
    "The paper reports up to 4000x faster autoregressive generation.",
  "gives_up":
    "Everything §4 lists. Weights are no longer positive and no longer sum to one. There is no "
    "query-specific distribution over exact old keys — every query reads the same accumulated state, "
    "just differently. And because the past is compressed into a fixed-capacity object, memories "
    "interfere: the state is written to additively and never corrected.",
  "choose_when":
    "Very long sequences where decoding memory is the binding constraint and lossy recall is "
    "acceptable — and, in modern practice, as the majority of layers in a hybrid rather than alone.",
  "next_problem":
    "A fixed state that is only ever added to cannot revise an association. That is §5, and it takes "
    "until the following February to get a principled answer.",
  "cost": {"compute": {"kind": "linear"},
           "cache": {"kind": "state", "dim": REF["head_dim"] * 8}},
  "engine": {"softmax": False, "stateRule": "additive"},
},

{
  "slug": "bigbird_2020", "short": "BigBird", "order": 4,
  "name": "Window + global + random (BigBird)",
  "date": "2020-07-28", "date_kind": "arxiv_v1", "arxiv_id": "2007.14062",
  "paper": "Big Bird: Transformers for Longer Sequences",
  "authors": "Zaheer et al.", "venue": "NeurIPS 2020",
  "covers": [], "axis": "cost", "lesson": None, "addition": True,
  "era": "The efficient-transformer wave",
  "problem":
    "Sparse patterns were being justified empirically. Does a sparse transformer retain the *theoretical* "
    "power of a dense one, or has something been quietly lost?",
  "responds_to": ["longformer_2020"],
  "mechanism":
    "Three components per query: a local window, a few global tokens, and a few *random* keys. The "
    "random edges are the theoretical contribution — they turn the attention graph into an expander, "
    "which the paper uses to prove the model is still a universal approximator of sequence functions "
    "and still Turing complete.",
  "buys":
    "Linear cost with a proof that the sparse model has not lost expressive power, plus strong results "
    "on long-document QA and summarisation.",
  "gives_up":
    "The proof is about what the architecture *can* represent, not what training finds — and the paper "
    "is explicit that the sparse model needs more layers to emulate the dense one. Random gather is "
    "hostile to GPU memory coalescing, so the theoretical FLOP saving does not become a wall-clock "
    "saving without effort.",
  "choose_when":
    "Long-document encoder tasks. Its lasting contribution is the warning: a FLOP count is not a "
    "runtime, and an expressiveness proof is not a training result.",
  "next_problem":
    "Sparse patterns are cheap in theory and awkward in practice on real hardware.",
  "cost": {"compute": {"kind": "window", "w": 448},
           "cache": {"kind": "kv", "kv_heads": REF["q_heads"]}},
},

{
  "slug": "performer_2020", "short": "Performer", "order": 5,
  "name": "Random-feature softmax approximation (Performer)",
  "date": "2020-09-30", "date_kind": "arxiv_v1", "arxiv_id": "2009.14794",
  "paper": "Rethinking Attention with Performers",
  "authors": "Choromanski et al.", "venue": "ICLR 2021",
  "covers": [], "axis": "cost", "lesson": None, "addition": True,
  "era": "The efficient-transformer wave",
  "problem":
    "Linear attention gets its speed by *replacing* softmax with a different similarity. That changes "
    "the function being computed, so a model trained with softmax cannot be converted, and the quality "
    "gap is not diagnosable.",
  "responds_to": ["linear_attention_2020"],
  "mechanism":
    "FAVOR+: approximate the softmax kernel itself with positive orthogonal random features, so that "
    "phi(q).phi(k) is an unbiased estimator of exp(q.k). You still get the factorisation, but now it "
    "estimates the thing softmax computes rather than substituting for it.",
  "buys":
    "Linear cost with provable, unbiased approximation of full-rank softmax attention, and — uniquely "
    "in this group — the possibility of approximating an already-trained softmax model.",
  "gives_up":
    "It is an estimator, so it has variance: accuracy depends on the number of random features, and the "
    "features cost memory and time. In practice the quality gap on language modelling never closed "
    "enough to displace exact attention.",
  "choose_when":
    "Mostly superseded. It matters here because it is the most principled member of the 2020 wave, and "
    "it still lost — which is the setup for 2022.",
  "next_problem":
    "Every method in this wave assumed exact attention was too expensive to compute. Nobody had checked "
    "whether the *implementation* was the problem.",
  "cost": {"compute": {"kind": "linear"},
           "cache": {"kind": "state", "dim": REF["head_dim"] * 8}},
},

# ================== 2021: memory that can be corrected, and position =======
{
  "slug": "delta_rule_2021", "short": "Delta rule", "order": 0,
  "name": "The delta rule in linear attention",
  "date": "2021-02-22", "date_kind": "arxiv_v1", "arxiv_id": "2102.11174",
  "paper": "Linear Transformers Are Secretly Fast Weight Programmers",
  "authors": "Schlag, Irie, Schmidhuber", "venue": "ICML 2021",
  "covers": ["delta_rule"], "axis": "cost", "lesson": "§5-§6",
  "era": "Memory that can be corrected",
  "problem":
    "§5, exactly. A linear-attention state is written additively: S <- S + v k^T. If key A already "
    "returns 40 and should now return 55, adding the new answer gives 95. The state has finite capacity "
    "and no way to retract anything it has written, so as the sequence grows the associations "
    "interfere and the state saturates.",
  "responds_to": ["linear_attention_2020"],
  "mechanism":
    "Recognise the update as a fast-weight write, then borrow the classical delta rule for it: read what "
    "the memory currently returns for this key, v_old = S phi(k); take the difference from what it "
    "should return; and write only that difference, S <- S + beta (v_new - v_old) phi(k)^T. The lesson's "
    "40 -> read -> +15 -> 55 is this update, in scalars.",
  "buys":
    "A fixed-size state that can *revise* an association instead of accumulating over it, which the "
    "paper shows removes the capacity-overflow failure of pure additive writes. The learned rate beta "
    "controls how hard to write.",
  "gives_up":
    "The update is now genuinely sequential — you must read the state before you can write it — which "
    "breaks the simple cumulative-sum parallel form that made linear attention fast to train. That is "
    "why this idea sat almost unused for three years.",
  "choose_when":
    "Any fixed-state design where the sequence contains updates to earlier facts, which is most real "
    "text. In practice: via its 2024 parallel form, never the 2021 sequential one.",
  "next_problem":
    "A rule you cannot train efficiently is not yet an architecture.",
  "note":
    "CHRONOLOGY CORRECTION. The lesson's transcript places the delta rule in 2024: 'that paper came out "
    "in 2024'. The 2024 paper (arXiv 2406.06484) made the delta rule *parallelisable*; the rule entered "
    "linear attention here, in February 2021. The rule itself is older still — it is Widrow-Hoff (1960), "
    "the same least-mean-squares update that trains a single-layer network. Both dates matter, and they "
    "are different facts.",
  "cost": {"compute": {"kind": "linear"},
           "cache": {"kind": "state", "dim": REF["head_dim"] * 8}},
  "engine": {"softmax": False, "stateRule": "delta"},
},

{
  "slug": "rope_2021", "short": "RoPE", "order": 1,
  "name": "Rotary position embedding (RoPE)",
  "date": "2021-04-20", "date_kind": "arxiv_v1", "arxiv_id": "2104.09864",
  "paper": "RoFormer: Enhanced Transformer with Rotary Position Embedding",
  "authors": "Su, Lu, Pan, Murtadha, Wen, Liu", "venue": "Neurocomputing, 2024",
  "covers": ["rope"], "axis": "position", "lesson": "§8",
  "era": "Memory that can be corrected",
  "problem":
    "Additive absolute encodings put position in the *input* and hope it survives to the score. Shaw's "
    "relative encodings put it in the score but as an extra learned tensor, which is expensive and "
    "clipped. Is there a way to make the score depend on relative distance with no extra term at all?",
  "responds_to": ["relative_shaw_2018", "sinusoidal_2017"],
  "mechanism":
    "Treat each consecutive pair of dimensions in a query or key as a 2D vector and rotate it by an "
    "angle proportional to its position: a query at position i is rotated by i*theta, a key at j by "
    "j*theta. A dot product depends only on the angle between two vectors, so the absolute rotations "
    "cancel and only the difference survives. Each dimension pair uses a different rotation rate "
    "(theta_k = 10000^(-2k/d)), so a head sees distance at several scales at once. Not every dimension "
    "need be rotated — DeepSeek-V4 is reported to rotate only the last 64.",
  "buys":
    "Relative position *inside* the score, with zero parameters and no extra term to store. Because it "
    "is applied to q and k before the matmul, it composes with any attention kernel — including "
    "FlashAttention, a year later, which is a large part of why RoPE won. And it is a function, so it "
    "has no table wall.",
  "gives_up":
    "Being defined past training length is not being able to *use* it — the frequency schedule was "
    "fitted to the lengths seen in training, and the low-frequency dimensions have not completed a "
    "full period, so beyond that range the model meets rotations it has no experience of. The whole of "
    "2023's extension work exists to patch this.",
  "choose_when":
    "The default for decoder LLMs since roughly 2021, and the assumption behind every extension method "
    "on this timeline after it.",
  "next_problem":
    "The formula keeps producing numbers past the training length. The model does not keep working. "
    "That gap is §9.",
  "reach": {"defined_beyond_training": True, "earned_beyond_training": False,
            "note": "Defined at any position; usable only near the lengths trained on, absent repair."},
  "engine": {"posScheme": "rope"},
},

{
  "slug": "alibi_2021", "short": "ALiBi", "order": 2,
  "name": "Attention with Linear Biases (ALiBi)",
  "date": "2021-08-27", "date_kind": "arxiv_v1", "arxiv_id": "2108.12409",
  "paper": "Train Short, Test Long: Attention with Linear Biases Enables Input Length Extrapolation",
  "authors": "Press, Smith, Lewis", "venue": "ICLR 2022",
  "covers": ["alibi"], "axis": "position", "lesson": None,
  "era": "Memory that can be corrected",
  "problem":
    "The paper begins by *measuring* the thing the 2017 paper only hoped for: how well does each "
    "position method work past its training length? Sinusoidal, rotary and T5's learned relative bias "
    "all degrade. Learned *absolute* embeddings are not in that comparison, because past the end of "
    "the table there is nothing left to evaluate. Extrapolation had been assumed rather than tested.",
  "responds_to": ["sinusoidal_2017", "rope_2021"],
  "mechanism":
    "Remove positional embeddings entirely. Instead subtract a fixed, unlearned penalty from each score, "
    "proportional to the distance between the two tokens: score_ij - m_h * (i - j), where the slope m_h "
    "is a fixed per-head constant taken from a geometric sequence, so different heads have different "
    "effective horizons.",
  "buys":
    "Train short, test long, stated carefully: a model trained at 1,024 reaches the same perplexity at "
    "2,048 as a sinusoidal model *trained* at 2,048, and holds up out to around 10k tokens. Zero "
    "parameters, essentially zero runtime, and simpler than every alternative on this list. It is not "
    "unlimited — perplexity bottoms out at roughly twice the training length and rises after that.",
  "gives_up":
    "It is a monotone recency prior, by construction. A linear penalty that grows with distance cannot "
    "express 'the token I need is 40,000 back' — the further away something is, the more it is "
    "suppressed, regardless of content. In effect it is a soft sliding window, which is why it "
    "extrapolates so cleanly and why long-range *retrieval* is its weak point.",
  "choose_when":
    "Locality-dominated workloads where cheap length robustness matters more than distant lookup.",
  "next_problem":
    "The evaluation that made ALiBi look like a solved problem was perplexity. Perplexity is dominated "
    "by the many local predictions and barely moves when one distant lookup fails, so a method can "
    "extrapolate perfectly on this metric and still be unable to retrieve. Later needle-style "
    "evaluations separate the two. This is §15's point — 'a successful needle-in-a-haystack test is "
    "useful, but it is not a complete long-context evaluation' — running in the other direction.",
  "reach": {"defined_beyond_training": True, "earned_beyond_training": True,
            "note": "Extrapolates on perplexity by construction; the same bias limits long-range retrieval."},
  "engine": {"posScheme": "alibi"},
},

# ==================== 2022: the baseline gets faster =======================
{
  "slug": "flashattention_2022", "short": "FlashAttention", "order": 0,
  "name": "FlashAttention — exact attention, IO-aware",
  "date": "2022-05-27", "date_kind": "arxiv_v1", "arxiv_id": "2205.14135",
  "paper": "FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness",
  "authors": "Dao, Fu, Ermon, Rudra, R\u00e9", "venue": "NeurIPS 2022",
  "covers": [], "axis": "infrastructure", "lesson": None, "addition": True,
  "era": "The baseline gets faster",
  "problem":
    "Every approximation from 2019-2020 assumed exact attention was too expensive. But the bottleneck "
    "was never the arithmetic — it was writing the T x T score matrix out to HBM and reading it back. "
    "Attention was memory-bound, and the whole efficient-transformer wave had been optimising the wrong "
    "quantity.",
  "responds_to": ["performer_2020", "linformer_2020", "reformer_2020", "bigbird_2020"],
  "mechanism":
    "Never materialise the score matrix. Tile Q, K and V into blocks that fit in SRAM, compute attention "
    "block by block, and carry the softmax across blocks with the online (streaming) softmax "
    "normalisation so the result is exact. In the backward pass, recompute the needed blocks instead of "
    "storing them. Same mathematical output as standard attention — this is not an approximation.",
  "buys":
    "Large wall-clock speedups and, crucially, O(T) memory instead of O(T^2) — which is what actually "
    "unlocked long contexts. Exact attention, so nothing is traded away in quality.",
  "gives_up":
    "Nothing in the output. The costs are engineering: hand-written kernels per architecture and per "
    "GPU generation, and a hard dependency on the hardware's memory hierarchy. It also does *not* touch "
    "the KV cache — the second bill is untouched.",
  "choose_when":
    "Always, if a kernel exists for your hardware. It is not a design choice; it is the baseline now.",
  "next_problem":
    "It reset the bar. Every approximation now had to beat *fast* exact attention rather than slow exact "
    "attention, and several of the 2020 methods no longer cleared it. The lesson's §7 note about V4's "
    "sparse budget being cut from 1024 to 256 'because of backward-kernel contention' is the same force "
    "in 2025: what is worth building depends on what the kernels can do.",
  "note":
    "This card is why the timeline is not a straight march toward more approximation. It is the clearest "
    "single instance of the field changing its mind — and it is an engineering result, not an "
    "architectural one.",
  "cost": {"compute": {"kind": "full"},
           "cache": {"kind": "kv", "kv_heads": REF["q_heads"]}},
},

# ================ 2023: serving, and the scramble for length ===============
{
  "slug": "gqa_2023", "short": "GQA", "order": 0,
  "name": "Grouped-query attention",
  "date": "2023-05-22", "date_kind": "arxiv_v1", "arxiv_id": "2305.13245",
  "paper": "GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints",
  "authors": "Ainslie, Lee-Thorp, de Jong, Zemlyanskiy, Lebr\u00f3n, Sanghai", "venue": "EMNLP 2023",
  "covers": ["gqa"], "axis": "cost", "lesson": "§11",
  "era": "Serving, and the scramble for length",
  "problem":
    "MQA's cache saving is enormous and its quality cost is real. Nobody wants to choose between 32 KV "
    "heads and 1. And nobody wants to retrain a large model from scratch to find out.",
  "responds_to": ["mqa_2019"],
  "mechanism":
    "Interpolate. Split the query heads into g groups; each group shares one key head and one value "
    "head. g = h is multi-head attention, g = 1 is multi-query, and everything useful is in between. "
    "The paper's second contribution is *uptraining*: take an existing multi-head checkpoint, mean-pool "
    "its KV heads within each group, and continue training for about 5% of the original compute.",
  "buys":
    "Most of MQA's cache reduction at close to MHA quality — and you do not have to pretrain again to "
    "get it. That combination is why it became the default within months.",
  "gives_up":
    "Quality still degrades relative to full MHA, and more importantly it does not change the shape of "
    "the problem. §11 is blunt about this: GQA lowers the slope of the line, it does not make the line "
    "stop growing. Double the context and the cache still doubles.",
  "choose_when":
    "By default, at essentially any scale. It is the baseline every other cache method is measured "
    "against, including everything below.",
  "next_problem":
    "cache = kv_heads x context_length. GQA attacks the first factor and it is still not enough. Two "
    "other factors remain: how *wide* each stored position is, and how many *positions* are stored.",
  "cost": {"compute": {"kind": "full"}, "cache": {"kind": "kv", "kv_heads": 8}},
  "engine": {"kvHeads": 2},
},

{
  "slug": "rwkv_2023", "short": "RWKV", "order": 1,
  "name": "RWKV — an RNN that trains like a transformer",
  "date": "2023-05-22", "date_kind": "arxiv_v1", "arxiv_id": "2305.13048",
  "paper": "RWKV: Reinventing RNNs for the Transformer Era",
  "authors": "Peng et al.", "venue": "EMNLP 2023 Findings",
  "covers": [], "axis": "cost", "lesson": None, "addition": True,
  "era": "Serving, and the scramble for length",
  "problem":
    "Linear attention gave a recurrent form but was still trained as a transformer variant and still "
    "lagged in quality. Could a model be *designed* as a recurrence, trained in parallel, and scaled to "
    "billions of parameters?",
  "responds_to": ["linear_attention_2020"],
  "mechanism":
    "Replace attention with a time-mixing block built from learned exponential decay over channels "
    "(the 'W' in RWKV: receptance, weight, key, value). It has an exactly equivalent parallel form for "
    "training and a strictly recurrent form for inference, with constant state and constant per-token "
    "cost.",
  "buys":
    "The first fully recurrent architecture trained to genuinely large scale, with O(1) memory and O(T) "
    "time at inference, and open weights at a time when that was rare.",
  "gives_up":
    "Fixed-capacity state, so the same lossy-recall ceiling as any linear model — the paper is candid "
    "that it is weaker where a task requires precise lookback over a long prompt. Its decay is a "
    "learned constant per channel, not a function of the input, which the 2023-24 gated models fix.",
  "choose_when":
    "Edge and memory-constrained deployment. Its place here is as proof that the recurrent road was "
    "viable at scale, a year before that became the consensus direction.",
  "next_problem":
    "A decay that does not depend on what it is reading cannot decide *what* to forget.",
  "cost": {"compute": {"kind": "linear"},
           "cache": {"kind": "state", "dim": REF["head_dim"] * 8}},
},

{
  "slug": "ntk_aware_2023", "short": "NTK-aware", "order": 2,
  "name": "NTK-aware scaled RoPE",
  "date": "2023-06-29",
  "date_kind": "community_post",
  "primary_url": "https://www.reddit.com/r/LocalLLaMA/comments/14lz7j5/ntkaware_scaled_rope_allows_llama_models_to_have/",
  "quoted_evidence":
    "Archived copy of the thread, Wayback Machine snapshot 2023-06-29T08:58:16Z, contains the post "
    "element itself: created-timestamp=\"2023-06-29T08:21:29.413000+0000\" author=\"bloc97\" "
    "post-title=\"NTK-Aware Scaled RoPE allows LLaMA models to have extended (8k+) context size "
    "without any fine-tuning and minimal perplexity degradation\". Independently cited in YaRN "
    "(arXiv 2309.00071) as 'bloc97, 2023a' with the same URL.",
  "evidence_note":
    "There is no paper. The primary source is a Reddit post in r/LocalLLaMA by the user bloc97. "
    "reddit.com refuses automated requests, so the date here is taken from a Wayback Machine snapshot "
    "of the thread captured 37 minutes after it was posted, which embeds the post's own "
    "created-timestamp — that is a primary artifact, not a secondary report, and it pins the date to "
    "the second. YaRN's bibliography cites the same URL independently. Marked community_post rather "
    "than arxiv_v1 because no paper exists, and it is worth noticing that a technique the assignment "
    "requires by name entered the field through a forum post two days after the paper it corrects.",
  "paper": "Reddit post, r/LocalLLaMA; corroborated in YaRN (arXiv 2309.00071) as citation 'bloc97, 2023a'",
  "authors": "bloc97", "venue": "r/LocalLLaMA",
  "covers": ["ntk_aware_scaling"], "axis": "position", "lesson": "§15",
  "era": "Serving, and the scramble for length",
  "problem":
    "Position Interpolation (arXiv 2306.15595, 2023-06-27) extends RoPE by dividing every position index "
    "by a scale factor s, squeezing a longer sequence into the range the model was trained on. It works, "
    "but it compresses *every* rotary frequency equally — including the fastest ones, which are what "
    "distinguish adjacent tokens from each other. Local resolution is crushed to buy global range.",
  "responds_to": ["rope_2021"],
  "mechanism":
    "Do not scale the positions; change the base of the frequency schedule. Increasing RoPE's base from "
    "10000 to roughly 10000 * s^(d/(d-2)) stretches the low-frequency (long-wavelength) dimensions, "
    "which are the ones that run out of range, while leaving the high-frequency dimensions nearly "
    "untouched. YaRN describes the effect as spreading 'the interpolation pressure across multiple "
    "dimensions by scaling high frequencies less and low frequencies more'. The name comes from neural "
    "tangent kernel arguments about networks struggling to learn high-frequency detail.",
  "buys":
    "Meaningful context extension with *no fine-tuning at all* — which is why it spread through the open "
    "model community in weeks and appeared in production models before it had a paper.",
  "gives_up":
    "It is a heuristic with a ceiling: quality still degrades as the extension factor grows, the "
    "un-finetuned version degrades faster, and the correction is applied uniformly to dimensions whose "
    "wavelengths differ by orders of magnitude. YaRN's whole contribution is that this last part is "
    "avoidable.",
  "choose_when":
    "A quick extension of an existing RoPE model where you cannot fine-tune. If you can fine-tune, YaRN "
    "dominates it.",
  "next_problem":
    "If high frequencies should be scaled less and low frequencies more, why apply one rule to all of "
    "them instead of treating each dimension according to its own wavelength?",
  "reach": {"defined_beyond_training": True, "earned_beyond_training": True,
            "note": "Extends without fine-tuning; degrades with the extension factor."},
},

{
  "slug": "yarn_2023", "short": "YaRN", "order": 3,
  "name": "YaRN — NTK-by-parts plus attention temperature",
  "date": "2023-08-31", "date_kind": "arxiv_v1", "arxiv_id": "2309.00071",
  "paper": "YaRN: Efficient Context Window Extension of Large Language Models",
  "authors": "Peng, Quesnelle, Fan, Shippole", "venue": "ICLR 2024",
  "covers": ["yarn"], "axis": "position", "lesson": "§15",
  "era": "Serving, and the scramble for length",
  "problem":
    "NTK-aware scaling improved on Position Interpolation by treating frequencies unequally, but it "
    "still applies a single smooth rule to every dimension. Some rotary dimensions have wavelengths far "
    "shorter than the training context — those have seen full periods and need no help. Others have "
    "wavelengths longer than the training context and have never completed one — those are the broken "
    "ones.",
  "responds_to": ["ntk_aware_2023", "rope_2021"],
  "mechanism":
    "Two parts. (1) NTK-by-parts: classify each rotary dimension by the ratio of its wavelength to the "
    "training context. Dimensions with short wavelengths are not interpolated at all; dimensions with "
    "wavelengths exceeding the context are interpolated fully; a ramp blends the region between. "
    "(2) Attention temperature: interpolation changes the entropy of the attention distribution, so "
    "scale the logits by a factor, with the recommended value for LLaMA given as "
    "sqrt(1/t) = 0.1 * ln(s) + 1 where s is the extension factor. It costs nothing at runtime, though "
    "not by changing the softmax scale: the paper scales the cached complex RoPE embeddings for q and "
    "k by sqrt(1/t), which puts the same factor on every logit for free.",
  "buys":
    "The strongest extension result of its generation, reported at roughly 10x fewer tokens and 2.5x "
    "fewer training steps than Position Interpolation, and it can extend beyond the length actually "
    "fine-tuned on. It became the standard extension recipe.",
  "gives_up":
    "It needs some fine-tuning, unlike raw NTK-aware. And it remains an *extension*: the model is being "
    "repaired to operate at lengths its training never exercised, which is exactly the boundary §9 "
    "draws. A working extension is evidence about that model and that procedure, not a general licence.",
  "choose_when":
    "Road 1 in §17 — you trained at an affordable length and want to serve much longer, and you have a "
    "small fine-tuning budget. This is what that road actually looks like in practice.",
  "next_problem":
    "How far can extension be pushed before you should have trained long in the first place? That is "
    "the open V5 question in §16, and nobody on this timeline has answered it.",
  "reach": {"defined_beyond_training": True, "earned_beyond_training": True,
            "note": "Extension with fine-tuning; the ceiling is empirical and model-specific."},
},

{
  "slug": "attention_sinks_2023", "short": "Attention sinks", "order": 4,
  "name": "Attention sinks (StreamingLLM)",
  "date": "2023-09-29", "date_kind": "arxiv_v1", "arxiv_id": "2309.17453",
  "paper": "Efficient Streaming Language Models with Attention Sinks",
  "authors": "Xiao, Tian, Chen, Han, Lewis", "venue": "ICLR 2024",
  "covers": ["attention_sinks"], "axis": "cost", "lesson": None,
  "era": "Serving, and the scramble for length",
  "problem":
    "A sliding-window KV cache is the obvious way to serve an unbounded stream: keep the last w tokens, "
    "evict the rest. It fails immediately and spectacularly — perplexity explodes the moment the very "
    "first tokens are evicted. Nobody could say why.",
  "responds_to": ["longformer_2020", "mha_2017"],
  "mechanism":
    "The diagnosis is the contribution. Softmax must sum to one, so a head that has found nothing it "
    "wants still has to put its probability mass somewhere — and it learns to dump it on the first few "
    "tokens, which every query can see and which carry little content. Those tokens are *attention "
    "sinks*: a bias term the model built for itself out of the only material available. Evict them and "
    "every softmax in the model is renormalised over the wrong support. The fix is small: permanently "
    "pin about four initial tokens alongside the rolling window. The paper also shows that pretraining "
    "with one dedicated learnable sink token removes the need for the hack entirely.",
  "buys":
    "Stable generation over effectively unbounded streams at constant memory, reported at up to 22x "
    "faster than recomputing a sliding window. Four tokens.",
  "gives_up":
    "It does not extend the model's context by one token. Everything outside the window is gone and "
    "unrecoverable — the model stays fluent, it does not stay informed. This gets misreported "
    "constantly, and the distinction is the whole point of §15: a system that keeps producing sensible "
    "text is not a system that can use a long context.",
  "choose_when":
    "Long-running chat or streaming where you need bounded memory and recent coherence, and you have "
    "some other mechanism for anything that must be remembered.",
  "next_problem":
    "The sink exists because softmax weights must sum to one — the same competition property §4 lists as "
    "a *benefit* of softmax. The property that makes attention selective is the property that forces it "
    "to invent a place to dump unwanted mass. Both are the same constraint, seen from two sides.",
  "cost": {"compute": {"kind": "window", "w": 4096},
           "cache": {"kind": "kv_window", "kv_heads": 8, "w": 4096, "sinks": 4}},
  "engine": {"maskKind": "sliding_sink", "w": 3, "sinks": 1},
},

{
  "slug": "ring_attention_2023", "short": "Ring Attention", "order": 5,
  "name": "Ring Attention",
  "date": "2023-10-03", "date_kind": "arxiv_v1", "arxiv_id": "2310.01889",
  "paper": "Ring Attention with Blockwise Transformers for Near-Infinite Context",
  "authors": "Liu, Zaharia, Abbeel", "venue": "ICLR 2024",
  "covers": [], "axis": "infrastructure", "lesson": None, "addition": True,
  "era": "Serving, and the scramble for length",
  "problem":
    "FlashAttention removed the O(T^2) memory of the score matrix, but the K/V tensors and activations "
    "for a very long sequence still have to fit on one device.",
  "responds_to": ["flashattention_2022"],
  "mechanism":
    "Shard the sequence across devices. Each device holds a block of queries permanently and passes its "
    "K/V block around a ring; because blockwise attention takes a while to compute, the transfer of the "
    "next block is fully overlapped with the compute on the current one, so the communication is free in "
    "wall-clock terms.",
  "buys":
    "Context length that scales linearly with device count, with *exact* attention — no approximation, "
    "no quality question to answer.",
  "gives_up":
    "It is a systems answer, not an algorithmic one. The T^2 work is still performed, just spread out; "
    "you need N devices to get N times the context, and you need the interconnect to support the ring. "
    "It makes long context affordable in the sense that a datacentre is affordable.",
  "choose_when":
    "Training at a context length that will not fit on one accelerator, when you have the fabric for it. "
    "This is where Sessions 12-13 pick the story up.",
  "next_problem":
    "Buying context with hardware does not reduce the bill, it distributes it.",
  "cost": {"compute": {"kind": "full"},
           "cache": {"kind": "kv", "kv_heads": 8}},
},

{
  "slug": "mistral_swa_2023", "short": "Mistral SWA", "order": 6,
  "name": "Sliding-window attention in a production decoder",
  "date": "2023-10-10", "date_kind": "arxiv_v1", "arxiv_id": "2310.06825",
  "paper": "Mistral 7B", "authors": "Jiang et al.", "venue": "arXiv, 2023",
  "covers": ["sliding_window"], "axis": "cost", "lesson": None,
  "era": "Serving, and the scramble for length",
  "problem":
    "Longformer showed sliding windows work for encoders with hand-chosen global tokens. A general "
    "decoder has no such list.",
  "responds_to": ["longformer_2020"],
  "mechanism":
    "A plain sliding window of 4,096 tokens in every layer, with no global tokens at all — plus a "
    "rolling buffer cache of fixed size w, so the KV cache never exceeds the window no matter how long "
    "the sequence runs. The argument for reach is depth: with 32 layers, information can propagate "
    "32 x 4,096 tokens.",
  "buys":
    "A KV cache that is genuinely constant in sequence length, in a model that was competitive with "
    "much larger ones. It made the fixed-cache idea mainstream.",
  "gives_up":
    "The layer-stacking argument is a statement about what *can* propagate, not what does. Information "
    "from 100,000 tokens back has been summarised and re-summarised at every hop; it is not read. The "
    "'theoretical 131K attention span' claim is precisely the kind of number §15 warns about — defined "
    "is not earned.",
  "choose_when":
    "When bounded serving memory is a hard requirement and your workload is locality-dominated. In "
    "current practice it appears as *some* layers in a hybrid, not all of them.",
  "next_problem":
    "A fixed window discards the past. A fixed state compresses it. Neither reads it.",
  "cost": {"compute": {"kind": "window", "w": 4096},
           "cache": {"kind": "kv_window", "kv_heads": 8, "w": 4096}},
  "engine": {"maskKind": "sliding", "w": 3},
},

{
  "slug": "mamba_2023", "short": "Mamba", "order": 7,
  "name": "Mamba — selective state space models",
  "date": "2023-12-01", "date_kind": "arxiv_v1", "arxiv_id": "2312.00752",
  "paper": "Mamba: Linear-Time Sequence Modeling with Selective State Spaces",
  "authors": "Gu, Dao", "venue": "COLM 2024",
  "covers": [], "axis": "cost", "lesson": "§13", "addition": True,
  "era": "Serving, and the scramble for length",
  "problem":
    "Structured state space models (S4 and successors) had linear cost and long-range strength, but "
    "their recurrence was time-invariant: the same transition applied at every step regardless of the "
    "input. That makes them unable to selectively remember or ignore, and they were far behind "
    "transformers on language.",
  "responds_to": ["linear_attention_2020", "rwkv_2023"],
  "mechanism":
    "Make the recurrence parameters a function of the input — the state transition and input/output "
    "projections are computed from the current token, so the model can decide what to keep and what to "
    "discard as it reads. Input-dependence breaks the convolutional form that made SSMs fast, so the "
    "paper supplies a hardware-aware parallel scan that keeps the state in SRAM.",
  "buys":
    "Linear-time training via the scan, constant state at inference, roughly 5x higher decode throughput "
    "than a transformer of the same size, and the first SSM competitive with transformers on language.",
  "gives_up":
    "The state is still fixed-capacity, and the measurable weakness is exact recall: copying and "
    "retrieving specific content from far back in the context is where it lags, because that is the one "
    "thing a compressed summary cannot do. This is not a tuning problem, it is the trade.",
  "choose_when":
    "As the cheap majority of layers in a hybrid — which is what §13's D layers are, and what every "
    "production model in this family actually does.",
  "next_problem":
    "Input-dependent forgetting fixes *what* to erase. It does not fix how to *correct* something "
    "already written — the delta rule's problem, still unsolved efficiently as of this date.",
  "cost": {"compute": {"kind": "linear"},
           "cache": {"kind": "state", "dim": REF["head_dim"] * 8}},
},

{
  "slug": "gla_2023", "short": "GLA", "order": 8,
  "name": "Gated Linear Attention",
  "date": "2023-12-11", "date_kind": "arxiv_v1", "arxiv_id": "2312.06635",
  "paper": "Gated Linear Attention Transformers with Hardware-Efficient Training",
  "authors": "Yang, Wang, Shen, Panda, Kim", "venue": "ICML 2024",
  "covers": [], "axis": "cost", "lesson": None, "addition": True,
  "era": "Serving, and the scramble for length",
  "problem":
    "Linear attention accumulates forever. Old, irrelevant associations never fade, so the fixed state "
    "fills with material the model no longer needs — and the parallel form that made it fast is hard to "
    "keep once you add a data-dependent gate.",
  "responds_to": ["linear_attention_2020", "mamba_2023"],
  "mechanism":
    "Add a data-dependent gate that decays the state, so what to forget is decided from the input; then "
    "supply a chunkwise-parallel training algorithm that expresses the gated recurrence as matrix "
    "multiplications, so it runs on tensor cores rather than as a sequential loop.",
  "buys":
    "Learned forgetting with training efficiency preserved. The chunkwise formulation is the piece that "
    "made this whole family practical — it is the algorithmic template the delta-rule work adopts six "
    "months later.",
  "gives_up":
    "Fixed-capacity state, still. A gate can erase, but erasing is not the same as correcting: gating "
    "decays everything in the state, including what you wanted to keep.",
  "choose_when":
    "As a component. Its importance here is that it supplies the 'gated' half of the 2024 synthesis.",
  "next_problem":
    "Gating erases broadly; the delta rule edits precisely. Nobody had both.",
  "cost": {"compute": {"kind": "linear"},
           "cache": {"kind": "state", "dim": REF["head_dim"] * 8}},
  "engine": {"softmax": False, "stateRule": "gated"},
},

# ============ 2024: compress the width; make the delta rule fast ===========
{
  "slug": "mla_2024", "short": "MLA", "order": 0,
  "name": "Multi-head Latent Attention (MLA)",
  "date": "2024-05-07", "date_kind": "arxiv_v1", "arxiv_id": "2405.04434",
  "paper": "DeepSeek-V2: A Strong, Economical, and Efficient Mixture-of-Experts Language Model",
  "authors": "DeepSeek-AI", "venue": "arXiv, 2024",
  "covers": ["mla"], "axis": "cost", "lesson": None,
  "era": "Compress the width, not the head count",
  "problem":
    "§11 leaves the cache formula as cache proportional to kv_heads x context_length. GQA attacks "
    "kv_heads and runs out of room: below a few groups quality falls away. But kv_heads x head_dim is "
    "just the *width* of what each position stores, and nobody had asked whether that width needs to be "
    "a whole number of heads at all.",
  "responds_to": ["gqa_2023", "mqa_2019"],
  "mechanism":
    "Compress along the feature axis instead of the head axis. Down-project the hidden state to a small "
    "latent vector and cache only that latent. DeepSeek-V2 sets 128 heads at 128 dims each, so one full "
    "K and V pair costs 2 x 128 x 128 = 32,768 numbers per token per layer, while MLA caches a 512-wide "
    "latent plus a 64-wide decoupled rotary part — 576 numbers, about 57x narrower. "
    "At inference the up-projection matrices are algebraically absorbed "
    "into the query and output projections, so the full keys and values are never materialised. RoPE "
    "does not commute with that absorption, so MLA carries a small decoupled rotary part (64 dims) "
    "cached beside the latent.",
  "buys":
    "A cache about 57x narrower per token per layer than multi-head attention at the same head "
    "geometry. And unlike MQA and GQA it is reported to perform *better* than the multi-head baseline "
    "rather than trading quality for memory — 'MLA achieves superior performance compared with MHA'. "
    "The paper offers no mechanism for that, so the why is open. Be careful with the figures usually "
    "quoted for MLA; see the note below.",
  "gives_up":
    "It is not a drop-in conversion of an existing checkpoint the way GQA's uptraining is — the "
    "architecture is different from the start. The absorption trick makes kernels and inference "
    "engines more complex, and the decoupled-RoPE carve-out is a genuine wart: the position scheme and "
    "the compression scheme interfere, and the fix is to exempt part of the vector from the "
    "compression.",
  "choose_when":
    "When you are designing an architecture rather than modifying one, and per-user serving memory is a "
    "first-class constraint. It is the strongest single answer to the cache bill on this timeline.",
  "next_problem":
    "The cache is now narrow, but there is still one entry per token. The last factor in the formula is "
    "the number of positions.",
  "note":
    "WATCH THE DENOMINATOR. The numbers usually quoted for MLA — 93.3% KV-cache reduction, 42.5% of "
    "training cost saved, 5.76x generation throughput — come from DeepSeek-V2's abstract, and they "
    "compare the whole 236B-parameter MoE model against DeepSeek 67B: a previous-generation dense "
    "model with 95 layers rather than 60. They bundle the mixture-of-experts change and the "
    "layer-count change in with MLA, and the paper attributes the training saving to sparsity "
    "explicitly. The figure that isolates MLA is the per-token-per-layer cache in its Table 1, "
    "2 x n_h x d_h against d_c + d_h_rope, and that is the one this page uses. "
    "The three cache methods on this timeline attack three different factors of the same formula, in "
    "three different years: MQA/GQA reduce kv_heads (2019, 2023), MLA reduces the width stored per "
    "position (2024), and sequence compression reduces the number of positions (2025). Reading §10's "
    "formula factor by factor is the clearest single view of what the field has been doing.",
  "cost": {"compute": {"kind": "full"},
           "cache": {"kind": "latent", "dim": 512 + 64}},
},

{
  "slug": "deltanet_parallel_2024", "short": "DeltaNet", "order": 1,
  "name": "DeltaNet made parallel",
  "date": "2024-06-10", "date_kind": "arxiv_v1", "arxiv_id": "2406.06484",
  "paper": "Parallelizing Linear Transformers with the Delta Rule over Sequence Length",
  "authors": "Yang, Wang, Zhang, Shen, Kim", "venue": "NeurIPS 2024",
  "covers": [], "axis": "cost", "lesson": "§6", "addition": True,
  "era": "Compress the width, not the head count",
  "problem":
    "The delta rule fixed linear attention's memory in 2021 and then sat unused, because read-then-write "
    "is sequential and a sequential recurrence cannot be trained efficiently at scale.",
  "responds_to": ["delta_rule_2021", "gla_2023"],
  "mechanism":
    "Re-express the chain of delta-rule updates as a matrix product using the WY representation borrowed "
    "from numerical linear algebra (the same device used to batch Householder reflections), which yields "
    "a chunkwise-parallel algorithm: sequential across chunks, fully parallel and tensor-core-friendly "
    "within them.",
  "buys":
    "The 2021 idea becomes trainable at scale, and the result is markedly stronger than plain linear "
    "attention on associative recall and in-context retrieval — the tasks where a state that cannot "
    "correct itself fails.",
  "gives_up":
    "Still a fixed-capacity state, and still no decay: it can revise an association but not let one "
    "fade. Chunking introduces a size hyperparameter that trades parallelism against exactness.",
  "choose_when":
    "As the fixed-state layer in a hybrid where the workload involves updating facts stated earlier.",
  "next_problem":
    "Correction without forgetting, or forgetting without correction. Both existed; neither alone was "
    "enough.",
  "note":
    "This is the paper the lesson means when it says the delta rule 'came out in 2024'. It is the "
    "parallelisation, not the rule — see the delta rule card, three years earlier.",
  "cost": {"compute": {"kind": "linear"},
           "cache": {"kind": "state", "dim": REF["head_dim"] * 8}},
  "engine": {"softmax": False, "stateRule": "delta"},
},

{
  "slug": "gated_deltanet_2024", "short": "Gated DeltaNet", "order": 2,
  "name": "Gated DeltaNet",
  "date": "2024-12-09", "date_kind": "arxiv_v1", "arxiv_id": "2412.06464",
  "paper": "Gated Delta Networks: Improving Mamba2 with Delta Rule",
  "authors": "Yang, Kautz, Hatamizadeh", "venue": "ICLR 2025",
  "covers": ["gated_deltanet"], "axis": "cost", "lesson": "§6",
  "era": "Compress the width, not the head count",
  "problem":
    "Two different repairs to the fixed-state memory existed and neither subsumed the other. Gating "
    "(Mamba2, GLA) erases adaptively — good when the context switches topic and the old state is simply "
    "no longer relevant. The delta rule edits precisely — good when one specific association changed. "
    "Each fails at the other's job.",
  "responds_to": ["deltanet_parallel_2024", "gla_2023", "mamba_2023"],
  "mechanism":
    "Combine them in one update: a data-dependent decay gate applied to the state, plus a delta-rule "
    "correction term, with a chunkwise-parallel algorithm covering the combination so it still trains "
    "efficiently.",
  "buys":
    "Consistently beats Mamba2 and DeltaNet individually on language modelling, commonsense reasoning, "
    "in-context retrieval, length extrapolation and long-context tasks. It is the strongest "
    "fixed-state design on this timeline and the current answer for a linear layer.",
  "gives_up":
    "It is still a fixed-capacity state, and therefore still cannot do exact lookup of arbitrary earlier "
    "tokens. The honest reading of the paper is stronger than that: its own best-performing "
    "configurations are *hybrids* that interleave sliding-window attention layers with the gated "
    "delta layers. The paper does not claim a pure fixed-state model is sufficient.",
  "choose_when":
    "As the D layers of a hybrid schedule. §13's DDDGDDDG is exactly this shape — many fixed-state "
    "layers, occasional attention layers for exact access — and the hybrid result here is independent "
    "evidence for that structure, arrived at from the linear-attention side rather than the attention "
    "side.",
  "next_problem":
    "If the best fixed-state models are hybrids, then the real design question is not which memory to "
    "use but in what ratio and in what order — which is §13's open question, and §16 admits the ratio "
    "was never systematically varied.",
  "cost": {"compute": {"kind": "hybrid", "attn_layers": 2, "total_layers": 8},
           "cache": {"kind": "hybrid", "attn_layers": 2, "total_layers": 8,
                     "kv_heads": 8, "dim": REF["head_dim"] * 8}},
  "engine": {"softmax": False, "stateRule": "gated_delta"},
},

# =================== 2025: sparsity, trained in ============================
{
  "slug": "nsa_2025", "short": "NSA", "order": 0,
  "name": "Native Sparse Attention",
  "date": "2025-02-16", "date_kind": "arxiv_v1", "arxiv_id": "2502.11089",
  "paper": "Native Sparse Attention: Hardware-Aligned and Natively Trainable Sparse Attention",
  "authors": "Yuan et al. (15 authors; first author Jingyang Yuan)",
  "venue": "ACL 2025 — Best Paper Award",
  "covers": ["sparse_and_topk_attention", "deepseek_compressed_sparse_attention"],
  "axis": "cost", "lesson": "§12",
  "era": "Sparsity, trained in",
  "problem":
    "§7's catch, unanswered since 2019. Top-k attention saves the work of *combining* values but not the "
    "work of *scoring* every key to find out which k are best — 'if scoring all keys was the expensive "
    "part, naive top-k has not solved the main problem'. And most sparse methods were applied only at "
    "inference to a model trained densely, so the model never learned to work with the pattern it would "
    "be served under.",
  "responds_to": ["sparse_transformer_2019", "reformer_2020", "gqa_2023"],
  "mechanism":
    "Three branches run in parallel for every query and are merged by a learned gate: a *compressed* "
    "branch that attends to coarse block summaries of the whole past; a *selected* branch that attends "
    "at full resolution to the top-n blocks; and a *sliding window* branch that keeps recent tokens "
    "exact. The answer to §7's catch is the connection between the first two — the compression branch's "
    "scores *are* the ranking used to select blocks, so the proposal step is a by-product of a "
    "computation already being done rather than an extra pass. The kernels are designed around "
    "GQA-grouped memory access, and the whole thing is differentiable, so it is trained with the "
    "sparsity in place rather than having it imposed afterwards.",
  "buys":
    "Substantial speedups over full attention on 64K sequences across decoding, forward *and* backward "
    "propagation, while matching or exceeding full-attention models on general benchmarks. Being "
    "natively trainable is the part that had been missing: it reduces pretraining compute rather than "
    "only inference compute.",
  "gives_up":
    "Selection is block-granular, so a single decisive token inside an unselected block is invisible — "
    "compression 'can lose token-level detail because one summary now speaks for several tokens', as "
    "§12 puts it, and the top-k step can miss a block on top of that. The design is tightly co-fitted "
    "to particular kernels and hardware, which is a real dependency: §7 records V4's own sparse budget "
    "being cut from 1024 to 256 for backward-kernel reasons, and that is the same force. It is also "
    "worth being precise about which bill this pays — the paper's claims are about compute and speed, "
    "and it does not claim a reduction in KV-cache storage. The selected branch attends to the original "
    "tokens, so they have to still be there.",
  "choose_when":
    "When you are training a long-context model from scratch and can afford the kernel work. This is "
    "Road 2 in §17 — build the architecture so long sequences are affordable natively.",
  "next_problem":
    "Can the same idea be retrofitted to an already-trained dense model, cheaply?",
  "cost": {"compute": {"kind": "nsa", "m": 32, "n": 16, "w": 512},
           "cache": {"kind": "kv_plus_blocks", "kv_heads": 8, "m": 32}},
  "engine": {"maskKind": "block_topk", "m": 2, "k": 2},
},

{
  "slug": "dsa_2025", "short": "DSA", "order": 1,
  "name": "DeepSeek Sparse Attention (V3.2-Exp)",
  "date": "2025-09-29", "date_kind": "vendor_release",
  "primary_url": "https://api-docs.deepseek.com/news/news250929/",
  "quoted_evidence":
    "DeepSeek official announcement dated 2025-09-29: DSA 'achieves fine-grained sparse attention with "
    "minimal impact on output quality - boosting long-context performance & reducing compute cost.' "
    "Tech report: https://github.com/deepseek-ai/DeepSeek-V3.2-Exp/blob/main/DeepSeek_V3_2.pdf",
  "paper": "DeepSeek-V3.2-Exp tech report (GitHub, not arXiv)",
  "authors": "DeepSeek-AI", "venue": "Vendor release, 2025",
  "covers": ["deepseek_compressed_sparse_attention"], "axis": "cost", "lesson": "§12",
  "era": "Sparsity, trained in",
  "problem":
    "NSA is trained in from the start. DeepSeek-V3.2-Exp is a continuation of an existing V3.1 "
    "checkpoint, so the sparsity had to be introduced into a model that was already trained dense.",
  "responds_to": ["nsa_2025", "mla_2024"],
  "mechanism":
    "Two pieces: a *lightning indexer* that scores which earlier tokens are worth reading, and a "
    "token-selector that keeps the top ones — fine-grained token selection rather than NSA's block "
    "selection. It sits on top of MLA, so the cache is already narrow before the selection reduces what "
    "is read from it.",
  "buys":
    "Reported faster long-context training and inference at essentially unchanged benchmark quality "
    "against its own V3.1-Terminus baseline, and the release cut API prices by more than half — which is "
    "the most direct evidence available that the saving is real in production, since it is a price the "
    "vendor has to honour.",
  "gives_up":
    "It is labelled experimental by its own authors. The indexer is an extra learned component that has "
    "to be trained and can itself mis-rank. And fine-grained selection is harder to make "
    "hardware-friendly than block selection — the reason NSA chose blocks in the first place.",
  "choose_when":
    "When you have a strong dense checkpoint and want long-context economics without pretraining again.",
  "next_problem":
    "Nothing on this timeline yet supersedes it. This is the current edge of the compression road.",
  "evidence_note":
    "DeepSeek publishes tech reports to GitHub rather than arXiv, so this date is verified against the "
    "vendor's own dated announcement page (the date is in the URL) rather than the arXiv API. Marked "
    "vendor_release, not arxiv_v1.",
  "cost": {"compute": {"kind": "topk_naive", "k": 2048},
           "cache": {"kind": "latent", "dim": 512 + 64}},
},

# ===================== The course's own record =============================
{
  "slug": "drope", "short": "DroPE", "order": 0,
  "name": "DroPE — dropping positional embeddings after training",
  "date": "2025-12-13", "date_kind": "arxiv_v1", "arxiv_id": "2512.12167",
  "paper": "Extending the Context of Pretrained LLMs by Dropping Their Positional Embeddings",
  "authors": "Gelberg, Eguchi, Akiba, Cetin", "venue": "Sakana AI, arXiv 2025",
  "covers": ["drope"], "axis": "position", "lesson": "\u00a79",
  "era": "Sparsity, trained in",
  "problem":
    "RoPE is defined at any position, so you can ask it for the rotation at 256K after training only "
    "to 8K, and the formula returns a number. That establishes the positional rule is defined there, "
    "not that the model can use it: every layer learned to operate with the positional patterns "
    "inside the training range. Extending past it had meant expensive long-context finetuning.",
  "responds_to": ["rope_2021", "yarn_2023", "ntk_aware_2023"],
  "mechanism":
    "Invert the usual move. Rather than repairing the positional signal so it keeps working further "
    "out, *remove* it. The paper's argument is three-part: positional embeddings are a valuable "
    "inductive bias during pretraining that speeds convergence; over-reliance on that explicit signal "
    "is precisely what blocks generalisation to unseen lengths, even under the scaling methods above; "
    "and they are not an inherent requirement of language modelling, so they can be dropped after "
    "pretraining following a short recalibration phase. The attention mechanism retains an implicit "
    "sense of order from the causal mask alone.",
  "buys":
    "Zero-shot context extension with no long-context finetuning at all, reported to hold across "
    "models and dataset sizes without damaging the model inside its original training context, and "
    "reported to outperform both specialised long-context architectures and the established RoPE "
    "scaling methods.",
  "gives_up":
    "The recalibration phase is still training, so this is not a switch you flip at inference. "
    "Dropping the explicit positional signal means giving up the ability to represent position "
    "directly at all and relying on what the causal structure implies, which is a strong bet about "
    "what the model actually needs. And these are one paper's reported results on its own "
    "comparisons; the extension ceiling that \u00a79 warns about is an empirical property of a model "
    "and a procedure, and it does not stop being one because the procedure is new.",
  "choose_when":
    "Road 1 in \u00a717 \u2014 you trained at an affordable length and want to serve much longer \u2014 in the "
    "case where you would rather remove the positional machinery than keep patching it.",
  "next_problem":
    "How far extension can be pushed before you should have trained long in the first place is still "
    "open, and \u00a716 lists it as an experiment V5 owes.",
  "evidence_note":
    "READ THIS ONE CAREFULLY \u2014 it is the entry where the sources and the lesson do not line up. "
    "\u00a79 says of the V4 record: 'What the available record does not establish: the exact DroPE "
    "algorithm or which rotary dimensions it changes,' and its widget 'deliberately does not simulate "
    "an unverified DroPE mechanism.' That caution is about V4's internal step. But a paper named "
    "exactly DroPE, on exactly this problem, does exist and is dated eight months before the session: "
    "arXiv 2512.12167, v1 2025-12-13, verified against the arXiv API like every other date here. "
    "What this page does NOT claim is that V4's DroPE is this method. One detail argues against it: "
    "\u00a79 records V4 applying DroPE 'before annealing', inside training, while this paper drops "
    "positional embeddings *after* pretraining and makes zero-shot extension without long-context "
    "finetuning its headline. So the card describes the published method, and the identification with "
    "V4's step remains exactly as unestablished as \u00a79 says it is.",
  "reach": {"defined_beyond_training": True, "earned_beyond_training": True,
            "note": "Reported zero-shot extension after a short recalibration; ceiling is empirical."},
}
]


# ---------------------------------------------------------------------------
# What this page checked, and what it found.
#
# §18: "check every launch date against the actual paper, release or primary
# source... If I have made one here, catch that too." These are the results of
# doing that. Both lists are here — the things that came out different AND the
# things that came out right — because a page that only publishes the
# discrepancies is not reporting a check, it is reporting a grievance.
#
# Every entry needs a `source`. verify.py enforces it.
# ---------------------------------------------------------------------------
CORRECTIONS = [
{
  "id": "drope-has-a-paper",
  "severity": "substantive",
  "claim": "\u00a79: 'What the available record does not establish: the exact DroPE algorithm or which "
           "rotary dimensions it changes.' The section is built around DroPE having no resolvable "
           "public source, and its widget 'deliberately does not simulate an unverified DroPE "
           "mechanism.'",
  "where": "LMS \u00a79",
  "finding":
    "A paper named exactly DroPE, on exactly this problem, exists and predates the session by eight "
    "months: arXiv 2512.12167, v1 2025-12-13, 'Extending the Context of Pretrained LLMs by Dropping "
    "Their Positional Embeddings' (Gelberg, Eguchi, Akiba, Cetin, Sakana AI). Its abstract: 'we break "
    "this key bottleneck by Dropping the Positional Embeddings of LMs after training (DroPE)'. The "
    "method is the inverse of the extension work above it \u2014 rather than repairing the positional "
    "signal so it survives further out, it removes the signal after pretraining following a short "
    "recalibration, and reports zero-shot context extension with no long-context finetuning. "
    "One detail does argue against the identification, and it is kept rather than smoothed over: "
    "\u00a79 records V4 applying DroPE 'before annealing', inside training, while the paper drops "
    "positional embeddings *after* pretraining. So this page describes the published method and does "
    "NOT claim that V4's DroPE is that method.",
  "why_it_matters":
    "\u00a79's caution is about the V4 cookbook, and as a statement about V4 it stands \u2014 nothing "
    "public establishes what V4's step did. What does not stand is the broader impression the section "
    "leaves, that a reader who wants the mechanism has nowhere to look. There is a citation, and this "
    "page's job was to find it. It is also the entry where this page most nearly repeated the "
    "instructor's own failure mode: the first draft of this card asserted 'no public paper exists' "
    "without checking, which is precisely the confident sentence \u00a718 warns about.",
  "source": "arXiv 2512.12167, v1 date verified against the arXiv API by src/verify.py like every "
            "other date here; abstract fetched from https://arxiv.org/abs/2512.12167",
},
{
  "id": "delta-rule-date",
  "severity": "substantive",
  "claim": "The delta rule dates from 2024. (Session transcript: 'that is how are this whole thing "
           "what we discuss is the delta net that paper came out in 2024'.)",
  "where": "Session 8 transcript, \u00a76 discussion",
  "finding":
    "Two different results are being collapsed into one date. The delta rule entered linear attention "
    "in 'Linear Transformers Are Secretly Fast Weight Programmers' (Schlag, Irie, Schmidhuber), arXiv "
    "v1 2021-02-22. That paper infers 'a memory capacity limitation of recent linearised softmax "
    "attention variants', proposes to 'replace the purely additive outer products by a delta rule-like "
    "programming instruction', and writes the update as read-then-write-the-difference \u2014 exactly the "
    "40 to 55 arithmetic the lesson demonstrates. The 2024 paper (Yang et al., arXiv v1 2024-06-10) is "
    "titled 'Parallelizing Linear Transformers with the Delta Rule over Sequence Length', and opens by "
    "saying existing algorithms 'do not parallelize over sequence length' \u2014 it made the rule trainable "
    "at scale, which is why it was usable from 2024 and not from 2021. The 2024 paper credits the "
    "origin itself: 'Schlag et al. propose DeltaNet'. The rule is older than both: Widrow and Hoff, "
    "1960, cited in the 2021 paper.",
  "why_it_matters":
    "The three-year gap is the interesting part of the story rather than a rounding error \u2014 a clean "
    "case of an idea being correct and unusable at the same time, with the bottleneck in the training "
    "algorithm and not the mechanism. One precision note in the other direction: the fused spelling "
    "'DeltaNet' appears in neither 2021 paper (Schlag et al. write 'Delta Network'), so it is the "
    "*rule* that dates to February 2021, not the name.",
  "source": "arXiv API v1 dates: 2102.11174 = 2021-02-22, 2406.06484 = 2024-06-10, both checked on "
            "every build. Quotes from the two abstracts and from \u00a75 of arXiv 2406.06484.",
},
{
  "id": "nsa-which-bill",
  "severity": "clarification",
  "claim": "'compression -> fewer entries stored' \u2014 \u00a712 presents sequence compression as reducing what "
           "is stored, alongside top-k reducing what is read.",
  "where": "LMS \u00a712",
  "finding":
    "Not an error \u2014 a distinction worth drawing, because the published mechanism closest to \u00a712's "
    "description does not behave the way the sentence would suggest. \u00a712 attributes the mechanism to "
    "DeepSeek-V4's Compressed Sparse Attention and describes top-k running over the block *summaries*, "
    "ranked by a small low-rank indexer. For that mechanism as described, 'fewer entries stored' is "
    "internally coherent: if only summaries are retained for long-range history, storage genuinely "
    "falls. But the published paper nearest to it, Native Sparse Attention (arXiv 2502.11089), works "
    "differently in the way that matters here: its selected branch attends to the *original* tokens in "
    "the chosen blocks, so those tokens have to remain in the cache, and the block summaries are an "
    "addition to what is stored rather than a replacement for it. Its abstract claims speedups across "
    "decoding, forward and backward propagation and never claims a storage reduction; the paper frames "
    "the decode saving as how much KV cache must be *loaded*, and explicitly distinguishes itself from "
    "methods that focus on KV-cache reduction.",
  "why_it_matters":
    "\u00a73 is careful to separate the two bills, so which one a mechanism pays down is the whole "
    "question. Two mechanisms that both get called 'compressed sparse attention' can pay different "
    "bills: NSA banks compute and bandwidth, while DeepSeek's later DSA does get a memory saving \u2014 by "
    "sitting on top of MLA's latent cache, not from the sparsity.",
  "source": "arXiv 2502.11089 \u00a73.3.2 and \u00a75.2, and its abstract. LMS \u00a712 checked directly: the text "
            "contains no occurrence of 'NSA' or 'native sparse', and attributes the mechanism to "
            "DeepSeek-V4.",
},
{
  "id": "alibi-metric",
  "severity": "context",
  "claim": "Not an error in the lesson \u2014 a caveat this page adds, because ALiBi is on the required "
           "list and is usually described only by its headline result.",
  "where": "Required mechanism absent from the lesson body",
  "finding":
    "ALiBi's 'train short, test long' result is a perplexity result. The abstract states it that way: "
    "the model 'extrapolates to input sequences of length 2048, achieving the same perplexity as a "
    "sinusoidal position embedding model trained on inputs of length 2048'. Perplexity is dominated by "
    "the many easy local predictions and barely moves when one distant lookup fails.",
  "why_it_matters":
    "This is \u00a715's own warning running the other way. The lesson says a needle-in-a-haystack pass is "
    "not a complete long-context evaluation; the converse is that a perplexity pass is not either, and "
    "perplexity is the metric the whole extrapolation literature was built on. The further claim that "
    "a monotone recency penalty is structurally unable to retrieve something tens of thousands of "
    "tokens back is this page's inference from the mechanism, not a result quoted from the paper \u2014 "
    "at ALiBi's smallest head slope of 2^-8, a 40,000-token gap carries about 156 logits of penalty. "
    "The paper's own sliding-window analysis points the same way, conceding ALiBi 'might not be using "
    "contexts longer than the ones it was trained on'.",
  "source": "Press, Smith & Lewis, arXiv 2108.12409 \u2014 abstract (the title names no metric) and the "
            "paper's sliding-window analysis. The 156-logit figure is arithmetic from the published "
            "slope schedule, labelled here as inference rather than a quoted result.",
},
]

RETRACTIONS = [
{
  "id": "rope-sign",
  "claimed":
    "An earlier draft of this page accused \u00a78 of an internal sign inconsistency: it derives "
    "R(i\u03b8)q \u00b7 R(j\u03b8)k = q \u00b7 R((j\u2212i)\u03b8)k and then states that the positional part of the score "
    "depends on i \u2212 j. The draft called it 'the kind of slip that survives review'.",
  "refuted_by":
    "The RoPE paper does the same thing, in the same document. It states its headline requirement as "
    "an inner product equal to g(x_m, x_n, m\u2212n) \u2014 query minus key, the lesson's i \u2212 j \u2014 while its "
    "own derivation produces the opposite-signed rotation R(\u0398, n\u2212m), and it uses n\u2212m as g's third "
    "argument elsewhere. Dependence on (i\u2212j) and dependence on (j\u2212i) are the same statement about "
    "the same quantity, and the lesson's actual claim \u2014 that the score depends on the distance "
    "between the tokens and is unchanged when both move together \u2014 is correct either way.",
  "why_retracted":
    "The accusation held the lesson to a standard the field's own canonical reference does not meet. "
    "That is not a correction, it is a pedantry, and publishing it would have been unfair. It is kept "
    "here rather than deleted because a page that lists only the checks that found something is not "
    "reporting a check \u2014 and because this is what the adversarial pass was for: it was an "
    "independent model, prompted to refute rather than confirm, that killed this one.",
  "source": "arXiv 2104.09864, \u00a73.2 and \u00a73.4.2.",
},
]

CONFIRMATIONS = [
{
  "id": "cache-formula",
  "claim": "\u00a710: 48 layers, 8 KV heads, head_dim 128, bf16, 32,768 tokens -> one user \u2248 6.44 GB; "
           "eight users \u2248 51.54 GB.",
  "result": "Correct. Recomputed from the formula on every build: 2 x 48 x 8 x 128 x 32,768 x 2 = "
            "6,442,450,944 bytes = 6.4425 GB, and 51.54 GB at eight. The build refuses to draw the "
            "cost plane if that ever stops matching.",
  "source": "src/chronology.py kv_bytes(); gate_cost_model() in src/verify.py.",
},
{
  "id": "gqa-ratio",
  "claim": "\u00a711: with 8 query heads, GQA at 2 KV heads 'stores one quarter as many K/V heads as MHA', "
           "so its KV cache is four times smaller.",
  "result": "Correct, and it is the cleanest statement of why GQA is a baseline rather than an answer: "
            "it changes the constant, not the growth.",
  "source": "\u00a710's formula is linear in kv_heads; 2/8 = 1/4.",
},
{
  "id": "quadratic-arithmetic",
  "claim": "\u00a72 and \u00a73: six hundred tokens give 360,000 scores; T=10,000 gives 100,000,000; "
           "T=100,000 gives 10,000,000,000.",
  "result": "Correct. Also checked in the other direction \u2014 the page's own engine computes the full "
            "T x T score matrix and the causal mask leaks exactly zero weight to the future, which is "
            "assertion A2.",
  "source": "Arithmetic, and site/engine.js assertion A2.",
},
]
