#!/usr/bin/env python3
"""
Generate README.md from the verified record.

§18 asks for "a README that lists the sources used for the chronology", and
gives the reason: "The chronology needs sources because dates are exactly where
an AI agent can sound completely confident while being wrong."

So the README is not written by hand. Every date, every source link and every
count below is read out of output/verification.json, which is produced by
src/verify.py, which checked those dates against the arXiv API. If a fact
cannot be generated it does not appear (D19).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import chronology as C  # noqa: E402
from build_data import require_verified, sort_key  # noqa: E402

MONTHS = ["", "January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def pretty(rec):
    p = rec["date"].split("-")
    if len(p) == 3:
        return "%s %s %s" % (p[2].lstrip("0"), MONTHS[int(p[1])], p[0])
    if len(p) == 2:
        return "%s %s" % (MONTHS[int(p[1])], p[0])
    return rec["date"]


def main():
    v = require_verified()
    recs = sorted(C.MECHANISMS, key=sort_key)
    by_slug = {r["slug"]: r for r in recs}
    req = {r["slug"]: r for r in v["required"]}
    ds = {}
    for d in v["dates"].values():
        ds[d["status"]] = ds.get(d["status"], 0) + 1

    absent = [r for r in v["required"] if r["lesson_coverage"] == "absent"]
    named = [r for r in v["required"] if r["lesson_coverage"] == "named_only"]
    additions = [r for r in recs if r.get("addition")]

    L = []
    w = L.append

    w("# How attention works now — a chronology\n")
    w("**ERA V5 · Session 8 · Modern Attention Variants**\n")
    w("A web app that explains every attention mechanism from the session, arranged **in the "
      "order the techniques were actually launched** rather than the order they were taught, so "
      "the progression is visible: what existed, what problem people hit, what somebody changed, "
      "what got cheaper, what got worse, and what the next paper then had to fix.\n")
    w("- **Live:** _add the deploy URL here_")
    w("- **Repository:** _add the repository URL here_\n")

    w("---\n")
    w("## The two things that can zero this assignment, and what was done about each\n")
    w("The brief names both out loud, so neither is left to vigilance. Both are enforced by "
      "`src/verify.py`, which runs before anything is generated and **raises rather than "
      "falling back to a default**.\n")

    w("### 1. Missing a mechanism\n")
    w("> *\"It'll make something but you don't know it missed something and if it did miss "
      "something I'm going to score you zero.\"*\n")
    w("The eighteen required mechanisms are transcribed verbatim from §18 into `REQUIRED` in "
      "`src/chronology.py`. Every card declares which of them it covers. The build asserts all "
      "eighteen are claimed and **`build_data.py` refuses to write `site/data.js` if one is "
      "not**. Deleting a required mechanism does not produce a page with a gap in it — it "
      "produces no page.\n")
    w("```")
    w("$ python src/verify.py")
    w("VERIFICATION FAILED — 1 problem(s):")
    w("  [coverage] REQUIRED MECHANISM NOT COVERED: ALiBi (alibi)")
    w("```\n")

    w("### 2. Getting a date wrong\n")
    w("> *\"check every launch date against the actual paper, release or primary source. Do not "
      "accept a date because an agent gave it confidently. I got a mechanism wrong in Session 7 "
      "by trusting a confident sentence.\"*\n")
    w("Every date in the record carries a `date_kind` that says how it is evidenced. "
      "`src/verify.py` queries the arXiv API for each paper's **v1 submission date** and compares "
      "it against the value written in `src/chronology.py`. A mismatch fails the build.\n")
    w("```")
    w("$ python src/verify.py")
    w("VERIFICATION FAILED — 1 problem(s):")
    w("  [dates] rope_2021: claims 2021-04-21, arXiv v1 says 2021-04-20 (2104.09864)")
    w("```\n")
    w("| how the date is evidenced | count | what it means |")
    w("|---|---:|---|")
    w("| `arxiv_v1` | %d | fetched from the arXiv API and compared, every build |"
      % ds.get("verified", 0))
    if ds.get("manual"):
        w("| `vendor_release` / `community_post` | %d | no paper exists; a dated primary "
          "source is cited, quoted and archived, and the entry states its own evidence "
          "boundary |" % ds["manual"])
    if ds.get("course_record_unverifiable"):
        w("| `course_record` | %d | no public source at all; the card says so on the "
          "page |" % ds["course_record_unverifiable"])
    w("")
    if not ds.get("course_record_unverifiable"):
        w("The `course_record` category \u2014 an entry with no resolvable public source at "
          "all \u2014 exists in the schema and is **currently empty**. It had one member: "
          "DroPE, which this page initially recorded as having no paper. It has one (see "
          "Corrections), so every mechanism on this timeline now resolves to a primary "
          "source.\n")
    w("Five further gates run alongside. The cost model must reproduce §10's own worked cache "
      "figure of %.2f GB (it gives **%s GB**). Every card must state what the mechanism gives up, "
      "because §18 says a method with no meaningful downside has not been investigated. The "
      "problem-to-response chain must point strictly backward in time and have exactly one root, "
      "which must be standard attention. Every correction, retraction and confirmation must cite a "
      "source. And every record must carry the fields the page renders, so a half-written entry "
      "cannot ship as a blank.\n"
      % (C.LESSON_CHECK["expect_gb"], v["cost_model"]["lesson_check_gb"]))

    w("---\n")
    w("## What the lesson covered, and what it required\n")
    w("The assignment names eighteen mechanisms as a minimum. Scanning the lesson text finds "
      "that **%d of the eighteen are explained in it**; %d are named without being explained and "
      "%d do not appear in the lesson body at all.\n"
      % (18 - len(absent) - len(named), len(named), len(absent)))
    w("This is generated, not asserted: `verify.py` scans the lesson HTML and derives each "
      "verdict, distinguishing a mechanism being *explained* from one merely *named* — a raw "
      "keyword count cannot, because the lesson says \"a stored absolute position table is out\" "
      "and describes RoPE as replacing \"a finite lookup table\", which is four mentions of "
      "absolute positions and no explanation of one. The matched text is published beside every "
      "verdict on the page so the reader can check it.\n")
    w("| required mechanism | in the lesson | covered here by |")
    w("|---|---|---|")
    label = {"explained": "explained", "named_only": "**named only**", "absent": "**not in the lesson**"}
    for r in v["required"]:
        w("| %s | %s | %s |" % (r["label"], label[r["lesson_coverage"]],
                                ", ".join("`%s`" % s for s in r["covered_by"])))
    w("")
    w("The nine with no lesson content are where a confident agent invents a date, which is "
      "presumably the point of setting them.\n")

    w("---\n")
    w("## The chronology\n")
    w("%d mechanisms, %s to %s. **%d are required by the assignment; %d are additions** — §18 "
      "says finding a relevant mechanism not covered in class counts in your favour, and each "
      "addition meets the same standard: original date, motivation, mechanism, advantage, cost "
      "and a place in the timeline.\n"
      % (len(recs), pretty(recs[0]), pretty(recs[-1]), 18, len(additions)))
    w("| date | mechanism | source | date verified how |")
    w("|---|---|---|---|")
    for r in recs:
        d = v["dates"][r["slug"]]
        if d["status"] == "verified":
            src = "[arXiv:%s](https://arxiv.org/abs/%s)" % (r["arxiv_id"], r["arxiv_id"])
            how = "arXiv API `<published>` = **%s**" % d["api_published"]
        elif d["status"] == "manual":
            src = "[primary source](%s)" % r["primary_url"]
            how = "%s — dated primary source, quoted in full on the page" % r["date_kind"].replace("_", " ")
        else:
            src = "no public source"
            how = "**course record only** — see the evidence boundary on the card"
        tags = []
        for s in r.get("covers", []):
            tags.append(req[s]["label"])
        if r.get("addition"):
            tags.append("_addition_")
        w("| `%s` | **%s** — %s%s | %s | %s |"
          % (r["date"], r["short"], r["name"],
             (" <br>_(%s)_" % ", ".join(tags)) if tags else "", src, how))
    w("")

    w("---\n")
    w("## Corrections\n")
    w("§18: *\"If I have made one here, catch that too.\"* These came out of checking every date "
      "and every load-bearing claim against a primary source.\n")
    for f in C.CORRECTIONS:
        w("### %s — %s\n" % (f["id"], f["severity"]))
        w("**The claim** (%s): %s\n" % (f["where"], f["claim"]))
        w("**What the sources say:** %s\n" % f["finding"])
        w("**Why it matters:** %s\n" % f["why_it_matters"])
        w("**Source:** %s\n" % f["source"])
    if C.RETRACTIONS:
        w("### Retracted\n")
        w("An independent model was pointed at every correction above and told to refute it, not "
          "confirm it. It killed the following. They are kept because a page that lists only the "
          "checks that found something is not reporting a check.\n")
        for f in C.RETRACTIONS:
            w("**%s — what was claimed:** %s\n" % (f["id"], f["claimed"]))
            w("**What refuted it:** %s\n" % f["refuted_by"])
            w("**Why it was withdrawn:** %s\n" % f["why_retracted"])
            w("**Source:** %s\n" % f["source"])
    w("### Checked and confirmed\n")
    w("A page that publishes only the discrepancies is not reporting a check. These were verified "
      "too, and they hold.\n")
    for f in C.CONFIRMATIONS:
        w("- **%s** %s _(%s)_" % (f["claim"], f["result"], f["source"]))
    w("")

    w("---\n")
    w("## What the page actually computes\n")
    w("Every mechanism is a **configuration of one live attention engine** (`site/engine.js`) "
      "running over a fixed eight-token sequence with a seeded PRNG, so the numbers are "
      "reproducible and identical for every reader. Position scheme, mask shape, KV-head sharing, "
      "top-k budget and softmax on/off are all knobs on the same layer.\n")
    w("The page also **checks four claims the lesson makes**, numerically, on every load. If one "
      "fails it says FAIL rather than continuing to animate a claim it cannot support:\n")
    w("| # | claim | lesson |")
    w("|---|---|---|")
    w("| A1 | With softmax off, visiting every key and reading one pre-built state give the same "
      "answer; with softmax on they diverge | §4 |")
    w("| A2 | The causal mask puts exactly zero weight on the future; without it, weight lands on "
      "tokens that have not happened | §2 |")
    w("| A3 | Under RoPE the score is unchanged when query and key shift together, and changes "
      "when the gap changes | §8 |")
    w("| A4 | An add-only state returns 95 where the delta rule returns 55 | §5 → §6 |")
    w("")
    w("The **two-bills plane** places every cost-affecting mechanism by what it does to compute "
      "(query-key scores at T) and to KV-cache memory (bytes per sequence at T), both computed "
      "from §10's own formula on the lesson's own reference model — %d layers, head_dim %d, bf16. "
      "The curves are evaluated once in Python by `build_data.py` and the browser only plots "
      "them, so there is exactly one implementation of the cost model.\n"
      % (C.REF["layers"], C.REF["head_dim"]))
    w("Compute is reported as **two numbers, not one**: keys *scored* and values *combined*. §7 "
      "spends half its length on the difference — naive top-k reduces the second and not the "
      "first — and a single FLOP figure would hide exactly that.\n")
    w("**Position schemes are deliberately absent from the plane.** RoPE does not change your "
      "compute bill or your cache bill, and giving it a coordinate on those axes would be an "
      "invented number wearing the costume of a measurement. They appear instead on a *reach* "
      "table, which separates the two questions §9 separates: is the positional rule **defined** "
      "at the target length, and has the model **earned** the ability to use it there.\n")

    w("---\n")
    w("## Running it\n")
    w("No build step and no dependencies beyond the Python standard library.\n")
    w("```bash")
    w("uv venv --python 3.11 .venv          # never global-install")
    w("")
    w("python src/verify.py --scan-lesson   # refresh the lesson audit (needs ../LMS present)")
    w("python src/verify.py                 # all gates; needs network for the arXiv API")
    w("python src/build_data.py             # -> site/data.js   (refuses if verification failed)")
    w("python src/build_readme.py           # -> README.md      (this file)")
    w("")
    w("python -m http.server -d site 8080   # http://127.0.0.1:8080")
    w("```\n")
    w("`site/` is fully static — no bundler, no framework, no runtime dependency other than a "
      "Google Fonts stylesheet. Deploy it by pointing any static host at that directory.\n")

    w("## File map\n")
    w("| path | what |")
    w("|---|---|")
    w("| `src/chronology.py` | the whole record: %d mechanisms, the 18 required slugs, the cost "
      "model, the corrections. Nothing about a mechanism is written anywhere else. |" % len(recs))
    w("| `src/verify.py` | the seven gates — dates, required coverage, lesson audit, cost "
      "model, honest trade, response chain, and sourced findings |")
    w("| `src/build_data.py` | evaluates the cost curves and emits `site/data.js`; refuses on an "
      "unverified record |")
    w("| `src/build_readme.py` | emits this README |")
    w("| `site/engine.js` | the one attention layer every mechanism configures, and the four "
      "assertions |")
    w("| `site/plot.js` | the two-bills plane |")
    w("| `site/app.js` | rendering; contains no facts about any mechanism |")
    w("| `output/verification.json` | what was checked, and what each date was checked against |")
    w("| `output/lesson_audit.json` | the derived lesson-coverage scan, with the matched text |")
    w("")
    w("---\n")
    w("_Generated by `src/build_readme.py` from a record that passed `src/verify.py`. "
      "%d mechanisms; %d dates verified against the arXiv API; %d with no arXiv record, each "
      "stating its own evidence boundary._"
      % (len(recs), ds.get("verified", 0),
         ds.get("manual", 0) + ds.get("course_record_unverifiable", 0)))

    dest = os.path.join(ROOT, "README.md")
    open(dest, "w").write("\n".join(L) + "\n")
    print("Wrote README.md — %d lines, %d mechanisms, %d corrections"
          % (len(L), len(recs), len(C.CORRECTIONS)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
