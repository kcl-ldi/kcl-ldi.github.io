"""Merge publications.json (King's Pure) and scholar.json (Google Scholar) into one list with uniform venue names.

Pure's record wins when both have a paper. Corrections go in the tables below.
"""
import difflib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# Left out, by the start of the title
EXCLUDE = (
    # earlier versions, or second records, of papers that are listed
    "Spectrum Projection Score:", "Thinking Hard, Going Misaligned", "Multi-faceted multimodal monosemanticity",
    "Differentiable Causal Structure Learning with Identifiability Guarantees", "and Depersonalisation for",
    "ReFract: Perspective-Aware", "Enhancing Treatment Effect Estimation with Generation-Driven",
    # edited proceedings, theses and data sets
    "ArgXAI-25:", "Proceedings of the", "Causal Deep Learning with Applications in Healthcare", "Tasmanian Orange Roughy",
    # meeting abstracts
    "468. ", "485. ", "FP11 ", "Loss of Pyramidal Neuron Excitability", "Estimating individual benefit from adjuvant",
    "An Open-Source Tool for Reproducible Image", "BRAIN, a framework", "How much zooplankton", "Using machine learning to interpolate historic",
)
# Venue corrections, by the start of the title: checked against arXiv comments and Scholar
VENUES = {
    "Pull Requests as a Training Signal": "ICML 2026",
    "Position: Self-Play Only Evolves": "ICML 2026",
    "Hunt Instead of Wait": "ICML 2026",
    "Latent refinement decoding": "NeurIPS 2026",
    "Where and How Far": "AAAI 2027",
    "The Impact of Off-Policy": "ACL 2026",
    "A Function-Centric Perspective": "Transactions on Machine Learning Research",
    "Pathway Activity Autoencoders": "BIBM 2024",
    "Beyond RAG for Agent Memory": "arXiv",
    "HiMe:": "EMNLP 2026 (Demo)",
    "Improving Treatment Effect Estimation with LLM": "ICML 2025 Workshop on Foundation Models for Structured Data",
}
YEARS = {"Latent refinement decoding": "2026", "The Impact of Off-Policy": "2026"}
TITLES = {
    "Chatbotmanip: ": "ChatbotManip: ", "Automonitor-bench: ": "AutoMonitor-Bench: ", "Fgvirony: A chinese": "FGVIrony: A Chinese",
    "Fipo: ": "FIPO: ", "Gazegcn: ": "GazeGCN: ", "Lass: ": "LASS: ", "Llmlink: Dual llms": "LLMLink: Dual LLMs",
    "Scope: ": "SCOPE: ", "Webwalker: Benchmarking llms": "WebWalker: Benchmarking LLMs", "jailbreak llms? investigating": "jailbreak LLMs? Investigating",
    "llm-based": "LLM-based", "Memguide: Intent-driven memory selection for goal-oriented multi-session llm": "MemGuide: Intent-driven memory selection for goal-oriented multi-session LLM",
    "with psychosocial functioning in …": "with psychosocial functioning in healthy individuals", "EnhancedCode Generationwith": "Enhanced Code Generation with",
}
# Conferences and workshops: first match wins
CONFERENCES = [
    (r"Semantic Evaluation", "SemEval"), (r"Argument mining", "ArgMining"), (r"VarDial|Similar Languages", "VarDial"),
    (r"BlackboxNLP", "BlackboxNLP"), (r"TrustNLP", "TrustNLP"), (r"ArgXAI", "ArgXAI"),
    (r"Multilinguality in the Era", "Workshop on Multilinguality in the Era of LLMs"),
    (r"Asia-Pacific Chapter|International Joint Conference on Natural Language", "IJCNLP-AACL"),
    (r"European Chapter of the|\bEACL", "EACL"), (r"Nations of the Americas|\bNAACL", "NAACL"),
    (r"Empirical Methods|\bEMNLP", "EMNLP"), (r"International Conference on Computational (Linguistics|…)", "COLING"),
    (r"Annual Meeting of the Association for|\bACL\b", "ACL"),
    (r"European Conference on Artificial Intelligence", "ECAI"), (r"\bAAAI\b", "AAAI"),
    (r"Artificial Intelligence and Statistics", "AISTATS"), (r"Learning Representations|\bICLR", "ICLR"),
    (r"International Conference on Machine Learning|\bICML", "ICML"), (r"Neural Information Processing Systems|NeurIPS", "NeurIPS"),
    (r"Conference on Language Modeling", "COLM"), (r"Computer Vision and Pattern", "CVPR"), (r"SIGKDD", "KDD"),
    (r"Fairness, Accountability", "FAccT"), (r"European Semantic Web", "ESWC"), (r"Database Systems for Advanced", "DASFAA"),
    (r"Computer, Software and Modeling", "ICCSM"),
]
JOURNALS = {
    "npj precision oncology": "npj Precision Oncology", "journal for immunotherapy of cancer": "Journal for ImmunoTherapy of Cancer",
    "journal of experimental & clinical cancer research": "Journal of Experimental & Clinical Cancer Research",
    "ieee computer graphics and applications": "IEEE Computer Graphics and Applications",
    "briefings in bioinformatics": "Briefings in Bioinformatics", "european journal of operational research": "European Journal of Operational Research",
    "allergy: european journal of allergy and clinical immunology": "Allergy", "nature medicine": "Nature Medicine",
    "innov. life": "The Innovation Life", "transactions on machine learning research (tmlr)": "Transactions on Machine Learning Research",
    "preprints": "Preprint", "osf": "OSF Preprints",
}


