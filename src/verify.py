#!/usr/bin/env python3
"""
The gates. Nothing is emitted until these pass.

The assignment names two ways to score zero, out loud:

  1. Miss a mechanism.  "It'll make something but you don't know it missed
     something and if it did miss something I'm going to score you zero."
  2. Get a date wrong.  "Check every launch date against the actual paper,
     release or primary source. Do not accept a date because an agent gave it
     confidently."

So neither is left to vigilance. Gate 1 asserts every one of the instructor's
18 required mechanisms is claimed by some card. Gate 2 checks every arXiv date
against the arXiv API. Gate 3 derives the lesson-coverage audit by scanning the
lesson text rather than letting anyone hand-label it. Gate 4 reproduces §10's
own worked cache number from our formula, and Gate 5 enforces §18's rule that
every mechanism must have a stated downside.

On failure this raises. There is no default, no fallback and no partial
credit: build_data.py and build_readme.py refuse to run unless
output/verification.json says complete=true (D31 — a wrong fact is worse than
an absent one; D35 — a value that silently falls back to a constant must say
so, and here it simply may not exist).

    python src/verify.py --scan-lesson   # refresh the lesson audit from ../LMS
    python src/verify.py                 # all gates (needs network for arXiv)
    python src/verify.py --offline       # structure only; marks complete=false
"""
import hashlib
import json
import os
import re
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "output")
LMS = os.path.abspath(os.path.join(ROOT, "..", "LMS"))
LESSON_AUDIT = os.path.join(OUT, "lesson_audit.json")
VERIFICATION = os.path.join(OUT, "verification.json")

sys.path.insert(0, HERE)
import chronology as C  # noqa: E402


class GateFailure(Exception):
    pass


FAILURES = []


def fail(gate, msg):
    FAILURES.append("[%s] %s" % (gate, msg))


# ---------------------------------------------------------------------------
# Lesson scan. Produces output/lesson_audit.json.
#
# Only counts and short snippets are recorded — the lesson text itself is the
# instructor's course material and is not copied into this repo. The audit
# stores the sha256 of the source HTML so a stale artifact is detectable.
# ---------------------------------------------------------------------------
def extract_lesson_text():
    src = os.path.join(LMS, "Axiom — Learning OS.html")
    if not os.path.exists(src):
        raise GateFailure(
            "Lesson HTML not found at %s.\n"
            "Run this once from a checkout that sits beside the LMS folder:\n"
            "    python src/verify.py --scan-lesson\n"
            "It writes output/lesson_audit.json, which is committed, so the audit is\n"
            "reproducible afterwards without redistributing the lesson text." % src
        )
    raw = open(src, encoding="utf-8", errors="replace").read()
    sha = hashlib.sha256(raw.encode("utf-8", "replace")).hexdigest()
    s = re.sub(r"<script.*?</script>", "", raw, flags=re.S | re.I)
    s = re.sub(r"<style.*?</style>", "", s, flags=re.S | re.I)
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    import html as _h
    s = _h.unescape(s)
    s = re.sub(r"[ \t]+", " ", s)
    return s, sha


def scan_lesson():
    """Derive lesson_coverage per required slug. Nobody hand-labels this."""
    text, sha = extract_lesson_text()
    low = text.lower()

    # The §18 coverage list itself mentions every required mechanism by name.
    # A name that appears ONLY inside that sentence is not taught — it is the
    # requirement, not the content. So the list sentence is excised before the
    # body is scanned, which is the whole point of the audit.
    list_marker = "standard attention, absolute learned positions"
    body = low
    while list_marker in body:
        i = body.index(list_marker)
        j = body.find("drope", i)
        j = body.find(".", j) if j != -1 else i + 400
        body = body[:i] + " " * (j - i + 1) + body[j + 1:]

    def hits(probes, hay, original):
        """Count occurrences and capture the sentences they occur in."""
        n, snips = 0, []
        for probe in probes:
            for m in re.finditer(re.escape(probe.lower()), hay):
                n += 1
                a = max(0, m.start() - 90)
                b = min(len(original), m.end() + 110)
                snip = " ".join(original[a:b].split())
                if len(snips) < 3 and snip not in snips:
                    snips.append(("..." if a else "") + snip + ("..." if b < len(original) else ""))
        return n, snips

    audit = {}
    for slug, label in C.REQUIRED:
        probes = C.LESSON_PROBES[slug]
        # The saved page renders the lesson twice (a "Zen"/"Split" duplicate),
        # so raw counts are doubled. Halve for a per-lesson figure.
        t_n, t_s = hits(probes["teach"], body, text)
        n_n, n_s = hits(probes["name"], body, text)
        teach, named = t_n // 2, n_n // 2
        if teach >= 1:
            verdict = "explained"
        elif named >= 1:
            verdict = "named_only"
        else:
            verdict = "absent"
        audit[slug] = {
            "label": label, "verdict": verdict,
            "teach_hits": teach, "name_hits": named,
            "probes": probes,
            "evidence": (t_s or n_s)[:3],
        }

    os.makedirs(OUT, exist_ok=True)
    with open(LESSON_AUDIT, "w") as f:
        json.dump({"source_sha256": sha, "source": "Axiom — Learning OS.html",
                   "audit": audit}, f, indent=2, sort_keys=True)
    return audit


