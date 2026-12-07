"""Check that every Dilts quotation in ll_common.EXPLAIN / SIZES is in the source article.

Usage:  python3 check_quotes.py "<A Brief History of Logical Levels>.docx | .txt"

Text inside curly double quotes is treated as verbatim. An ellipsis marks a cut, so each
piece between ellipses must appear in the article. Exits 1 if any piece is missing.
"""
import re
import sys

from ll_common import EXPLAIN, SIZES, SPELL_CHECKER, WHY_LEVELS


def load(path):
    if path.lower().endswith(".docx"):
        import docx
        d = docx.Document(path)
        parts = [p.text for p in d.paragraphs]
        for t in d.tables:
            for row in t.rows:
                parts += [c.text for c in row.cells]
        return "\n".join(parts)
    return open(path, encoding="utf-8").read()


def norm(t):
    t = re.sub(r"[“”‘’\"'`]", "", t)
    t = re.sub(r"\s*[—–-]+\s*", " ", t)
    return re.sub(r"\s+", " ", t).strip().lower()


def pieces(s):
    for q in re.findall(r"“([^”]*)”", s):
        for frag in re.split(r"…|\.\.\.", q):
            frag = norm(frag).strip(" .,;:")
            if len(frag) > 3:
                yield frag


def quoted_fields():
    for k, e in EXPLAIN.items():
        yield f"{k}.quote", e["quote"]
        for f in ("person", "org", "depth", "change"):
            yield f"{k}.{f}", e[f][0]
        for i, m in enumerate(e.get("more", ())):
            yield f"{k}.more[{i}]", m
    for k, v in SIZES.items():
        yield f"size.{k}", v[2]
    yield "SPELL_CHECKER", "“" + SPELL_CHECKER.strip("“”") + "”"
    yield "WHY_LEVELS", "“" + WHY_LEVELS.strip("“”") + "”"


def main():
    src = norm(load(sys.argv[1]))
    bad = n = 0
    for name, s in quoted_fields():
        for frag in pieces(s):
            n += 1
            if frag not in src:
                bad += 1
                print(f"MISSING  {name}: {frag}")
    print(f"{n - bad} of {n} quoted passages found in the article")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
