#!/usr/bin/env python3
"""
scan_tells.py - mechanical AI-tell detection.

Usage:
    python3 scan_tells.py draft.txt
    python3 scan_tells.py draft.docx
    cat draft.md | python3 scan_tells.py -

Covers the layer a machine can check: Tier 1 and Tier 2 vocabulary, em dashes,
sentence burstiness, scaffolding artifacts, formatting residue, and the
structural openers. The judgment layer (tidy anecdotes, both-sidesing,
uniform positivity) still needs a human or model read.
"""

import re
import sys
import subprocess
from collections import Counter

TIER1_VERBS = """delve leverage underscore underscores harness foster fostering navigate utilize
facilitate streamline streamlining bolster illuminate showcase showcases embark elevate elevating
empower empowering unleash unlock uncover optimize garner resonate resonates revolutionize
synthesize elucidate transcend reimagine intertwine entwine espouse exemplify underpin underpins""".split()

TIER1_NOUNS = """tapestry landscape realm ecosystem paradigm synergy synergies testament beacon
journey interplay intricacies symphony kaleidoscope tempest whimsy quest roadmap endeavor
myriad plethora advancements trajectory""".split()

TIER1_ADJ = """pivotal crucial seamless seamlessly robust vibrant intricate meticulous meticulously
nuanced cutting-edge transformative game-changing groundbreaking unparalleled invaluable
multifaceted commendable indelible poignant profound profoundly relentless relentlessly
tireless tirelessly unwavering unyielding timeless ever-evolving fast-paced""".split()

TIER2 = """comprehensive significant significantly essential critical key dynamic innovative
powerful notable notably vital vast explore enhance ensure highlight reveal engage embrace
insights perspective framework approach strategy challenges opportunities potential impactful
genuinely truly remarkably arguably typically thought-provoking well-being resilience
perseverance dedication high-quality step-by-step sustainable sustainability""".split()

STOCK_PHRASES = [
    "in today's fast-paced", "it's important to note", "it is important to note",
    "it is worth noting", "plays a pivotal role", "plays a crucial role",
    "stands as a testament", "rich tapestry", "navigate the complexities",
    "in conclusion", "in summary", "at its core", "that being said",
    "a key takeaway", "paving the way for", "valuable insights",
    "deeper understanding of", "shed light on", "when it comes to",
    "not only", "here's the kicker", "here's the thing", "the best part",
    "i hope this email finds you well", "look no further", "deep dive into",
    "let's explore", "let's unpack", "let's break down",
]

SCAFFOLDING = [
    "certainly! here", "certainly, here", "i hope this helps", "let me know if",
    "as an ai language model", "as of my last knowledge", "knowledge cutoff",
    "[insert", "utm_source=chatgpt", "best regards", "i hope this clarifies",
]

STRUCTURAL_OPENERS = [
    "in this section we", "as we've seen", "as we have seen", "this essay will",
    "this article will", "in this article we", "overall,", "ultimately,",
    "furthermore,", "moreover,", "additionally,", "as we move forward",
    "the first reason is", "the second reason is", "despite the challenges",
]


def read_text(path):
    if path == "-":
        return sys.stdin.read()
    if path.lower().endswith((".docx", ".doc")):
        try:
            return subprocess.run(["pandoc", "-t", "plain", path],
                                  capture_output=True, text=True, check=True).stdout
        except Exception as e:
            sys.exit(f"Could not read {path} via pandoc: {e}")
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def find_words(text_lower, wordlist):
    hits = Counter()
    for w in wordlist:
        n = len(re.findall(r"\b" + re.escape(w) + r"\b", text_lower))
        if n:
            hits[w] = n
    return hits


def sentences(text):
    body = re.sub(r"\s+", " ", text)
    parts = re.split(r"(?<=[.!?])\s+", body)
    return [p.strip() for p in parts if len(p.split()) >= 2]