# ---------------------------------------------------------------------------
# Gate 2: dates.
# ---------------------------------------------------------------------------
def arxiv_published(ids, retries=3):
    """Return {arxiv_id: 'YYYY-MM-DD'} — the v1 submission date, from the API."""
    got, batch = {}, 40
    for i in range(0, len(ids), batch):
        chunk = ids[i:i + batch]
        url = ("https://export.arxiv.org/api/query?id_list=%s&max_results=%d"
               % (",".join(chunk), len(chunk)))
        for attempt in range(retries):
            try:
                xml = urllib.request.urlopen(url, timeout=60).read().decode()
                break
            except Exception as e:
                if attempt == retries - 1:
                    raise GateFailure("arXiv API unreachable after %d tries: %s" % (retries, e))
                time.sleep(2 * (attempt + 1))
        for entry in re.findall(r"<entry>.*?</entry>", xml, re.S):
            m = re.search(r"<id>https?://arxiv\.org/abs/([0-9.]+)v?\d*</id>", entry)
            p = re.search(r"<published>(\d{4}-\d{2}-\d{2})", entry)
            t = re.search(r"<title>(.*?)</title>", entry, re.S)
            if m and p:
                got[m.group(1)] = {"published": p.group(1),
                                   "title": " ".join(t.group(1).split()) if t else ""}
        time.sleep(0.5)   # be polite to the API
    return got


def gate_dates(offline):
    """arxiv_v1 dates are checked against the API. Other kinds must carry
    explicit, resolvable evidence. A record cannot be silently 'verified'."""
    records = {}
    ids = [r["arxiv_id"] for r in C.MECHANISMS if r["date_kind"] == "arxiv_v1"]
    live = {} if offline else arxiv_published(sorted(set(ids)))

    for r in C.MECHANISMS:
        slug, kind, claimed = r["slug"], r["date_kind"], r["date"]
        rec = {"slug": slug, "date": claimed, "date_kind": kind}

        if kind == "arxiv_v1":
            aid = r.get("arxiv_id")
            if not aid:
                fail("dates", "%s is arxiv_v1 but has no arxiv_id" % slug)
                continue
            rec["arxiv_id"] = aid
            rec["primary_url"] = "https://arxiv.org/abs/%s" % aid
            if offline:
                rec["status"] = "unchecked_offline"
            elif aid not in live:
                fail("dates", "%s: arXiv returned no entry for %s" % (slug, aid))
                rec["status"] = "not_found"
            elif live[aid]["published"] != claimed:
                fail("dates", "%s: claims %s, arXiv v1 says %s (%s)"
                     % (slug, claimed, live[aid]["published"], aid))
                rec["status"] = "MISMATCH"
                rec["api_published"] = live[aid]["published"]
            else:
                rec["status"] = "verified"
                rec["api_published"] = live[aid]["published"]
                rec["api_title"] = live[aid]["title"]

        elif kind in ("vendor_release", "community_post"):
            if not r.get("primary_url"):
                fail("dates", "%s is %s but has no primary_url" % (slug, kind))
            if not r.get("quoted_evidence"):
                fail("dates", "%s is %s but quotes no evidence" % (slug, kind))
            if not r.get("evidence_note"):
                fail("dates", "%s is %s but states no evidence boundary" % (slug, kind))
            rec["status"] = "manual"
            rec["primary_url"] = r.get("primary_url")
            rec["quoted_evidence"] = r.get("quoted_evidence")

        elif kind == "course_record":
            if not r.get("quoted_evidence") or not r.get("evidence_note"):
                fail("dates", "%s is course_record and must quote the record and state "
                              "what it does not establish" % slug)
            rec["status"] = "course_record_unverifiable"
            rec["quoted_evidence"] = r.get("quoted_evidence")

        else:
            fail("dates", "%s has unknown date_kind %r" % (slug, kind))
            rec["status"] = "unknown_kind"

        records[slug] = rec
    return records


