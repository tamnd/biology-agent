# biology-agent

The tools of Biology 3.0, an open handbook of all of biology for self-learners. The text of the handbook is in [tamnd/biology-handbook](https://github.com/tamnd/biology-handbook). This repository holds `bhb`, the program that checks that text and writes its volumes as PDF, EPUB and web pages.

`bhb` 0.1.0 is a copy of `phb` 0.1.7, the toolchain of Physics 3.0 in [tamnd/physics3-agent](https://github.com/tamnd/physics3-agent), which is itself a copy of `mhb`, the toolchain of Math 3.0 in [tamnd/math3-agent](https://github.com/tamnd/math3-agent). The package, the command and the variables have new names (`bhb`, `BHB_ROOT` and the other `BHB_*` variables, `BIOLOGY_ENV`, `BIOLOGY_SITE`), so that the three tools can be on the same host. The rule codes are the same in the three tools, so that a fault has the same code in the three projects.

The program is `bhb`, a Python package. It reads the source format of the handbook (the folders, the YAML files and the Markdown forms), numbers the statements, resolves the cross references, checks the text, and writes a PDF through pandoc and Tectonic.

## Install

You need Python 3.14, [uv](https://docs.astral.sh/uv/), [pandoc](https://pandoc.org/) 3.x and [Tectonic](https://tectonic-typesetting.github.io/). The TikZ figures also use `pdfseparate` and `pdftocairo` from poppler: the package `poppler-utils` on Debian and Ubuntu (`apt install poppler-utils`), `poppler` in Homebrew. The build counts the pages of a PDF with `pdfinfo` of the same package when it is there. A program that is not on PATH stops bhb with its name and its package (`bhb/tools.py`), for example `bhb: the program pdfseparate is not on PATH (for the TikZ figures); install poppler-utils (apt install poppler-utils; brew install poppler)`. A CI workflow that builds the books or draws the figures must install all of them.

```sh
git clone https://github.com/tamnd/biology-agent
cd biology-agent
uv sync
```

To use `bhb` in another folder, install it as a tool:

```sh
uv tool install --from git+https://github.com/tamnd/biology-agent bhb
```

To run the release that a handbook pins (`agent_version` in its `EDITION`), use uvx, which keeps one environment for each release:

```sh
uvx --python 3.14 --from git+https://github.com/tamnd/biology-agent@v0.1.0 bhb check
```

## Usage

Each command works on one handbook. Give its folder with `--root`; without it, `bhb` takes `$BHB_ROOT`, else the nearest folder above the current one with an `EDITION` file, else the current folder. When this `bhb` is not the release that `agent_version` in `EDITION` pins, the first line of the output is a warning with the command that runs the pin, and the command still runs. Another version is not the pin. An editable checkout is the pin only at the tag of the pin with no changes, a `git+URL@ref` install only when the ref is the tag, and an install from a folder never, because a checkout of main reports the version of the last release. `bhb check --strict` and `bhb site build|pages|sync --strict` stop with exit code 1 there, and so do they when the environment variable `CI` is set (GitHub Actions sets `CI=true`). Run the pin with `uvx --python 3.14 --from git+https://github.com/tamnd/biology-agent@vX.Y.Z bhb check`. uvx keeps one environment for each release in the uv cache and never changes it, so a run with another pin on the same host does not change it. `uv tool install --force` replaces the one `bhb` on PATH of the account, under the runs that use it.

```sh
bhb check --root ../biology-handbook              # all volumes
bhb check --volume C1 --format json                # one volume, as JSON
bhb build --volume C1                              # build/C1-cell-biology-<version>.pdf and .epub
bhb build --volume C1 --formats tex                # only the LaTeX, in build/C1/
bhb build --all --draft                            # a quick PDF of each volume: build/<code>-draft.pdf
bhb build --volume C1 --draft --chapter 3          # chapter 3 alone, quick: build/C1-draft-3.pdf
bhb build --volume all --jobs 6                     # the books that changed, six at a time (default: the cores less two)
bhb figs --volume C1                               # draw the figures into .cache/figs/C1/, and the pictures of each active language
bhb figs --volume C1 --lang en                     # only the English figures
bhb number --volume C1                             # list the labels with their numbers
bhb i18n status --lang vi --files                  # the state of the Vietnamese translation, file by file
bhb check --lang vi --volume S1                    # the checks of the Vietnamese files of S1
bhb build --volume S1 --lang vi                    # build/S1-<version>-vi.pdf and .epub
bhb figs --volume S14 --lang vi                    # draw the figures of S14 with the Vietnamese labels of i18n/vi/figs/
bhb rules --check docs/quality.md                  # the table of the rules in docs/quality.md is the list of bhb
bhb pins                                           # fetch the records of data/pins/ that the registries need and do not have
bhb roadmap check                                  # the catalogue, the coverage and the generated tables of docs/plan/roadmap/
```

`bhb check` prints one line for each problem, in the form that editors read:

```text
content/C1-cell-biology/02-why-cells-are-small/03-diffusion.md:41:17: R002 fault: @eq:difusion-time names no label
```

The exit code is 0 when there is no fault, 1 when a check or a build fails, and 2 for a wrong command line. `--format github` writes annotations for GitHub Actions.

The version in the file names comes from `git describe --tags` in the handbook, or 0.0.0 when it has no tag. The title page, the cover and the PDF metadata carry the series title "Biology 3.0" and the author Duc-Tam Nguyen from `content/series.yaml`.

## What `bhb build` does

The build reads the whole series twice. The first pass collects every label of every volume, so that a reference from A2 to a theorem of A1 prints as "A1, Theorem 4.2". The second pass writes the Markdown of the volume: the chapters with their numbered blocks, the answers to the checks at the end of each chapter, the works cited, and then the appendices Solutions, Notation and Index. Pandoc and `filters/bhb.lua` turn it into LaTeX for `tex/biology.sty`, and Tectonic runs until the cross references are stable. The EPUB uses the same Markdown with `web/book.css`. `bhb build --draft` builds a quick PDF of each volume, for a look while you write: the same preamble and the same LaTeX, but no cover, title page, copyright page, contents or EPUB. `bhb build --volume C1 --draft --chapter 3` builds chapter 3 alone, with no appendices; a reference to another chapter prints as ??. Tectonic starts from the aux files of the last draft, so a second draft takes one or two passes. A draft goes into no store and no budget record.

A Go listing is a fence with the region of a file of `examples/`:

~~~md
```go file=examples/A1/mat/vec.go region=dot
// Dot returns the dot product u1*v1 + ... + un*vn.
...
```
~~~

Pandoc does not read such a fence as code, so bhb writes it as `{.go data-file="..." data-region="..."}`, and the PDF, the EPUB and the web reader all show a listing in colour with the name of its file over it in small grey type.

The look of a listing is in one place, `bhb/codestyle.py`. It gives each kind of token a colour of the book: keywords in the one blue (#1f4e8a, and #8db4e6 in the dark theme), comments in grey italic, strings in a dark grey, and the rest in the ink. No other file sets the colour of a token. From it bhb writes the pandoc theme for `--syntax-highlighting` (all three formats), the Tok macros of the PDF (`bhbcode.tex`, read by `tex/biology.sty`), and the CSS of the reader (`/read/code-<hash>.css`).

- PDF: DejaVu Sans Mono at 0.82 of the text, a little smaller than the text, with no frame and no tint. A line too long for the page breaks at a space, and the next line starts with a grey hook. A listing of at most 16 lines stays on one page (`LINES_KEPT`); a longer one can break across pages.
- EPUB: the system monospace font on a light tint. A long line wraps inside the page, with a hanging indent, so the code never runs off a phone screen.
- Web reader: the same colours, with the dark theme, on the code background of the site and with no border, at no less than 15 px. A long line scrolls inside the listing, never the page. The file name over a listing is a link to the file on GitHub, and the lines have no numbers or anchors, so a copy of the code is only the code.

A work of `refs/<key>.yaml` gives its fields as the docstring of `bhb/refs.py` lists them. `journal` (of an article) and `booktitle` (of a chapter in a book) are other names for `venue`, so the list of works cited prints them.

The figures are Python programs in `figs/<code>/`. Each one gives a TikZ picture or draws its own files, and the cache in `.cache/figs/` keeps a figure until its program, a helper that it imports, a file of `data/` or `sims/` that they read, or the style changes. A new helper `_*.py` changes only the figures that import it. `bhb figs` and `bhb build` draw `$BHB_FIG_JOBS` figures at once, else `$BHB_JOBS`, else as many as the cores. Set `BHB_FIG_JOBS=2` when many runs share one computer. `bhb figs --rehash` writes the current hash into the records of the pictures that still have the hash of bhb 0.2.16, which took all the helpers of the folder, or of bhb 0.1.6, which took no data files. A record of 0.1.6 is an F003 fault, because its picture can be from an older table: rehash it only when the data files did not change after the picture was drawn. `bhb check` gives one F003 warning for each volume that still has such a picture, because each run of `bhb figs` writes the record again and a writer of another volume finds it in the diff.

## What `bhb check` checks

Each problem has a code, a file and a line. A fault makes the check fail; a warning does not.

The list of the rules, with the code, the level and one line for each, is `bhb/rules.py`. `bhb rules` prints it as the tables of `docs/quality.md` of the handbook, `bhb rules --write docs/quality.md` writes the tables into that file, and `bhb rules --check docs/quality.md` exits with 1 when they differ; `bhb check` gives the warning S010 then. A test keeps the list and the codes of the checks the same.

`bhb roadmap check` checks the roadmap of the plan in `docs/plan/roadmap/` of the handbook. It does what the Python prototype there did, with the same output: `tools/catalogue.py check` (the codes, the prerequisites and their levels and years, cycles, redundant prerequisites, and the Math 3.0 codes against the `roadmap.yaml` of math3-handbook that `BHB_ROADMAP` names; the prototype reads `MATH3_ROADMAP`), `tools/catalogue.py coverage` (a graduate and a research volume for each PhySH discipline, from the `physh` fields of the shelf files) and `tools/regen.py --check` (`volumes.md` and each block between `<!-- gen:CMD -->` and `<!-- /gen -->` are what the catalogue gives). bhb reads the data of `tools/catalogue.py` and runs no code of the handbook. `bhb roadmap regen` writes the generated parts, and `bhb roadmap print CMD` prints one of them (`check`, `yaml`, `table`, `order`, `paths`, `graph`, `phases`, `coverage` or `volumes`). `--plan DIR` names another folder.

| Codes | What they check |
| --- | --- |
| S001 to S008, S011 to S015 | The folders, the YAML fields, the anatomy of a chapter (index with a figure and goals, sections, notes, summary, exercises), and the text rules. S006 is a `$` that pandoc does not read as inline math, so the page prints the dollar sign: an opening `$` must have no space after it, a closing `$` no space before it and no digit after it. Code, display math and `\$` are not checked. S007 is a curly quote in the braces of pandoc attributes, as `{.idx sub=“...”}`, which pandoc prints as text. S008 is a line of solutions.md outside its solution, hint and answer blocks, which the build drops. S011 is a bare `|` in the inline math of a row of a pipe table, as `$A|z|^2$`: pandoc and bhb read the math as one piece, but GitHub ends the cell at the bar; the message gives the fix with `\lvert`, `\rvert` and `\mid`. S012 is a character in math that KaTeX does not take in math mode with the strict settings of the site, as the µ of `\mathrm{µF}`, which stops the site build: write `\mu`, put words in `\text{...}` and a unit in `\qty{value}{unit}`; ° and the Greek letters are right. S013 is a command in math that KaTeX of the site or the LaTeX of the PDF does not know, as `\foo` or `\cancel`, which stops that build with "Undefined control sequence". The list of the commands that both know is `MATH_WORDS` in `bhb/md.py`; the macros of bhb (`\qty`, `\unit`, `\const`) and of the notation registry are right too, and the body of `\text{...}` and the arguments of `\qty`, `\unit` and `\const` are left alone. S013 is also a command in the text outside math that is no macro of bhb, as `\qtyrange{5.8}{6.6}{cm}`, which the page prints as it is: write a range as two quantities. S014 is double-encoded UTF-8: UTF-8 that an editor read as cp1252 or Latin-1 and wrote as UTF-8 again, so that "ô" becomes the two characters U+00C3 U+00B4. bhb finds a run of characters that are not ASCII whose bytes in cp1252 (or Latin-1) are UTF-8 of a Latin, Vietnamese, Greek or math character, and the hint gives the character to write. A lone U+00C3, the Vietnamese capital letter of ĐÃ, is right. The check of a language reads its prose and its figure sidecars, and the English check reads content/ and the other Markdown and YAML files (the registries, interactive/, docs/). S015 (a warning) is a chapter summary with fewer items than the chapter has sections: each list item and each paragraph before the first heading (`## Symbols`) is one item. Give each section at least one item, with its main result and its conditions |
| W001 to W006 | Dashes and the ellipsis character, words on the banned list (the handbook's `style/banned.yaml` with `entries:`, else the list of bhb), sentences of more than 35 words, too many passive sentences, informal words, and words banned only in one sense (a warning). A phrase that an entry allows is not a hit: each phrase of its `allow` list, and each phrase in quotes in its `context` with the word and more words (`'simply connected' in topology is allowed`), with a space or a hyphen between the words |
| W008 | A warning: a box title with a subscript outside `$...$` and backticks, as `(The group S_4)`. The PDF prints the underscore; the title wants `$S_4$`, or `` `le_of_lt` `` for a name of code |
| B001, B002 | The page budget of each chapter and volume: a warning at more than 10% over, a fault at more than 25% over in pages that come from a build (counted, or scaled from the last count) |
| C001 to C009 | The concepts: bold terms, their homes, `[[...]]` references, the order of the homes, prerequisites and Link sections, the symbols of the notation tables |
| I001 | With `--lang`: a translated file has the structure of its English file. The blocks, their kinds, labels and attributes, the headings with attributes, the display math and the code come in the same order, and each stretch of prose between them has the same cross references, citations and concept references. The front matter names its English file in `source` and has `source_hash`, `translator` and `reviewed_by`; a YAML file keeps every English key but `title`. A file below `i18n/<folder>/` that translates no English file is also a fault. When the translation is behind its English file (`source_hash` is not the hash of the English file now), a difference of the structure, of the references or of a kept key is a warning, so an English fix never breaks the check; a release leaves out a volume with such a file. A wrong `source` or a missing field stays a fault |
| I002 | With `--lang` (a warning): a bold term at a home is the term of the language in the concept registry (`term: vi:` in `concepts/<shelf>.yaml`), and a `[[id]]` with no text names a concept that has a term in the language |
| I003 | The strings of each language: each message parses and uses the values of the English message |
| I004, I005 | With `--lang`: a word of `i18n/<folder>/banned.yaml` (I004), and text that is not in Unicode NFC (I005) |
| I006 | With `--lang` (a warning): a label of a figure program with no entry in its file of labels `i18n/<folder>/figs/<code>/<name>.yaml`, or an entry for a label that the program does not have. The list is the work that is left for the translators of the figures. A picture of the language beside the program, `figs/<code>/<name>.<folder>.svg`, that is missing, or drawn from another version of its program or of its sidecar (the `sha256` and `sidecar` hashes of its record, never the file times), is an F003 fault |
| I007 | With `--lang`: a unit name that is not in the written form of the language, `bhb/i18n/<folder>/units.yaml`. In Vietnamese: culông, niutơn, héc, jun, oát, vôn, ôm, fara, vêbe, gam, ampe, kelvin, xentimét, and the prefixes kilô-, mili-, micrô-, nanô-, mega-, giga- and tera-, so "5 newton" and "kilocoulomb" are faults with the form to write (the rule of section 6 item 2 of docs/languages.md of the handbook). The check reads the prose, the values of the sidecars of the figures and the `vi:` lines of `interactive/*/figure.yaml`, outside math, code, `{attributes}`, commands and URLs. A word with a capital letter, as Hertz or Ohm, is a name and stays |
| I008 | With `--lang` (a warning): a number with a decimal point in the prose of a language whose decimal mark is a comma (section 6, item 3 of `docs/languages.md` of the handbook). In Vietnamese 1.176 is 1,176; `\qty{}` and `\const{}` get the comma from bhb. The check reads the prose outside math, code, {attributes}, commands, citations and URLs, and skips the numbers of parts and names of `bhb/i18n/<folder>/numbers.yaml` (Mục 12.3, Mục 12.2 đến 12.4, Toán 3.0) |
| R001 to R006 | Labels, references, citations, released labels, works cited nowhere, figures that come before the text refers to them, and the records of `refs/`. R006 is a fault for a record that is not YAML or whose `key` is not its file name, and a warning for a record with no title, year or authors, with no doi, url, isbn or publisher, or with a field that is not in the schema of `bhb/refs.py` (bhb does not print such a field) |
| R010 | A warning: an open reference, `@label` with no label yet, in a draft volume (a volume with `status: draft` in its `volume.yaml`; with no `status`, a volume whose `volume.yaml` lists a chapter folder that does not exist yet). Writers write chapters in parallel, so a later chapter can come before the earlier chapter that defines what it cites. The PDF, the EPUB and the web reader print the kind and the words of the label, as "Theorem (limit algebra)" for `@thm:limit-algebra`, with names of people as names: "Theorem (Bolzano-Weierstrass)" for `@thm:bolzano-weierstrass`. The names come from a list in `bhb/md.py` and from the words with a capital in the English terms of `concepts/`. In a complete volume the same reference is the fault R002, and a label that a release had and that is gone is the fault R003 |
| R011 | A warning: a kind word right before a reference, as `Problem @exr:x`, `Section @sec:x` or `Theorem @thm:x` (in Vietnamese `Bài tập @exr:x`, `Mục @sec:x`, `Định lý @thm:x`). The reference prints its kind word itself, so the page reads "Problem Problem 6.3". The plural (`Theorems @thm:a and @thm:b`) and a word in lower case count too. An equation prints only its number, so `Equation @eq:x` is correct |
| P001 | A dry run of the web reader, the step `bhb site pages` of a deploy, on the checked volumes: a figure with no picture that the reader can use, or an error of the reader, is a fault at the program of the figure or the `volume.yaml` of the volume. The check of English also runs the reader of each language of the site on its translated volumes. It needs pandoc (with no pandoc there is no dry run), and it runs again only for a volume whose Markdown, pictures or strings changed after its last dry run that passed (the keys are in `$BHB_WEB_DIR`, else `~/.cache/bhb/web`). `--no-web` or `BHB_NO_WEB=1` skips it |
| P002 | A blurb of the plan, the paragraph **Why read it.** of `docs/plan/roadmap/*.md` that the site shows on the shelf and the volume page: a `$` with no partner, a math part whose braces do not close, TeX outside `$...$`, or a dash, which the check of the site refuses |
| X001 | Each Go listing is a region of a file of `examples/`: the fence gives `file=` and `region=`, the file has the lines `// region <name>` and `// endregion`, and the listing is the same as the lines between them, apart from the indent of the whole listing. The fault gives the first line that differs |
| L001 | In a volume with `lean_lib`, each definition, theorem, proposition, lemma and corollary has a tie in `lean/book.json` or `lean="none: <reason>"` with a reason, but not both. An entry with `deprecated: true` is no tie. A statement with neither is a warning, because the text does not wait for Lean: the Lean follower adds the tie later. An empty reason, or a tie and a reason, is a fault |
| L002 | Each entry of `book.json` whose volume is in the series names a label of that volume, of a matching kind: a definition takes a Lean definition, inductive type, structure, instance or `def ... : Prop`; a theorem, proposition, lemma or corollary takes a theorem or a `def ... : Prop`; an algorithm takes a definition or a theorem; an exercise takes an exercise or a solution. An entry whose label is not in the book is a warning, because Lean can be ahead of the text or a label can be renamed; a label of another volume or of a kind that does not match is a fault. Entries of other volumes and deprecated entries are not checked |
| L003 | At the elementary, middle, high and undergraduate levels, each tie is complete, has no `sorry` and uses only `propext`, `Classical.choice` and `Quot.sound`; a theorem, proposition, lemma or corollary has a proof, not only a `def ... : Prop` (a theorem with the same label, or one whose `proves` names it). The stubs of the library Exercises are exempt |
| L004 | At the graduate and research levels, a theorem, proposition, lemma or corollary whose tie is only a `def ... : Prop` (a warning) |
| L005 | `book.json` comes from the pin of `EDITION`: `commit` is `lean_commit` (the full hash, or a prefix of 7 or more characters), `toolchain` is `lean_toolchain` (`leanprover/lean4:v4.36.0`, `v4.36.0` and `4.36.0` are the same), and `mathlib.rev` is `mathlib_tag` (with or without `v`). A pin that is still `pending` gives one warning; `dirty: true` is a fault. A volume with `lean_lib` and no `book.json` is a fault |
| L006 | Each `::: lean` box names a label with a tie (a fault). While `lean/book.json` does not exist, a box with no tie is only a warning, so that the writers can put the boxes in before biology-lean exports the file. At each level but elementary, where the reader sees no Lean, a section (one file) that has tied formal statements has at least one box (one warning for the section, as `docs/writing.md`, section 6, has "at most one box for each section"). A box under each tie is also correct, and the number of boxes in a section is not checked. The appendix "How to read Lean" is not checked yet, because no volume has it |
| K001 to K006 | The science blocks of the content format, also with `--lang`: the evidence of a law names an `xp:` or a `lab:` that exists (a law with no evidence is a warning) (K001), an experiment cites its source (K002), a simulation has `main.go`, a `_test.go` and a `README.md` in `sims/<code>/<name>/` (K003), a misconception refers to the `sec:` or the `lab:` that settles it (K004), a state is in a research volume and has a date and its sources (K005), and the `interactive=` of a figure or a simulation names a moving figure of the registry, `site/figures/` of bhb or `interactive/` of the handbook (K006; a name that is not there yet is a warning until M1 is released, and the page shows the still picture) |
| K010 to K017 | The biology blocks of the content format, also with `--lang` and in all volumes: a principle has a scope (`scope="..."`), and its `evidence=` names an evidence block or a data lab that exists (no evidence is a warning) (K010); a mechanism has two or more numbered steps and one strip, and `PANELS = 4` in the program of the strip gives the same number (K011); evidence has the six parts in their order, a control or an observation with the reason, and a source (K012); the card of an organism names a species of `organisms.yaml` and a figure that exists (K013); a case cites its source, and on shelf H it says that it is not medical advice (K014); a field activity says how the reader leaves the place as it was (a warning) (K015); a tree has a Newick file, says how sure its branches are and cites its source (K016); a comparison has an empty first cell, two or more things and no empty cell (K017) |
| E002, E005, E006 | The problems (`::: exercise`, printed as "Problem", in Vietnamese "Bài tập"): S004 checks the level from 1 to 3, the kind (`estimation`, `derivation`, `computation`, `data` or `context`), `lean=` and `compute=` (true or false) and the form of `sim=`. A problem has at most one answer, one solution and one hint (E002). Each problem has an answer in `solutions.md` (`::: answer exr:...`); a problem of level 1 or 2 also has a solution, and a problem of level 3 a hint (E005). A problem with no answer is a warning while the writers add the answers, and a fault from bhb v0.2.0 on (`ANSWER_IS_FAULT` in `bhb/md.py`). The `sim=` of a problem names a simulation in `sims/<code>/<name>/` (E006) |
| F006 | A warning: a figure with no alt text. The alt text is `alt="..."` on the block, else the alt of its program (`@figure(..., alt=ALT)`, which `bhb figs` keeps in the record of the picture). In a translation the sidecar of the program, `i18n/<folder>/figs/<code>/<name>.yaml`, translates the alt of the program as it translates the labels; with no entry the figure keeps the English alt and gets the warning. The EPUB and the web page use the alt text. F006 becomes a fault when M1 is released (v0.5.0) |
| F007 | A fault: a figure block that prints the labels of its picture under 8.9 pt. The figure library draws each label at 9 pt or more and each tick number at 8 pt or more, and the PDF sets a picture that is wider than `width=` times the text block (5.35 in, 385.2 pt) at that width, so the text shrinks with it. The tick numbers shrink with the labels, so the labels fail first; a picture whose only text is tick numbers (its record says `"text": "ticks"`, which `bhb figs` writes from the TikZ of the picture) is held to 7.9 pt instead. The message gives the size as drawn and in print, and the hint the `width=` or the size of the figure that keeps 9 pt. A picture with no text is no fault. With `--lang` the check reads the blocks of the translation and the pictures of the language. The pictures of `figs/<code>/small-labels.yaml`, one line `<name>[.<folder>]: <sha256 of the record> <size in pt>` each, are allowed while the record of the picture has that hash, so an entry ends when the program changes and the figure is drawn again; bhb writes no entry. The English check warns on an entry that holds no more, with the line to remove |
| U001 to U008 | Units, quantities and constants, when the handbook has `quantities.yaml`: an entry of `quantities.yaml` (U001), a symbol of a formula that is in neither `quantities.yaml` nor `constants.yaml` (U002), two sides or two terms with different dimensions (U003), a function argument or an exponent that is not a pure number (U004), a `\qty{value}{unit}` or a `\unit{unit}` that does not parse (U005), an entry of `constants.yaml` (U006), a `\const{key}` that names no constant (U007), and a number typed by hand that is the value of a constant (U008), but 9.81 right after the symbol g, a local value of g. An integer of 3 or 4 significant digits, with no point, is the value of a constant only when the text gives it the unit of the constant, and its zeros at the end do not count: `6378 km` is R_E, but `100 kPa` and `6378 people` pass. The notation of the shelf (`notation/M.yaml` for M1) gives the meaning of a symbol, and `quantities.yaml` its dimension (a meaning local to the chapter first, then an entry of `quantities.yaml` whose home is the chapter, then a meaning of the shelf): a letter of the notation with an index, as a_0, is a value of the quantity of the letter, and the entries of another shelf count only when the shelf has none. A volume with `units: natural` has no units check. U001 to U008 and N001 to N003 are warnings while the writers convert the text, and faults from bhb v0.2.0 on (`UNITS_ARE_FAULTS` in `bhb/constants.py`), but U005 and U007 are faults now: bhb cannot write such a macro, and TeX stops on it. A unit takes the prefix macros of siunitx, as `\qty{20}{\micro T}`. The command `bhb check --summary` prints a table of them for each chapter. A symbol with a mark, as `\dot{m}`, `\bar{v}` or `v'`, has an entry of its own when `quantities.yaml` has one (`\dot m` is a mass rate), else it has the dimension of its letter. `\unit{unit}` is a unit with no number, as `$\unit{1/s}$` or `$\unit{N}/(\unit{m/s})$`: bhb writes it as the unit of `\qty`, in the PDF and on the site. |
| N001 to N005 | The computed examples and estimates, when the handbook has `quantities.yaml`: a printed result that bhb cannot compute from the inputs of its block (N001), a result of an example that is not the computed one at its printed precision (N002), and a result of an estimate that is not within a factor of 3 of the computed one (N003). A printed value with = of a symbol that the block computed, in the unit of its last printed value, that is not that value, is a new value of the symbol from there: bhb gives the warning N004 with both values, at all times, so that a wrong restatement still shows. Mark a true new value with `<!-- bhb:allow N004 reason -->`. A printed result that is the computed one, from the values in full precision, but that a side of the same relation with only numbers does not give, as $x = v t = 19.8 \times 7.00 = \qty{138.7}{m}$ after $v = \qty{19.8}{m/s}$ (19.809), gives the warning N005: the step before printed a value rounded and the result used it unrounded, so a reader who does the arithmetic of the page gets 138.6. Print the value with more digits. In the solutions (`solutions.md`), the lab sections (`*-lab.md`) and the lab blocks, outside the example and estimate blocks, N005 reads each relation whose side holds only numbers and whose next side, after `=` or `\approx`, is a printed value: $6653 - 6378 = \qty{274}{km}$ gives 275 km. A side after `\approx` and a value before % or "percent" are not read. The symbol g with no input in the block is the constant g of `constants.yaml`. |
| H001 to H003 | The safety of the labs (section 41.6 of `docs/plan/41-experiments.md` of the handbook), also with `--lang`: a home lab and a field activity have a `::: safety` block with text (H001); in an elementary or a middle volume, an activity or a home lab that names heat, a sharp tool, small parts, or water and electricity has `adult=true` (H002); an activity or a home lab uses nothing of the never list: mains, high voltage, a laser above class 2, a strong acid or base, a flame beyond a candle, a pressure vessel, a radioactive source, the inside of a smoke detector or a microwave oven, an opened or shorted lithium cell, the Sun through optics (H003). The words are in `bhb/i18n/<lang>/safety.yaml`, and a handbook adds its own in `safety/<lang>.yaml`; the text of a safety block may name the hazards |
| T001 to T005 | The species: an entry of `organisms.yaml` (T001), its number against the pinned extract of the NCBI Taxonomy (T002), a species in the text that is not in the file, or a short form that fits two species (T003), a scientific name that is not in italics (T004), and a warning for an older name that a chapter uses before the name of the file (T005) |
| M001 to M005 | The genes, proteins and small molecules: an entry of `molecules.yaml` (M001), a gene symbol that is not in the style of its species (M002), an identifier of UniProt, HGNC or PubChem that is not in the pinned extract or disagrees with it (M003), a gene symbol in the text that is not in the file or has other capital letters there (M004), and a protein or a small molecule in italics (M005) |
| Q001 to Q003 | The measured numbers: an entry of `numbers.yaml` (Q001), an entry with no source, or with a source or a species that does not exist (Q002), and a `\num{}` that names no entry or asks for something that the entry does not have (Q003) |

Each PDF build counts the pages of each chapter from the table of contents and keeps them, with a hash of the source of the chapter, in `.cache/pages/<code>.json` of the handbook and in a store that all the clones on the computer share: `$BHB_PAGES_DIR`, else `$XDG_CACHE_HOME/bhb/pages`, else `~/.cache/bhb/pages`. So a new clone, a new worktree and the clone of `bhb publish` know the pages of the last build. `bhb check` takes the pages of a chapter in this order, and its message says which one it took:

1. "counted in the last build": a build of the same source of the chapter.
2. "scaled from the N pages of its last build by its words": the chapter changed after its last build, so the count of that build times the words of the chapter now, divided by its words at that build.
3. "estimated from the words": no build of the chapter on this computer. The words, the displays and the figures, divided by the words of a page that the builds measured (500 before any build). An estimate can be wrong by a third, so it gives only a warning; build the volume to count the pages.

1 and 2 give the fault at more than 25% over. Exactly 25% over (30 pages against 24) is a warning.

The writers plan the series before they write it. A volume of `series.yaml` with no folder in `content/` is not started, and a chapter of `volume.yaml` with no folder is not written yet: neither is a problem, and the written chapters keep the numbers of their places in `volume.yaml`. The optional field `status` of `volume.yaml` is `draft` or `complete`; another value is the fault S003. A volume with `status: draft` is a draft even when each chapter of its list has a folder, and a volume with `status: complete` is complete. A volume with no `status` is a draft while `volume.yaml` lists a chapter with no folder. A draft gives an open reference as the warning R010 (see the table above). Set `status: draft` while the chapters are written, and remove it at the minor release of the volume.

### Concepts

Each concept is an entry in `concepts/<shelf>.yaml`:

```yaml
- id: linear-map
  term: {en: linear map}
  forms: {en: [linear maps]}
  home: A1/03-maps/01-linear-maps
  prerequisites: [vector-space]
  first_met: A1
```

The home section writes the term in bold once, as `**linear map**`. Every other place writes `[[linear-map]]`, or `[[linear-map|linear maps]]` for other words. The PDF prints the term with a link to its home, and at the first use in a chapter whose home is elsewhere, "A1 §3.1" in the margin. A reference before the home is a fault, unless it is marked forward: `[[linear-map>]]`. A concept of a volume that is not a prerequisite may appear only in a Link section, a heading with `{#sec:... link=A1}`.

The `prerequisites` of the concepts make a graph with no cycle (C005); `requires` is an older name for the same field. A home in a chapter or a section that is not written yet is a warning, and the check of its bold term waits for the section. A home in a volume that is not in `series.yaml`, or in a chapter that `volume.yaml` does not list, is a fault, and so is a written home section without the bold term.

### Notation

`notation/registry.yaml` lists each symbol with its LaTeX, its macro, its meaning, the volume that introduces it and the concept it belongs to: a list, or a map whose `symbols:` holds the list. The macros are written out in the mathematics of the PDF and the EPUB. In the LaTeX, a dot stands for each argument, as `\operatorname{rank} .` or `\mathbf{.}`; a table finds such an entry with any argument. A macro that is a command of LaTeX itself, as `\le`, or the way the text writes the symbol, as `\{ \}`, only names the symbol and is not replaced. The table of symbols in the summary of a chapter must agree with the registry, and a meaning that differs in one chapter needs a `local` entry for that scope.

### Organisms, molecules and measured numbers

Three files at the root of the handbook hold the species, the molecules and the measured numbers of the series. The docstrings of `bhb/organisms.py`, `bhb/molecules.py` and `bhb/numbers.py` give each field.

```yaml
# organisms.yaml
- id: escherichia-coli
  name: Escherichia coli
  common: {en: colon bacterium, vi: vi khuẩn đường ruột}
  taxid: 562

# molecules.yaml
- id: p53
  kind: protein                # protein, gene or small molecule
  name: {en: cellular tumour antigen p53, vi: p53}
  gene: TP53
  organism: homo-sapiens
  uniprot: P04637
  hgnc: HGNC:11998
  hint: a protein that stops the cell cycle when DNA is damaged

# numbers.yaml
- id: ecoli-length
  value: 3.9
  low: 3.0
  high: 4.8
  unit: µm
  organism: escherichia-coli
  condition: {en: growing in LB medium, vi: đang lớn trong môi trường LB}
  method: light microscopy
  year: 2011
  source: volkmer2011          # a key of refs/
  grade: measured              # measured, estimated or rule of thumb
```

In the text a writer puts the name of a species in italics, `*Escherichia coli*` or `*E. coli*`. The first use in a chapter prints in full, and each later use prints short. On a page of the web the first use has the common name as its title, in the language of the page. A heading prints the name as it is written. A species that is not in `organisms.yaml` is a fault. bhb finds one by the form of the name: a short form such as `*X. laevis*`, a genus of the file with another word, or two words with Latin endings. A name with no such ending, as *Danio rerio*, passes when its genus is not in the file.

A gene symbol is in italics, and a protein or a small molecule is upright: the gene `*TP53*` makes p53. `molecules.yaml` keeps each symbol in the style of its species: *TP53* in people, *Trp53* in mice, *eve* in flies, *unc-22* in worms, *CDC28* in yeast, *FLC* in plants and *lacZ* in bacteria. An upright protein that is not in the file is not a fault, because bhb cannot tell it from another word.

`\num{ecoli-length}` prints the value with its unit, 3.9 µm, or the range when the entry has no value. `\num[range]{ecoli-length}` prints the range, 3.0 to 4.8 µm, and `\num[full]{ecoli-length}` prints both. The digits are those of the file, with the decimal mark of the language, so a Vietnamese page has 3,9 µm. The units are those of `\qty`, and the words cell, gene, nucleotide, generation and day, which print as words of the language. On a page of the web the number has its record as its title: the organism, the condition, the range, the method, the source and the grade. The source goes into the works cited of the chapter. In mathematics `\num{}` is the `\qty{}` of the value, so the checks of the units read it.

`bhb check` never uses the network. It compares the identifiers with the tables of `data/pins/`, which `bhb pins` writes from the NCBI Taxonomy (the copy that UniProt serves), UniProt, HGNC and PubChem. After a new entry with an identifier, run `bhb pins`, read the diff and commit it with the entry. `bhb pins --renew` fetches all the records again, for a new edition. The tables hold identifiers and public names, and no sequence.

### Allowances

A comment on the line before a problem allows it, with a reason:

```markdown
<!-- bhb:allow W003 the list of steps reads best as one sentence -->
```

A comment with no reason is a fault, and a comment that allows nothing is a warning. `bhb check --allowed` lists the allowances that were used.

`bhb check --lang` does not run the checks of the units (U), the computed examples (N) and Lean (L), because a translation keeps the mathematics of its English file. So a translated file can keep the comment of its English file for such a code. The comment is a warning only when the English file has no comment for the code.

## Languages

English is the source, and the other languages follow it file by file. `bhb/i18n/languages.yaml` lists them in order: English, then Vietnamese, Chinese (Simplified, `zh-CN`) and Japanese, which are planned. A handbook can replace the list with its own `i18n/languages.yaml`: a list, or a map whose `languages:` holds the list. Each language has a state: `source` for English, then `planned`, `active` or `released`. The handbook may also give `full_tag`, `terminology`, one `reviewer`, `url` and `order`, and a folder as `i18n/vi`.

Every fixed word of the PDF and the EPUB, such as "Theorem", "Contents" or "Solution to Problem 1.2", is a message in `bhb/i18n/en/strings.yaml`; the code and the LaTeX style hold none. A language gives its own messages in `bhb/i18n/<folder>/strings.yaml`, and a handbook can change them in `i18n/<folder>/strings.yaml`. A translated message must use the same values as the English one, or the check gives I003.

The translation of `content/<path>` is `i18n/<folder>/<path>`. Its front matter records the first 8 hexadecimal digits of the sha256 of the English file it comes from, and the reviewer:

```yaml
source_hash: 9c1f4e2a
reviewed_by: Duc-Tam Nguyen
```

`bhb i18n status` gives each file one of four states: missing (no file), draft (no reviewer yet), current (reviewed, and the hash is the hash of the English file now) or stale (reviewed, but the English file has changed since). A draft whose hash is not the hash of the English file now is "behind". With `--files` it lists each file that is not current, with the hash to record.

A full front matter of a translated file is:

```yaml
---
title: Chẵn và lẻ
source: content/Z0-even-and-odd/01-parity/01-even-and-odd.md
source_hash: 2fbb6f33
translator: <name>
reviewed_by: ""
---
```

`--lang vi` makes the book of a language. It is the English book, with its structure, labels, numbers, figures, references, concept graph and Lean ties, and the prose of each file comes from `i18n/vi/` when that file exists. A file with no translation stays English: the build puts the note "Chưa dịch" (not translated) before it, and in the PDF a mark in the margin. The copyright page says when a reviewer has not read the translation yet, and how many files stay English or follow an older English text. The files of a build are `<code>-<slug>-<version>-vi.pdf` and `.epub`; English keeps its names. The citations and the works cited use the words of the language: "Graham và cs. 1994", "Ấn bản thứ 2.", "Luận án tiến sĩ" (the messages `cite.*` of `strings.yaml`).

`bhb check --lang vi` checks only the translated files: I001 to I007 above, the text rules (dashes, the ellipsis character), the references of the converter (R002, and R010 in a draft volume), and the strings (I003). The checks of the English files are the business of `bhb check`.

`bhb check --lang vi` gives I001 for a translated file whose structure or references are not those of its English file. When the English file changed after the translation (its hash is not `source_hash`), the I001 is a warning, and the hint says so and gives the `git log -p` command that shows the change. The summary line counts the files that are behind English, by volume: `0 faults, 112 warnings, 3 allowed; 14 files behind English (S5 2, A1 12)`.

The Vietnamese PDF has no hyphenation. Its text font is Libertinus Serif, which has every Vietnamese letter; its bold italic has no Ơ, ơ, Ư and ư, so the Vietnamese build takes the semibold italic of Libertinus 7.051 from `tex/` for bold italic. The index sorts terms in the Vietnamese order of letters (a ă â b c d đ e ê ... o ô ơ ... u ư ...), then by tone. The EPUB has `xml:lang="vi"`.

### The labels of the figures

A figure program keeps its English labels. A translator puts the labels of a language in a file of labels beside the translated text: `i18n/vi/figs/S23/s23-unity-sum-zero.yaml` for `figs/S23/s23-unity-sum-zero.py`. The file maps each English label to its translation, one line for each label:

```yaml
# The labels of figs/S23/s23-unity-sum-zero.py in Vietnamese.
"(a) from $0$": "(a) từ $0$"
"(b) head to tail": "(b) nối đuôi"
```

`bhb figs --lang vi`, and `bhb figs` with no `--lang` for each active language that has a folder `i18n/<folder>/figs/`, draws each figure that has such a file again, with the translated labels, into `.cache/figs/<code>/<name>.vi.pdf` and `.vi.svg`, and writes `figs/<code>/<name>.vi.svg` (or `.vi.png`) beside the English picture, with the same record, for readers of the repository. A picture is drawn again only when its program, a helper that the program imports, or its file of labels changed, so a change of a helper reaches the pictures of the languages in the same run of `bhb figs`. Commit it with the file of labels. A label with no entry or with an empty entry stays English. The Vietnamese PDF, EPUB and web reader use the Vietnamese picture when there is one, and else the English picture. `bhb build --lang vi` and `bhb site sync` draw them first. The labels of a TikZ figure are the texts of its nodes, and the labels of a matplotlib figure are its texts, such as titles, axis labels and notes. Only a text with a word of two letters or more outside its math is a label, so numbers and formulas need no entry. A word in the text of a formula also makes a label: in `\text{...}` (and `\textrm`, `\textit`, `\textbf`, `\mbox`) any word, as in `$\text{saddle}$`, and in `\mathrm{...}` a word in small letters with a vowel, as in `$\log_{10}\,\mathrm{off}$`. Operator names (rank, rref, tr, det, span, Re, ...), units (km, cm, kg, ...) and `\operatorname{...}` are not words, and neither are names such as `\mathrm{Even}` or `\mathrm{hn}`. An entry of the file that is the exact text of a label is a label too, even a single letter such as the column head `h`, so the file can translate it. `bhb check --lang vi` lists with I006 each label that has no entry, so a translator can copy the list into the file.

## The test volume

`testdata/handbook/` is a handbook with one volume, Z0 "Even and Odd". Its two chapters are about the parity of whole numbers and the sums of odd numbers, and between them they use each block kind, each kind of note, each kind of reference, citations, index marks, concepts, the registries of concepts, symbols, organisms, molecules and measured numbers, two figure programs, a Lean box from `lean/book.json`, problems of each level with their kinds, answers, solutions and hints, and the front and back matter. Each chapter has its own figure because the opening of every chapter needs one.

`tests/test_z0.py` checks that the volume still uses each form, that `bhb check` finds no fault and no warning in it, and that it builds to a PDF. `scripts/ci.sh` checks and builds it too:

```sh
uv run bhb check --root testdata/handbook
uv run bhb build --root testdata/handbook --volume Z0     # testdata/handbook/build/Z0-even-and-odd-<version>.pdf
```

When the format gets a new form, add it to Z0 and to the list in `tests/test_z0.py`.

## Releases

`bhb release` publishes the PDF and the EPUB of each volume that has written chapters as a GitHub release of the handbook. Run it in a clean checkout of main of tamnd/biology-handbook, with `gh` logged in.

```sh
bhb release v0.1.0 --dry-run     # check, build into .cache/release/0.1.0/, write NOTES.md, publish nothing
bhb release v0.1.0               # the same, then gh release create (or upload --clobber when the release is on HEAD)
bhb release v0.1.1 --volume S11  # only some volumes
```

It refuses when `bhb check` gives a fault or a build fails; warnings, such as L001 for a statement with no tie yet, do not stop it. Two kinds of fault do not stop it, and the notes list them: a page budget (B001, B002), and in a patch release (`vX.Y.Z` with Z above 0) a chapter in progress (S002). It also refuses when the tag exists on another commit than HEAD, so the files of a release always come from the commit of its tag. It prints the faults of the check and the count of warnings. The files of the release have stable names without the version, `<code>-<slug>.pdf` and `<code>-<slug>.epub`, so that `https://github.com/tamnd/biology-handbook/releases/latest/download/S11-expressions-and-equations.pdf` always gives the newest file; the website links there. The notes list each volume as complete or as a draft with the count of written chapters, with its pages, figures and exercises, the commit of the handbook and the version of bhb. The command does not need GitHub Actions.

A real release (not `--dry-run`) needs a section for its version in `CHANGELOG.md` of the handbook, `## [0.1.3] - 2026-12-18` or `## v0.1.3`. The notes start with that section, then give the table of the volumes, the written chapters of each volume and the open issues with the label `doubt`.

With `--remote HOST` (or `$BHB_RELEASE_REMOTE`), the check and the builds run on that server and only `gh` runs on your computer, so the server needs no GitHub login. bhb copies itself to `~/biology/release/agent` on the server, clones the handbook to `~/biology/release/handbook` at the commit of the tag (or of `--ref`, main by default, when the tag does not exist yet), cleans the clone, and runs `bhb release --stage build` there. The file `~/biology/release/env.sh` on the server, when it exists, sets the PATH and the caches. Then bhb takes back the files to `--out` (by default `~/.cache/bhb/release/<version>/`), writes the notes and uploads them. The check and the builds on the server run with `nice -n 10`, so that the other work there goes first; `--nice N` gives another level, from -20 to 19.

The checks of a release run at the same time, each in its own process: English on the whole handbook, and each `active` or `released` language on the volumes of the release. Each result goes to the store of checks (`$BHB_CHECK_DIR`, else `$XDG_CACHE_HOME/bhb/check`), in `release/<commit>/`, by the commit of the handbook, the version of bhb with a hash of its files, the language and the volumes. A release of a commit that has its results there takes them and checks nothing again. `bhb release vX --stage check` runs only these checks and stores them; `scripts/prebuild.sh` of the handbook runs it after its builds, with the store of the release. A result is stored and read only when the checkout is clean (`git status --porcelain` gives nothing), and `BHB_NO_CHECK_CACHE=1` checks again in any case. The page budgets (B001, B002) of a stored result come from the page counts that the prebuild had.

```sh
bhb release v0.1.3 --remote server3 --volume all --dry-run   # build on server3, take back the files, publish nothing
bhb release v0.1.3 --remote server3 --volume all             # the same, then gh release create
```

A release also holds the translations. For each language whose state is `active` or `released`, it runs `bhb check --lang` and builds each volume that is whole in the language: every file is translated, no file is stale, no draft follows an older English text, and the check gives no fault in the files of the volume. A draft that no reviewer has read yet is allowed, and its copyright page says so. These files are `<code>-<slug>-vi.pdf` and `.epub`. The notes have a section for each language, with the state of each volume and the count of translated files.

## The website

The site https://biology.tamnd.com is built and deployed from here. Its static sources (the HTML, CSS, JavaScript, fonts and page layout in `shell/`, and `wrangler.jsonc`) are in [tamnd/biology](https://github.com/tamnd/biology); the tools that turn them into the deployed folder are in `site/` of this repository. Give the checkout of tamnd/biology with `--site`, or set `$BIOLOGY_SITE`, or run the command in that folder.

```sh
git clone https://github.com/tamnd/biology ../biology
bhb site gen --site ../biology            # write the computed figures and tables into the pages of shell/
bhb site build --site ../biology --check  # assemble ../biology/public/, render the math with KaTeX, check the pages
bhb site check --site ../biology          # check public/ as it is
bhb site deploy --site ../biology         # build, check, then npx -y wrangler@4 deploy
bhb site deploy --site ../biology --dry-run  # the same, but wrangler uploads nothing
```

The build needs Python 3, rsync, and Node with npm. It installs KaTeX from `site/package-lock.json` with `npm ci` into `$BHB_NODE_DIR` (default `~/.cache/bhb/node`), once for each version of the lock file. `tex.mjs` replaces each `<span class="tex">` and `<div class="tex-d">` of a page with the output of KaTeX, and keeps the punctuation after a formula on its line in a `<span class="nobr">`. `check_site.py` fails on a broken local link, a page without language, title or main landmark, an inline script or style, math that KaTeX did not render, a dash, a word of the banned list of `bhb check` on a page outside the reader (the handbook's `style/banned.yaml` with `--root` or `$BHB_ROOT`, else the list of bhb), a style or script link without the hash of its file, or a style attribute outside KaTeX (the covers and the spines take their colours from the classes `cloth-<code>` of `covers-<hash>.css`). After the math, `fingerprint.py` gives each link to a `.css` or `.js` file of the site the query `?v=<hash of the file>`, so that a browser never keeps an old style sheet; the pages of tamnd/biology need no hand-set `?v=`. `bhb site check` and `bhb site build --check` also check the Content-Security-Policy of `_headers` against what the pages load (`bhb/csp.py`).

The deploy needs `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`. When they are not in the environment, `site/deploy.sh` reads them from `$HOME/data/.env`, or from the file in `BIOLOGY_ENV`, and never prints them. Each script also runs without `bhb`, for example `bash site/build.sh --check ../biology`.

### The reader

`bhb site pages` turns the handbook into web pages under `site/read/` of the site checkout: a page for each chapter (or for each section, when the sections are long; `--split section|chapter` sets it), a page for each volume with its contents and the links to its PDF and EPUB (marked as a draft until all its chapters are written), and `/read/` with the list of volumes. Math goes to KaTeX at build time, figures are the SVG pictures of `bhb figs` with a link to their program, hints, solutions, answers and Lean code open in place, and each page has a link to its source. `site/read/volumes.json` lists the written chapters; `site/home.py` puts them on the home page between the markers `<!-- read:CODE -->` and `<!-- read:more -->`. The generated pages are not committed to tamnd/biology.

An SVG picture of at most 200 KB (`BHB_INLINE_FIG_MAX`, in bytes) goes into the page as an `<svg class="fig-img" role="img">`, not into a file of its own, because Cloudflare Workers Free deploys at most 20,000 static files. Each id in the picture, and each `url(#...)`, `href="#..."` and `xlink:href="#..."` that names one, gets the prefix `<name>--` (`<name>-2--` for the second copy on a page), so two pictures on a page never share an id. The picture has a `<title>` with the alt text of the figure, and `aria-labelledby` names it; a picture that has a title and a description of its own keeps them. A larger SVG picture, and each PNG picture, stays a file in `read/<code>/figs/`. The caption links the program of the figure on GitHub.

With `BHB_PACK=1`, the pages of a chapter go into one file. Before wrangler, `site/pack.py` puts the page of each chapter that has sections, and the pages of its sections, into `<chapter>/pack.txt`, and removes their `index.html` files: the site has one file for each such chapter, not one for each page. A pack is a first line `BHBPACK 1 <n>`, a JSON header of n bytes with the offset, the length and the SHA-256 of each page, and the pages one after the other. The same pages give the same bytes, so wrangler uploads only the packs of the chapters that changed. A chapter of one page stays a file. The URL of each page does not change. Cloudflare gives a URL that names a static file with no Worker code; the other URLs go to the Worker of the site (`site/worker.js`, which `build.sh` copies to `public/_worker.js`). The Worker reads the pack of the chapter and gives the page with the same bytes, the security headers of `_headers`, an ETag and a 304, the redirect of `/x` to `/x/`, and the 404 page for a URL with no page. Workers static assets do not serve a Range request (each one gives 200 and the whole file), so the Worker reads the pack from its start, into one buffer in few steps (the CPU time of a Worker goes up with each chunk that passes through JavaScript). Each page has `<meta name="bhb-pack">`, and `/read/nav.js` loads the pack of the chapter when the browser is idle (not with Save-Data or on 2G). A link to a page of the same chapter then shows that page from the pack, with no new request: the title, the description, the canonical and hreflang links, the breadcrumbs, the links to the other languages and the page itself change, and the back and forward buttons, the scroll and the `#` anchors work. Any other link, a page with a script of its own, and any fault load the page as usual. With no script the site works as before. The packs are off by default: each page is a static file, which runs no Worker code. On 2026-12-20 the packed pages used up the 100,000 Worker requests a day of Workers Free, and each of them gave 429 until the next day. So `pack.py` packs only with `BHB_PACK=1`, when `wrangler.jsonc` names a Worker (`main`) and its `not_found_handling` is `"none"` (with `"404-page"`, Cloudflare gives a page load with no file the 404 page and never runs the Worker). The code stays for a site near the limit of 20,000 static files. Before wrangler, `pack.py` stops a deploy (exit 1) where a page load would run the Worker: `wrangler.jsonc` with `run_worker_first`, or a `public/` with packed pages and no `BHB_PACK=1` or no Worker.

Each language of `i18n/languages.yaml` in the state `active` or `released` gets its own reader, at `/vi/read/` for Vietnamese, with the same paths as the English pages and `lang="vi"`. It has the volumes with at least one translated file. Each page has `hreflang` links to the same page in each language, with `x-default` for English, and a switcher in the masthead that names each language in its own words ("English", "Tiếng Việt"). The site never redirects by the language of the browser. A page of a draft that no reviewer has read has a note, and a file that is not translated yet is in English, in a `<div lang="en">`, after the note "Chưa dịch". The pages of a language split as the English pages do, so the paths are the same. `site/<folder>/read/volumes.json` gives the count of translated files of each volume, and `site/home.py` writes the volumes into the home page of the language, `shell/vi/index.html`; a chapter with no translation yet keeps its English title there, marked "(chưa dịch)". On a page that is not English, `tex.mjs` puts the text of `\text{...}` in the text font, since KaTeX has no Vietnamese letters. `--lang en` writes only the English reader. A figure of another language whose picture has the same bytes as the English one (a figure with no labels of that language, or with the same labels) is not copied: the page links the English file, `/read/<code>/figs/<name>.svg`, so the site has one copy of it.

```sh
bhb site sync --site ../biology                  # the handbook at main (in ~/.cache/bhb/handbook), its figures, the reader, build --check
bhb site sync --site ../biology --ref v0.1.0     # the same at a tag or a commit
bhb site pages --site ../biology --root ../biology-handbook --downloads no   # the reader of a local checkout only
bhb site deploy --site ../biology                # then deploy
```

## Publishing

One command on the coordinator's Mac publishes the handbook: it checks main, builds the books, makes a release when you ask for one, builds and deploys the site, and then checks the live site.

```sh
bhb publish --dry-run              # every step but the release and the deploy
bhb publish                        # deploy the site of handbook main
bhb publish --release patch        # also release the books as the next patch version (v0.1.3 gives v0.1.4)
bhb publish --release v0.2.0       # or as a version you name
bhb publish --release v0.1.9 --ref 3df8c4c --no-books   # the site of a release that exists, with no book built
bash site/publish.sh --dry-run     # the same from any folder, with the locked environment of a copy of this checkout
bash site/publish.sh --remote server1   # build on server1, then deploy and verify from here (see below)
```

The run never uses a working copy that a person or an agent edits. It fetches handbook main and tamnd/biology main into two clones of its own, with a forced checkout and a clean, so a figure that a build redrew never blocks the next run. Then it runs `bhb check` on that commit and stops with the list of faults. A page budget over its limit (B001, B002) is a fault of `bhb check` for a pull request, but it does not stop `bhb publish` or `bhb release`: the run gives it as a warning in the summary, lists it in the notes of the release, and ships. The other faults (references, labels, builds, a stale translation) stop the run. It builds the PDF and the EPUB of each volume with written chapters, in English and in each language of `i18n/languages.yaml` in the state `active` or `released` (`--lang en,vi` chooses the languages). A language other than English goes through the same `translations()` as `bhb release`: only the volumes that are whole in the language and have no fault of `bhb check --lang`, as `<code>-<slug>-<lang>.pdf` and `.epub`. The caches keep all that did not change (see "The caches of a release" below). Without `--release`, the version in the files is the next patch.

With `--release`, the run makes the GitHub release of tamnd/biology-handbook on the commit that it checked and built, with the code of `bhb release`. A tag that exists already on another commit stops the run. With `--no-books`, the release must exist on the commit of `--ref`: the run builds no book, and the files of the release on GitHub are the downloads of the site. Next it writes the reader, `version.json` and the site, and marks with the build id in `<meta name="biology-build">` only the pages that the check after the deploy fetches (the home page, `/read/` and two or three pages of the reader). The other pages keep the same bytes from run to run, so wrangler uploads only the files that changed. No page of the reader holds the commit or the date of the build: `/read/build.js` puts them in the footer from `/version.json`. A page of a volume links a `covers-<hash>.css` with the colour of that volume only, so a new volume in `series.yaml` changes the list of volumes and the home pages, and no other page. The checks of the site follow: links, anchors, the text rules, and the Content-Security-Policy of `shell/_headers` against each script, style sheet, image, font and connection of the pages. The check knows that the beacon of Cloudflare Web Analytics, which the edge injects, posts to cloudflareinsights.com. Then `site/pack.py` checks that no page load runs the Worker and, only with `BHB_PACK=1`, puts the pages of each chapter into one pack (see the reader above), and `npx wrangler@4 deploy` uploads the site, with `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` from the environment or from `$HOME/data/.env`. Each request for a page in a pack runs Worker code, which Workers Free allows 100,000 times a day (the day starts at 00:00 UTC); over that, those pages fail until the next day, and the static files still work. With `BHB_PACK=1`, before the pack, the run reads the requests of the Worker today from the GraphQL API of Cloudflare (`bhb publish --worker-requests` prints them). Over 50,000 (`BHB_WORKER_WARN`) it warns. Over 80,000 (`BHB_WORKER_MAX`) it deploys each page as a file of its own (`BHB_PACK=0`), which runs no Worker code. The check after the deploy also fetches the last page of a pack and compares its bytes and its Content-Security-Policy with the pack. It first takes out the beacon of Cloudflare Web Analytics, which the edge puts before `</body>` in some responses.

Last, the run fetches https://biology.tamnd.com/version.json until it gives the new build id (up to 90 seconds). It fetches the home page and some reader pages and checks that each gives 200 and carries that build id. It also checks that the CSP header that the server sends allows what the home page loads. After a release it checks that each file downloads from `releases/download/<tag>/` and from `releases/latest/download/`, 8 requests at a time.

Only one publish runs at a time. The lock is `~/.cache/bhb/publish/lock`; a run breaks a lock that is older than 2 hours, or whose process on this host has ended, and says so. The folder (`$BHB_PUBLISH_DIR`, else `$XDG_CACHE_HOME/bhb/publish`) also keeps the clones, a log for each run in `logs/`, `last.json` with the summary of the last run and `history.jsonl` with a line for each run. The log and the terminal show the same text, and each secret and each string that looks like a token is replaced by `[redacted]`.

#### The caches of a release

A release builds only what changed since the last run, so a patch release after some merges takes minutes. Each output has a key, a hash of all its inputs, and a run reuses an output whose key did not change:

- A figure: its program, the helper modules of its folder that it imports (and those that they import), the files of `figs/<code>/data/`, the shared style (`figlib`), and the renderer (the versions of tectonic and matplotlib). The cache is `.cache/figs/<code>/` of the clone of the handbook, and a store that all the clones on the computer share, `$BHB_FIG_DIR`, else `$XDG_CACHE_HOME/bhb/figs`: a new clone, or a clone that lost its `.cache/`, takes each figure that did not change from the store. The store keeps the alt text of each figure too, so a figure from the store runs no program. A program that reads a data file in another folder does not see a change of that file; `bhb figs --force` draws it again.
- A book (the PDF and the EPUB of a volume in a language) has two keys, in a store that all the clones and runs on the computer share: `$BHB_BOOK_DIR`, else `$XDG_CACHE_HOME/bhb/books` (`bhb/bookstore.py`). The input key is quick: the Markdown of the volume in its language, its figures, its title page, copyright page and metadata, `content/series.yaml`, `i18n/languages.yaml`, the strings of the handbook, and the modules of bhb that write a book. When the store knows it (`keys/<input key>`), the book comes at once, with no pandoc. When it does not (a new bhb, a new volume in `series.yaml`), the build writes the LaTeX and EPUB sources and hashes them for the output key: `body.tex`, `main.tex` and the cover without the version and the date, the style files, `epub.md` and its CSS, the figures (a PDF without its dates, its `/ID` and the record of `bhb figs`), `tex/`, `filters/`, the code that runs tectonic and pandoc, and their versions. Only a missing output key runs tectonic, so a new bhb whose books come out the same builds no book. A change of `tex/` builds every book. The version and the date are not in either key: a book that did not change is the book of the release that built it, with its version and date on the title page, under the file name of the new release. `<store>/aux/<code>/` (`<store>/aux/<code>-<lang>/` in a translation) keeps the aux, toc and bookmark files of the last good build of each volume; tectonic starts from them and still runs until they are stable, so a small change takes one or two passes in place of three. Each build of a PDF uses them, also with `--no-cache` and `--formats tex,pdf`.
- The HTML of a volume for the web reader: its Markdown, the filter, the code style and the version of pandoc. Both the dry run of `bhb check` (P001) and the site use this store, `$BHB_PANDOC_DIR`, else `$XDG_CACHE_HOME/bhb/pandoc`. The dry run of a volume that passed keeps its key in `$BHB_WEB_DIR`, else `$XDG_CACHE_HOME/bhb/web`; that key has the modules of bhb that shape the pages, and paths relative to the clone, so all the clones and copies on a computer share it.
- The LaTeX of each part of a volume for the PDF (a chapter, or a file of the front or back matter): its Markdown, the filter, the code style and the version of pandoc, in `latex/` of the same store. A build runs pandoc on the parts at once, `$BHB_PANDOC_JOBS` at a time, else `$BHB_JOBS`, else as many as the cores, and joins the parts to the same bytes that one run on the whole volume gives. So a build after a change of one chapter runs pandoc on that chapter only. A volume with a reference link or a note defined apart from its use, an example list (`(@)`), or a link that names a heading by its text only (`[Forces]`) stays one part.
- The result of `bhb check`: the files of the handbook (those that git tracks or would track), all of bhb, the version of pandoc, the page counts of the budgets and the names of the drawn pictures. A check with the same key gives the diagnostics of the last one at once, from `$BHB_CHECK_DIR`, else `$XDG_CACHE_HOME/bhb/check`. `BHB_NO_CHECK_CACHE=1` checks again.
- A page of the site after KaTeX (`site/tex.mjs`): the page as it comes in, the script and the version of KaTeX. The store is `$BHB_TEX_DIR`, else `$XDG_CACHE_HOME/bhb/tex`, gzipped. A page with a formula that KaTeX refuses is not kept.
- The checks of the site: `check_site.py --cache FILE` and `csp.check_tree(cache=FILE)` read again only the pages whose bytes changed, without the mark of the build and the hashes in the links, in `$BHB_SITE_CHECK_DIR`, else `$XDG_CACHE_HOME/bhb/sitecheck`. The links, the anchors and the hashes of the style sheets are checked on each run, over all pages. `bhb site build --check` and `bhb publish` run `gen.py`, `check_site.py` and the CSP check at the same time.

The caches are in the state folder of `bhb publish` (`~/.cache/bhb/publish`, and `<dir>/cache` and `<dir>/state` on a server), never in a temporary copy. A run touches each entry that it reuses. After a release that succeeded, the run removes the entries of the books, the figures, the HTML and the dry runs that neither this release nor the release before it used. The books also stay under a size cap, `$BHB_BOOK_CAP_MB` (default 3000 MB), least recently used first; a book that this run used always stays, and a failed run removes nothing. At the end of each run that is not a dry run, the computer that ships also removes `handbook/.cache/release/` (the books are copies of the books store, and a run that resumes a release takes them from GitHub), and after a deploy the site in `site/public/` and `site/site/` (the next fetch of the site clone removes it anyway). On macOS a figure that comes from the store, or goes into it, is a clone of the file (APFS), so the two copies share their blocks. The summary has a line of counts:

```
  cache     books: 3 rebuilt, 31 reused; figures: 12 drawn, 1460 reused; pages: 40 converted, 900 reused
```

| Exit code | Meaning |
| --- | --- |
| 0 | Done |
| 1 | A check or a build fails |
| 2 | A wrong command line |
| 3 | Another publish holds the lock |
| 4 | A fetch fails, or a tool or a secret is missing |
| 5 | The release fails |
| 6 | The deploy fails |
| 7 | The live site or a release file is not as built |

#### The hourly release

`site/hourly/` makes a patch release each hour on a Mac, with launchd:

```sh
bash site/hourly/install.sh       # copy hourly.sh to ~/.cache/bhb/publish/hourly/ and load com.biology.hourly-release
bash site/hourly/uninstall.sh     # unload it; the state and the logs stay
bash ~/.cache/bhb/publish/hourly/hourly.sh --force    # one run now, a new patch release even with no change
bash ~/.cache/bhb/publish/hourly/hourly.sh --dry-run  # say what a run would do, and do nothing
```

Each run takes a lock of its own (`hourly.lock`), so runs never overlap. A run is done only when it goes to the end: the release is published, the site is deployed and the verify step finds the new build in `/version.json`. Then `hourly.last` keeps the commit of main, the pin and the tag, and the next run on that same main writes `skip` and stops in a few seconds. When a release tag is on main but no run went to the end with it (the deploy or the verify failed), the next run makes no new tag: when the live `/version.json` already gives that commit and that tag it only records that, else it runs `site/publish.sh --release <tag> --no-books --ref <main>`, which builds the site of that release, deploys it and verifies it. Else it runs `site/publish.sh --release patch`. Both use the biology-agent that the EDITION of main pins (a clone in `hourly/agent`). With `BHB_HOURLY_REMOTE="server1"` (hosts with spaces between them) in `~/.cache/bhb/publish/hourly.env`, the build runs on the first host that answers and has 5 GB free, with `--remote`; the secrets stay on the Mac. The default is no remote, and server2, server3 and server4 do not belong in that list: their disks are too full for the stores (see below). A page budget over its limit ships as a warning. Any other fault stops the release; when that fault comes before the tag and is not one of `bhb check`, a run of the site alone follows and deploys if its own checks pass. Each run appends a line to `~/.cache/bhb/publish/status.tsv` (time, commit, version, books rebuilt/reused, minutes, result) and writes `logs/hourly-<time>.log`. A failed run opens the issue "Hourly release failing" in biology-handbook, or adds a comment to it, and the next run that goes to the end closes it. Cloudflare Workers Free deploys at most 20,000 static files in a version of the Worker. `bhb publish` counts the files of `public/` (`assets` in `history.jsonl`, and in the deploy line) and warns over 18,000 (`BHB_ASSET_WARN`). Over 19,500 (`BHB_ASSET_MAX`) it does not deploy: the step stops with the count and the limit, before wrangler. Over 18,000 (`BHB_HOURLY_ASSET_WARN`), the hourly run opens the issue "Site near the Cloudflare file limit", or adds a comment to it, and a run under that closes it. A run with nothing new also reads the requests of the Worker today: over `BHB_WORKER_MAX` with packs live, it deploys the site of the last release with `BHB_PACK=0`, and with no packs live, `BHB_PACK=1` and `BHB_WORKER_WARN` or fewer requests (the next day), it deploys it with packs again. `hourly.pack` keeps the choice of the last deploy. Before it builds, the run reads the free space of `/System/Volumes/Data` (`BHB_HOURLY_DISK`). With less than 6 GB (`BHB_HOURLY_MIN_FREE_GB`) it builds nothing, writes `skip: low disk` to `status.tsv` and opens the issue "Hourly release low disk", or adds a comment to it. The next run with enough space closes it. `tests/test_hourly.py` runs the script with stand-ins for git, gh, curl, uv and `publish.sh`.

`bhb site sync` and `bhb release` use the same functions for their steps: the fetch of `bhb/gitsync.py`, `faults()`, `build_files()` and `publish()` of `bhb/release.py`, and `sync()`, `check()` and `deploy()` of `bhb/website.py`.

### The build on a server

With `--remote HOST` (or `BHB_PUBLISH_REMOTE=HOST`), the heavy part of the run goes to HOST over ssh: the check, the PDF and the EPUB, the notes of a release, the site build and its checks. The Mac keeps the lock, the release, the deploy and the verify step. It needs only some megabytes of free disk.

```sh
bash site/publish.sh --remote server1 --dry-run
bash site/publish.sh --remote server1 --release patch
```

1. The Mac takes its lock and checks its own tools and secrets: ssh, rsync, npx, `gh auth status` for a release, and the Cloudflare secrets unless it is a dry run.
2. rsync copies the code of this bhb (no `.git`, `.venv`, tests or caches) to `<dir>/agent` on HOST. `<dir>` is `--remote-dir`, default `~/biology/publish/bhb`.
3. ssh runs `nice -n 10 uv run --locked bhb publish --stage build` there, with the state folder `<dir>/state` and the options of the run (`--release`, `--lang`, `--volume`, `--no-books`, `--ref`, `--site-ref`, `--repo`). It first reads `--remote-env` (default `~/biology/publish/env.sh`) when that file is there, so that PATH finds pandoc, tectonic and uv. The caches of bhb on HOST (`XDG_CACHE_HOME`) are in `<dir>/cache`. The build on HOST has its own lock, and it writes `<dir>/state/stage.json` with the commits, the build id, the tag and the paths of the files.
4. The Mac fetches tamnd/biology at the same commit into its state folder, and rsync copies only `public/` of HOST into it.
5. For a release, rsync copies the files of the release and NOTES.md to `<state>/assets` just before the upload with `gh`, because gh is not logged in on the servers. The Mac deletes them right after the upload, also when it fails.
6. The Mac deploys with `npx wrangler@4 deploy` and verifies the live site as above. Then it deletes `public/`.

No secret goes to HOST: the Cloudflare secrets and the gh login stay on the Mac, and the command line of the build on HOST has no secret. HOST keeps its clones and its build cache, so the next run builds only the volumes that changed. The exit codes are the same. An exit 1 to 4 of the build on HOST is the exit of the run, and when ssh fails (exit 255) the exit is 4.

The default is no `--remote`: the books build on the Mac. A measure on 2026-12-15, the same books and the same versions of tectonic and pandoc: one English book took 25 s of tectonic on the Mac (S1, 10 cores, a load of 15 to 20 from other work) and 111 s on server1 (4 cores, 5 GB, three books at a time). The 34 English books of a cold build took 25 min on server1 with `--jobs 3`, after 37 min to draw all the figures; the Mac built 30 of them one at a time in 35 min, and builds `--jobs 8` by default now. server1 has room for its caches (184 GB free), but it is slower for every book and has little memory for more than three at a time. A remote build pays off only when the Mac must stay free. server2, server3 and server4 have too little free disk for the stores of books and figures (about 400 MB for the English books and their figures, and more with each release, up to the cap): do not use them for `--remote`.

## Layout

| Path | What it holds |
| --- | --- |
| `bhb/` | The Python package `bhb` |
| `bhb/i18n/` | The list of languages, and for each language the fixed words of the outputs and the word lists of the prose checks |
| `tex/biology.sty` | The LaTeX style of the PDF |
| `filters/bhb.lua` | The pandoc filter from the Markdown of a volume to LaTeX and EPUB |
| `filters/site.lua` | The pandoc filter from the Markdown of a volume to the HTML of the web reader |
| `web/book.css` | The style of the EPUB |
| `bhb/publish.py`, `bhb/gitsync.py`, `bhb/csp.py`, `bhb/stamp.py` | `bhb publish`: the lock, the log, the clones, the check of the CSP, the build stamp and the checks after a deploy |
| `site/` | The tools of the website: `build.sh`, `deploy.sh`, `publish.sh` (`bhb publish` from any folder, run from a copy of the committed files so that a move of the checkout during a publish does not mix two versions), `gen.py` (the computed figures and tables of the pages of `shell/`), `home.py` (the written chapters on the home page), `tex.mjs` (KaTeX at build time), `fingerprint.py` (the hash of each style sheet and script in its links), `check_site.py`, and the package files of KaTeX |
| `tests/` | The tests, run with pytest |
| `testdata/handbook/` | The test volume Z0, a small handbook that uses each form of the format |
| `scripts/ci.sh` | The checks that CI runs: ruff, pytest, the text rules and the build of the test volume |
| `scripts/style.py` | The text rules on the Markdown and YAML files of this repository |
| `scripts/termcheck.py` | The bold terms of one translated chapter against the concept registry, with the forms of the language, as `bhb check` reads them (I002) |
| `.github/` | The workflow, Dependabot and the pull request template |

## License

The code is under the MIT license (see `LICENSE`).
