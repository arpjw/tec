"""Check a built interior against its manuscript: text integrity, notes, contents, and page placement.

  uv run python essay/book/verify.py [volume_i]
"""
import difflib
import html as htmllib
import importlib
import re
import subprocess
import sys
from pathlib import Path

BOOK = Path(__file__).resolve().parent
sys.path.append(str(BOOK))


def words(text):
    text = htmllib.unescape(re.sub(r"<[^>]+>", " ", text)).replace("\u00ad", "")
    text = re.sub(r"[’‘]", "'", text).replace("-", "")
    return [re.sub(r"(?<=[a-z])\d+$", "", w) for w in re.findall(r"[a-z0-9']+", text.lower())]  # drop glued note markers


def norm(s):
    return " ".join(words(s))


def main():
    name = next((a for a in sys.argv[1:] if not a.startswith("-")), "volume_i")
    v = importlib.import_module(name)
    pdf = BOOK / "out" / name.replace("_", "-") / "interior.pdf"
    raw = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    pages = [re.sub(r"-\n", "", p) for p in raw.split("\f")[:-1]]
    flat = [norm(p) for p in pages]
    problems = []

    def check(ok, msg):
        print(("ok    " if ok else "FAIL  ") + msg)
        if not ok:
            problems.append(msg)

    src = v.SOURCE.read_text()
    body = re.search(r"</header>(.*?)</article>", src, re.S).group(1)
    titles = [htmllib.unescape(t) for t in re.findall(r'<span class="toc-title">(.*?)</span>', src)]
    first = lambda needle, start=0: next((i for i in range(start, len(flat)) if norm(needle) in flat[i]), None)

    # Text integrity: every word of the essay, preface, and dedication, in order, nothing extra but furniture.
    def compare(label, source_html, start, end, furniture=()):
        got = " ".join(flat[start:end]).split()
        want = words(source_html)
        sm = difflib.SequenceMatcher(None, want, got, autojunk=False)
        missing = [" ".join(want[a:b]) for op, a, b, c, d in sm.get_opcodes() if op in ("replace", "delete")]
        extra = [" ".join(got[c:d]) for op, a, b, c, d in sm.get_opcodes() if op in ("replace", "insert")]
        furniture = {norm(v.TITLE), *map(norm, titles), "notes", *map(norm, furniture)}
        chrome = sorted({w for f in furniture | {norm(v.AUTHOR), "volume"} for w in f.split()}, key=len, reverse=True)

        def is_chrome(e):  # running heads, folios, section numerals, and the letter-spaced opening title
            rest = e.replace(" ", "")
            for w in chrome:
                rest = rest.replace(w, "")
            return re.fullmatch(r"[\divxl]*", rest) is not None

        extra = [e for e in extra if not is_chrome(e)]
        check(not missing, f"{label}: {len(want)} words, none missing" + (f" (missing: {missing[:5]})" if missing else ""))
        check(not extra, f"{label}: nothing added or duplicated" + (f" (extra: {extra[:5]})" if extra else ""))

    contents_at = next(i for i, p in enumerate(flat) if p.startswith("contents"))
    opening = first(v.AUTHOR, contents_at + 1)
    notes_at = next(i for i in range(opening, len(flat)) if flat[i].startswith("notes"))
    compare("Essay", re.sub(r'<a class="fn".*?</a>', "", body.split('<section class="notes"')[0]), opening, notes_at)
    if v.PREFACE:
        pre = first("preface")
        compare("Preface", v.PREFACE, pre, pre + 3, [v.PREFACE_TITLE, v.PREFACE_SIGN])
    if v.DEDICATION:
        ded = first(v.DEDICATION)
        check(ded is not None and ded % 2 == 0 and not re.search(r"\d", pages[ded]), f"Dedication verbatim, unnumbered, recto (p. {ded + 1})")

    # Sections in order, contents page numbers match folios.
    heads = [first(t, opening) for t in titles]
    check(None not in heads and heads == sorted(heads), f"All {len(titles)} contents entries found in order")
    toc = dict((norm(t), n) for t, n in re.findall(r"^(.+?)\s+(\d+)$", " ".join(pages[contents_at].split("\n")), re.M))
    toc_nums = re.findall(r"\b(\d+)\b", pages[contents_at])
    folios = [re.findall(r"(\d+)\s*$", pages[h].strip()) for h in heads]
    folios = [f[0] if f else "?" for f in folios]
    check(toc_nums == folios, f"Contents page numbers match folios: {' '.join(folios)}")

    # Notes: markers point to the right entries, in order.
    refs = re.findall(r'class="fn" id="note-ref-(\d+)" href="#([\w-]+)"', src)
    ids = re.findall(r'<li id="([\w-]+)"', src.split('<section class="notes"')[1])
    check([r for _, r in refs] == ids[: len(refs)] and [int(n) for n, _ in refs] == list(range(1, len(refs) + 1)),
          f"{len(refs)} note markers map to notes 1-{len(ids)} in order")

    # Placement: openings on rectos (odd PDF pages), blanks are versos and truly empty.
    rectos = {"Half-title": 0, "Title page": first("volume i", 1), "Contents": contents_at, "Essay opening": opening, "Notes": notes_at,
              "Colophon": first(v.MOTTO)}
    if v.PREFACE:
        rectos["Preface"] = first("preface")
    for k, i in rectos.items():
        check(i is not None and i % 2 == 0, f"{k} on recto (p. {None if i is None else i + 1})")
    blanks = [i + 1 for i, p in enumerate(pages) if not p.strip()]
    check(all(n % 2 == 0 for n in blanks[:-1]) and (not blanks or blanks[-1] == len(pages) or blanks[-1] % 2 == 0),
          f"Blank pages are versos or the final leaf: {blanks}")
    check(len(pages) % 2 == 0 and len(pages) >= 24, f"{len(pages)} pages: even, at least Lulu's hardcover minimum of 24")
    if v.EDITION:
        check(norm(v.EDITION["footer"]) in flat[-1] or any(norm(v.EDITION["footer"]) in p for p in flat[-3:]), "Colophon footer present")
    print("\n" + ("All checks passed." if not problems else f"{len(problems)} problem(s)."))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