# ---------------------------------------------------------------------------
# Gates 1, 3, 4, 5.
# ---------------------------------------------------------------------------
def gate_coverage():
    """Every one of the instructor's 18 required mechanisms must be claimed."""
    claimed = {}
    known = {s for s, _ in C.REQUIRED}
    for r in C.MECHANISMS:
        for slug in r.get("covers", []):
            if slug not in known:
                fail("coverage", "%s claims unknown required slug %r" % (r["slug"], slug))
            claimed.setdefault(slug, []).append(r["slug"])
    for slug, label in C.REQUIRED:
        if slug not in claimed:
            fail("coverage", "REQUIRED MECHANISM NOT COVERED: %s (%s)" % (label, slug))
    return claimed


def gate_structure():
    """Fields every card needs, and §18's rule that nothing is free."""
    need = ["slug", "name", "short", "date", "date_kind", "paper", "authors",
            "era", "problem", "mechanism", "buys", "gives_up", "choose_when",
            "next_problem", "axis"]
    slugs = {r["slug"] for r in C.MECHANISMS}
    if len(slugs) != len(C.MECHANISMS):
        fail("structure", "duplicate slug in MECHANISMS")
    for r in C.MECHANISMS:
        for k in need:
            if not r.get(k):
                fail("structure", "%s is missing %s" % (r.get("slug", "?"), k))
        # §18: "If your page contains a method with five advantages and no
        # meaningful downside, go back and investigate it again."
        if len((r.get("gives_up") or "").split()) < 25:
            fail("structure", "%s: 'gives up' is too thin to be an honest trade" % r["slug"])
        for target in r.get("responds_to", []):
            if target not in slugs:
                fail("structure", "%s responds_to unknown slug %r" % (r["slug"], target))
        if not re.match(r"^\d{4}(-\d{2}){0,2}$", r["date"]):
            fail("structure", "%s has malformed date %r" % (r["slug"], r["date"]))


def gate_chain():
    """The problem -> response chain must be a DAG pointing strictly backward in
    time, with exactly one root, and that root must be standard attention.

    §18: "Everything else in the assignment should then be presented as a
    response to some limitation of what came before" and "Start with standard
    scaled dot-product attention." An edge pointing forward in time would be a
    chronology error that reads perfectly well in prose, so it is checked."""
    by = {r["slug"]: r for r in C.MECHANISMS}

    def key(d):
        p = d.split("-")
        p += ["01"] * (3 - len(p))
        return "-".join(p)

    roots = []
    for r in C.MECHANISMS:
        if not r.get("responds_to"):
            roots.append(r["slug"])
        for t in r.get("responds_to", []):
            if t not in by:
                fail("chain", "%s responds_to missing card %r" % (r["slug"], t))
            elif key(by[t]["date"]) > key(r["date"]):
                fail("chain", "%s (%s) responds_to %s (%s) — the chain points FORWARD in time"
                     % (r["slug"], r["date"], t, by[t]["date"]))
    if roots != ["mha_2017"]:
        fail("chain", "the chain must have exactly one root and it must be standard "
                      "attention; got %r" % (roots,))


