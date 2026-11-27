"""Command line: large-print-puzzles wordsearch|sudoku ..."""
import argparse
import os
import random
import sys

from . import __version__, sudoku, wordsearch
from .render import html_book, su_svg, ws_svg


def _write(path, text):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def build_wordsearch(args):
    rng = random.Random(args.seed)
    custom = [w for w in (args.words or "").split(",") if w.strip()]
    pages, answers = [], []
    for k in range(args.count):
        if custom:
            words, title = custom, args.title or "Word Search"
        else:
            theme = args.theme
            words = wordsearch.pick_words(wordsearch.THEMES[theme], args.num_words, rng)
            title = args.title or theme.title()
        p = wordsearch.generate(words, size=args.size, seed=rng.randrange(1 << 30))
        t = "%s #%d" % (title, k + 1)
        pages.append(ws_svg(p, t))
        answers.append(ws_svg(p, t, answers=True))
    return pages, answers


def build_sudoku(args):
    rng = random.Random(args.seed)
    pages, answers = [], []
    for k in range(args.count):
        p = sudoku.generate(args.level, seed=rng.randrange(1 << 30))
        t = "%s #%d (%s)" % (args.title or "Sudoku", k + 1, args.level.title())
        pages.append(su_svg(p, t))
        answers.append(su_svg(p, t, answers=True))
    return pages, answers


def main(argv=None):
    ap = argparse.ArgumentParser(prog="large-print-puzzles",
                                 description="Generate printable large-print word search and sudoku pages.")
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="kind", required=True)
    for name in ("wordsearch", "sudoku"):
        sp = sub.add_parser(name)
        sp.add_argument("-n", "--count", type=int, default=4, help="number of puzzles (default 4)")
        sp.add_argument("--seed", type=int, default=None, help="seed for reproducible output")
        sp.add_argument("--title", default=None)
        sp.add_argument("-o", "--out", default="out", help="output folder (default ./out)")
        sp.add_argument("--format", choices=("html", "svg"), default="html",
                        help="html = one print-ready file (default); svg = one file per page")
        sp.add_argument("--paper", choices=("letter", "a4"), default="letter")
        if name == "wordsearch":
            sp.add_argument("--theme", choices=sorted(wordsearch.THEMES), default="garden")
            sp.add_argument("--words", help="comma-separated custom word list (used for every puzzle)")
            sp.add_argument("--size", type=int, default=15, help="grid size (default 15)")
            sp.add_argument("--num-words", type=int, default=12)
        else:
            sp.add_argument("--level", choices=sorted(sudoku.LEVELS), default="easy")
    args = ap.parse_args(argv)
    try:
        pages, answers = (build_wordsearch if args.kind == "wordsearch" else build_sudoku)(args)
    except ValueError as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    base = "%s-puzzles" % args.kind
    if args.format == "html":
        path = os.path.join(args.out, base + ".html")
        _write(path, html_book(pages + answers, base, args.paper))
        print("wrote %s (%d puzzle pages + %d answer pages). Open it and print / save as PDF." % (path, len(pages), len(answers)))
    else:
        for i, s in enumerate(pages, 1):
            _write(os.path.join(args.out, "%s-%02d.svg" % (args.kind, i)), s)
        for i, s in enumerate(answers, 1):
            _write(os.path.join(args.out, "%s-%02d-answers.svg" % (args.kind, i)), s)
        print("wrote %d SVG files to %s" % (len(pages) + len(answers), args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
