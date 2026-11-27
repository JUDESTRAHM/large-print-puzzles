# large-print-puzzles

Generate printable **large-print word search and sudoku** puzzles from the command line. One puzzle per page, big bold type, answer key at the end. Output is a single print-ready HTML file (open it, then Print or Save as PDF) or one SVG per page. Python 3.8+, standard library only, no account, no network.

Every word search puts each word in the grid exactly once and uses forward-only directions (no backwards words, easier on the eyes). Every sudoku has exactly one solution, and "easy" puzzles can be solved without guessing.

## Install

```
pip install git+https://github.com/JUDESTRAHM/large-print-puzzles
```

Or run from a clone without installing: `python3 -m large_print_puzzles ...`

## Usage

```
large-print-puzzles wordsearch -n 10 --theme birds -o out
large-print-puzzles wordsearch -n 3 --words "oak,maple,birch,cedar,willow,aspen,elm,pine" --title "Trees"
large-print-puzzles sudoku -n 10 --level easy -o out
large-print-puzzles sudoku -n 5 --level hard --format svg --paper a4
```

Options: `-n` count, `--seed` for reproducible output, `--title`, `--format html|svg`, `--paper letter|a4`.
Word search: `--theme` (garden, birds, kitchen, travel, holiday, winter, spring, thanksgiving), `--words`, `--size`, `--num-words`.
Sudoku: `--level easy|medium|hard`.

The HTML file holds all puzzle pages first, then the answer pages. In your browser choose Print, set margins to None, turn off headers and footers, and save as PDF.

## Sample output

Word search page (SVG output, rendered):

![word search sample](docs/sample-wordsearch.png)

Sudoku page:

![sudoku sample](docs/sample-sudoku.png)

## Tests

```
python3 -m unittest discover -s tests -t .
```

## License

MIT.

---

Want ready-made large-print books? See [Clear Print Press](https://clearprintpress.judestrahm.workers.dev).