def gate_findings():
    """Every correction and confirmation must cite a source. §18 asks for the
    chronology's sources because 'dates are exactly where an AI agent can sound
    completely confident while being wrong' — the same applies to a claim that
    the lesson got something wrong."""
    for f in C.CORRECTIONS:
        for k in ("id", "claim", "where", "finding", "why_it_matters", "source", "severity"):
            if not f.get(k):
                fail("findings", "correction %s is missing %s" % (f.get("id", "?"), k))
    for f in C.CONFIRMATIONS:
        for k in ("id", "claim", "result", "source"):
            if not f.get(k):
                fail("findings", "confirmation %s is missing %s" % (f.get("id", "?"), k))
    # A retracted claim carries a heavier burden than a live one: it has to say
    # what was asserted, what killed it, and where that came from. Otherwise a
    # retraction becomes a quiet delete, which is the thing D12 exists to stop.
    for f in C.RETRACTIONS:
        for k in ("id", "claimed", "refuted_by", "why_retracted", "source"):
            if not f.get(k):
                fail("findings", "retraction %s is missing %s" % (f.get("id", "?"), k))
    live = {f["id"] for f in C.CORRECTIONS}
    for f in C.RETRACTIONS:
        if f["id"] in live:
            fail("findings", "%s is listed as both a correction and a retraction" % f["id"])


def gate_cost_model():
    """Our formula must reproduce §10's own worked number: 48 layers, 8 KV
    heads, head_dim 128, bf16, 32,768 tokens -> 'one user = 6.44 GB'."""
    lc = C.LESSON_CHECK
    got = C.kv_bytes(lc["kv_heads"], lc["T"]) / 1e9
    if abs(got - lc["expect_gb"]) > 0.005:
        fail("cost_model", "§10 check: formula gives %.4f GB, lesson says %.2f GB"
             % (got, lc["expect_gb"]))
    for r in C.MECHANISMS:
        if r.get("cost"):
            for T in C.T_GRID:
                v = C.evaluate(r, T)          # raises on an unknown kind
                if v["cache_bytes"] <= 0 or v["score_pairs"] <= 0:
                    fail("cost_model", "%s: non-positive cost at T=%d" % (r["slug"], T))
    return {"lesson_check_gb": round(got, 4)}


def main():
    offline = "--offline" in sys.argv
    os.makedirs(OUT, exist_ok=True)

    if "--scan-lesson" in sys.argv:
        audit = scan_lesson()
        print("Lesson audit written to output/lesson_audit.json")
        for slug, a in audit.items():
            print("  %-38s %-10s  explain-hits=%d  any-hits=%d"
                  % (slug, a["verdict"], a["teach_hits"], a["name_hits"]))
        return 0

    if not os.path.exists(LESSON_AUDIT):
        try:
            scan_lesson()
        except GateFailure as e:
            print("FAIL [lesson_audit] %s" % e)
            return 1
    audit = json.load(open(LESSON_AUDIT))["audit"]

    gate_structure()
    claimed = gate_coverage()
    gate_findings()
    gate_chain()
    cost = gate_cost_model()
    try:
        dates = gate_dates(offline)
    except GateFailure as e:
        print("FAIL [dates] %s" % e)
        return 1

    complete = not FAILURES and not offline
    result = {
        "complete": complete,
        "offline": offline,
        "failures": FAILURES,
        "n_records": len(C.MECHANISMS),
        "required": [{"slug": s, "label": l, "covered_by": claimed.get(s, []),
                      "lesson_coverage": audit[s]["verdict"],
                      "lesson_teach_hits": audit[s]["teach_hits"],
                      "lesson_name_hits": audit[s]["name_hits"],
                      "lesson_evidence": audit[s]["evidence"]}
                     for s, l in C.REQUIRED],
        "dates": dates,
        "cost_model": cost,
        "corrections": C.CORRECTIONS,
        "retractions": C.RETRACTIONS,
        "confirmations": C.CONFIRMATIONS,
    }
    with open(VERIFICATION, "w") as f:
        json.dump(result, f, indent=2, sort_keys=True)

    if FAILURES:
        print("VERIFICATION FAILED — %d problem(s):" % len(FAILURES))
        for m in FAILURES:
            print("  " + m)
        return 1

    kinds = {}
    for d in dates.values():
        kinds[d["status"]] = kinds.get(d["status"], 0) + 1
    print("PASS  %d records, %d/%d required mechanisms covered"
          % (len(C.MECHANISMS), len(C.REQUIRED), len(C.REQUIRED)))
    print("      dates: " + ", ".join("%s=%d" % kv for kv in sorted(kinds.items())))
    print("      §10 cache check: %.4f GB (lesson says %.2f)"
          % (cost["lesson_check_gb"], C.LESSON_CHECK["expect_gb"]))
    if offline:
        print("      OFFLINE — complete=false, builds will refuse.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