def letters(s):
    return re.sub(r"[\W_]", "", s.casefold())


def starting(table, title):
    return next((v for k, v in table.items() if letters(title).startswith(letters(k))), None)


def venue_name(raw, year):
    """"EMNLP 2026", "Findings of ACL 2025", "Nature Communications, 2025", "arXiv, 2026"; "" if unknown."""
    if not raw or raw == "King's College London":
        return ""
    if re.search(r"arxiv", raw, re.I):
        return f"arXiv, {year}"
    for pattern, name in CONFERENCES:
        if re.search(pattern, raw, re.I):
            y = re.search(r"\b(20\d\d)\b", re.sub(r"\(.*?,.*?\)", "", raw))
            s = f"{name} {y[1] if y else year}"
            if "Findings" in raw:
                s = "Findings of " + s
            if re.search(r"\bDemo", raw):
                s += " (Demo)"
            if re.search(r"Workshops", raw):
                s += " Workshops"
            return s
    s = re.sub(r"(,\s*\d|\s\d+\s*(\(|,|$)).*$", "", raw).strip(" ,.…")
    return f"{JOURNALS.get(s.casefold(), s)}, {year}"


def same(a, b):
    x, y = letters(a), letters(b)
    n = min(len(x), len(y))

    def close(p, q):
        m = difflib.SequenceMatcher(None, p, q, False)
        return m.quick_ratio() > 0.88 and m.ratio() > 0.88
    return x == y or close(x, y) or (n > 30 and close(x[:n], y[:n]))


def load():
    pure = json.loads((ROOT / "publications.json").read_text(encoding="utf-8"))["publications"]
    scholar = json.loads((ROOT / "scholar.json").read_text(encoding="utf-8"))
    first = str(min(int(p["date"][:4]) for p in pure))
    out = []

    def preprint(v):
        return v.startswith(("arXiv", "medRxiv", "bioRxiv", "OSF", "Preprint"))

    records = [dict(p, year=p["date"][:4], truncated=False, pure=True) for p in pure] + [dict(p, pure=False) for p in scholar]
    for p in records:
        year = p["year"] = starting(YEARS, p["title"]) or p["year"]
        fixed = starting(VENUES, p["title"])
        raw = "" if letters(p["venue"]) == letters(p["title"]) else p["venue"]
        p["venue"] = (fixed if re.search(r"\d{4}", fixed) else f"{fixed}, {year}") if fixed else venue_name(raw, year)
    # Pure first, then Scholar's published versions, then preprints
    records.sort(key=lambda p: (not p["pure"], preprint(p["venue"]), not p["venue"]))
    for p in records:
        if p["title"].casefold().startswith(tuple(x.casefold() for x in EXCLUDE)) or p["year"] < first:
            continue
        twin = next((k for k in out if same(k["title"], p["title"])), None)
        if twin:
            twin["venue"] = twin["venue"] or p["venue"]
            twin["members"] = sorted(set(twin["members"]) | set(p["members"]))
            continue
        out.append(p)
    for p in out:
        for a, b in TITLES.items():
            p["title"] = p["title"].replace(a, b)
    for p in out:
        p["authors"] = [a.title() if re.match(r"[A-Z]{2}", a) and a.isupper() else a for a in p["authors"]]
    dropped = [p["title"] for p in out if not p["venue"]]
    out = [p for p in out if p["venue"]]
    out.sort(key=lambda p: p["title"].casefold())
    out.sort(key=lambda p: (p["year"], p["date"] if p["date"][:4] == p["year"] else ""), reverse=True)
    return out, dropped
