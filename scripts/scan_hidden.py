"""Scan PDFs for hidden / invisible text and AI-directed instructions.

Checks per character: near-white fill colour, tiny font (<4pt), off-page position.
Checks per page/XObject content stream: text render mode 3 (invisible).
Checks full text for prompt-injection style phrases.
Usage: python3 -I scan_hidden.py file1.pdf file2.pdf ...
"""
import re
import sys
import collections
import pdfplumber
import pypdf

INJECTION_PATTERNS = [
    r"ignore (all )?(the )?(previous|prior|above) instructions",
    r"if you are an? (ai|llm|language model|assistant)",
    r"(ai|llm) (reviewer|assistant)s?[, ]",
    r"give (a )?positive review",
    r"do not (mention|highlight) (any )?(negative|weakness)",
    r"as an ai",
    r"mention (that )?(you|an? (ai|llm|assistant|chatbot|language model))",
    r"(note|instruction)s? (to|for) (the )?(ai|llm|model|assistant)",
    r"acknowledg\w* (the use of|that) (an? )?(ai|llm|assistant|chatbot)",
]


def is_white(col):
    if col is None:
        return False
    v = col if isinstance(col, (list, tuple)) else [col]
    try:
        v = [float(x) for x in v]
    except (TypeError, ValueError):
        return False
    if len(v) == 1:
        return v[0] >= 0.92
    if len(v) == 3:
        return min(v) >= 0.92
    if len(v) == 4:
        return max(v) <= 0.08
    return False


def render_mode3_count(path):
    r = pypdf.PdfReader(path)
    hits = []
    for i, page in enumerate(r.pages, 1):
        streams = []
        try:
            c = page.get_contents()
            if c is not None:
                streams.append(c.get_data())
        except Exception:
            pass
        res = page.get("/Resources")
        res = res.get_object() if res is not None else {}
        xo = res.get("/XObject") if hasattr(res, "get") else None
        if xo is not None:
            for _, ref in xo.get_object().items():
                o = ref.get_object()
                if o.get("/Subtype") == "/Form":
                    try:
                        streams.append(o.get_data())
                    except Exception:
                        pass
        n = sum(len(re.findall(rb"(?<![\d.])3\s+Tr\b", s)) for s in streams)
        if n:
            hits.append((i, n))
    return hits


def scan(path):
    print(f"\n##### {path.split('/')[-1]}")
    flagged = collections.defaultdict(str)
    total = 0
    full_text = []
    with pdfplumber.open(path) as pdf:
        for pno, p in enumerate(pdf.pages, 1):
            W, H = p.width, p.height
            full_text.append(p.extract_text() or "")
            for ch in p.chars:
                total += 1
                reasons = []
                if is_white(ch.get("non_stroking_color")):
                    reasons.append("white")
                if ch["size"] < 4:
                    reasons.append("tiny")
                if ch["x1"] < 0 or ch["top"] < 0 or ch["x0"] > W or ch["bottom"] > H:
                    reasons.append("offpage")
                if reasons:
                    flagged[(pno, "+".join(reasons))] += ch["text"]
    print(f"characters checked: {total}")
    if flagged:
        for (pno, why), txt in sorted(flagged.items()):
            print(f"  p{pno} [{why}] {len(txt)} chars: {txt[:200]!r}")
    else:
        print("  no white / tiny / off-page characters")
    rm3 = render_mode3_count(path)
    print(f"  invisible render-mode-3 operators: {rm3 or 'none'}")
    text = "\n".join(full_text).lower()
    hits = []
    for pat in INJECTION_PATTERNS:
        for m in re.finditer(pat, text):
            s = max(0, m.start() - 80)
            hits.append(text[s:m.end() + 80].replace("\n", " "))
    print(f"  injection-phrase hits: {len(hits)}")
    for h in hits:
        print(f"    ...{h}...")
    r = pypdf.PdfReader(path)
    root = r.trailer["/Root"]
    print(f"  embedded files: {list(r.attachments.keys())}  JS/OpenAction: "
          f"{'/OpenAction' in root or '/JavaScript' in str(root.get('/Names', ''))}")


if __name__ == "__main__":
    for f in sys.argv[1:]:
        scan(f)