def report(title, items, fmt="{k} x{v}"):
    if not items:
        return 0
    print(f"\n{title}")
    total = 0
    for k, v in (items.items() if isinstance(items, (dict, Counter)) else items):
        print("   " + fmt.format(k=k, v=v))
        total += v if isinstance(v, int) else 1
    return total


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    text = read_text(sys.argv[1])
    low = text.lower()
    score = 0

    print("=" * 62)
    print("AI TELL SCAN")
    print("=" * 62)

    words = text.split()
    print(f"\nWords: {len(words)}")

    # --- punctuation ---
    em = text.count("\u2014")
    en = text.count("\u2013")
    if em or en:
        print(f"\nDASHES  em: {em}   en: {en}")
        print("   Target: 1 or fewer. Antier deliverables: zero.")
        score += em + en
    else:
        print("\nDASHES  clean")

    # --- vocabulary ---
    score += report("TIER 1 VERBS (never use)", find_words(low, TIER1_VERBS))
    score += report("TIER 1 NOUNS (never use)", find_words(low, TIER1_NOUNS))
    score += report("TIER 1 ADJ/ADV (never use)", find_words(low, TIER1_ADJ))

    t2 = find_words(low, TIER2)
    if t2:
        t2total = sum(t2.values())
        print(f"\nTIER 2 (allowed alone, convicts in clusters): {t2total} total")
        for k, v in t2.most_common(12):
            print(f"   {k} x{v}")
        if t2total > 8:
            print("   ^ cluster density is high; thin these out")
            score += t2total - 8

    score += report("STOCK PHRASES", Counter(
        {p: low.count(p) for p in STOCK_PHRASES if low.count(p)}))
    score += report("SCAFFOLDING ARTIFACTS (never ship)", Counter(
        {p: low.count(p) for p in SCAFFOLDING if low.count(p)}))
    score += report("STRUCTURAL / SIGNPOST OPENERS", Counter(
        {p: low.count(p) for p in STRUCTURAL_OPENERS if low.count(p)}))

    # --- formatting residue ---
    fmt_hits = Counter()
    bold_bullets = len(re.findall(r"^\s*[-*\u2022]\s*\*\*[^*]+\*\*\s*[:.]", text, re.M))
    if bold_bullets:
        fmt_hits["bold-first bullets"] = bold_bullets
    emoji = len(re.findall(r"[\U0001F300-\U0001FAFF\u2705\u2728\u27A1\u2B05]", text))
    if emoji:
        fmt_hits["emoji"] = emoji
    curly = text.count("\u201c") + text.count("\u201d") + text.count("\u2019")
    if curly:
        fmt_hits["curly quotes"] = curly
    semis = text.count(";")
    if semis:
        fmt_hits["semicolons"] = semis
    score += report("FORMATTING RESIDUE", fmt_hits)

    # --- burstiness ---
    sents = sentences(text)
    if sents:
        lens = [len(s.split()) for s in sents]
        avg = sum(lens) / len(lens)
        var = sum((l - avg) ** 2 for l in lens) / len(lens)
        sd = var ** 0.5
        shortest, longest = min(lens), max(lens)
        print(f"\nBURSTINESS")
        print(f"   sentences: {len(lens)}   mean: {avg:.1f}w   sd: {sd:.1f}")
        print(f"   shortest: {shortest}w   longest: {longest}w")
        if sd < 6:
            print("   FLAG low burstiness. AI trends uniform. Force a spread.")
            score += 5
        if shortest > 6:
            print("   FLAG no short sentence. Add one of 6 words or fewer.")
            score += 3
        if longest < 25:
            print("   FLAG no long sentence. Add one of 25+ words.")
            score += 3
        # runs of similar length
        runs = 0
        for i in range(len(lens) - 2):
            window = lens[i:i + 3]
            if max(window) - min(window) <= 3:
                runs += 1
        if runs:
            print(f"   FLAG {runs} run(s) of three similar-length sentences.")
            score += min(runs, 5)

    # --- rule of three ---
    r3 = len(re.findall(r"\b\w+ly,\s+\w+ly,\s+and\s+\w+ly\b", low))
    r3 += len(re.findall(r"\b(\w+), (\w+),? and (\w+)\b", low)) // 6
    if r3:
        print(f"\nRULE-OF-THREE CANDIDATES: ~{r3} (verify by reading)")

    print("\n" + "=" * 62)
    verdict = ("CLEAN" if score <= 3 else
               "MINOR" if score <= 10 else
               "HEAVY" if score <= 30 else "MACHINE-SHAPED")
    print(f"TELL SCORE: {score}   VERDICT: {verdict}")
    print("=" * 62)
    print("\nReminder: a clean score is not a human text. After subtracting")
    print("tells, add the human markers (SKILL.md section 6) or the draft")
    print("stays flat and AI-shaped.")


if __name__ == "__main__":
    main()
