# Academic Homepage + CV Template (agent-friendly)

A maintenance kit for an academic homepage **and** a LaTeX CV that never drift apart, designed to be edited by AI coding agents (Claude Code, etc.) as easily as by hand.

**One source of truth**: structured YAML files in `_data/` hold your papers, talks, students, awards, grants, teaching, service, and background. One script (`sync.py`) regenerates:

- `index.md` — a single-page [Jekyll](https://jekyllrb.com/) website (Just-the-Docs theme, GitHub Pages ready)
- `cv/CV.tex` → `CV.pdf` — a LaTeX CV, compiled and copied to the repo root so the website always serves the current version

An `AGENTS.md` file teaches your coding agent the workflow, so maintenance becomes: *"add my new NeurIPS paper, it got an oral"* → the agent edits `_data/publications.yml`, runs `python sync.py`, and both the website and the CV PDF are updated. (`CLAUDE.md` points at it, so Claude Code picks it up too.)

It also tells the agent what to do when YAML *isn't* enough: hand-written CV sections go outside the `SYNC` markers, and extending `sync.py` itself — new field, new section, new person role — is a documented, expected move rather than off-limits.

## How it works

```
                                                    ┌─ you run this locally ─┐
_data/*.yml   ──►  python sync.py  ──►  index.md   (between <!-- SYNC:X:BEGIN/END --> markers)
                                   ──►  cv/CV.tex  (between % SYNC:X:BEGIN/END markers)
                                   ──►  CV.pdf     (pdflatex, copied to repo root)
                                                    └────────────────────────┘
                                                                 │
                                                            git push
                                                                 ▼
                                                    ┌─ GitHub runs this ─────┐
                                        index.md ──►  jekyll build  ──►  live site
                                                    └────────────────────────┘
```

Everything between `SYNC` markers is generated — never edit it by hand. Everything *outside* the markers (your bio, section headers, custom LaTeX sections) is yours and is left untouched.

The split matters: `sync.py` runs **on your machine** and its output (`index.md`, `cv/CV.tex`, `CV.pdf`) is committed to the repo. Turning `index.md` into HTML happens **on GitHub's servers**, so the generated Markdown must be committed — GitHub never runs `sync.py` for you.

## Quick start

Requirements: Python 3.10+ with `pyyaml`, and a TeX distribution with `pdflatex`.
Ruby is **not** required — see [Deploying](#deploying).

```bash
pip install pyyaml
python sync.py               # regenerate website + CV, compile PDF
python sync.py --no-compile  # skip the PDF compilation
```

The repo ships with a deliberately absurd placeholder persona — **Bokdol Lee**, a Maltese with three PhDs who researches the golden ratio of food, exercise, and sleep — whose data exercises **every supported field at least once**. Browse `_data/` to see what's available, then replace it with your own. (The persona is silly on purpose: nobody, human or agent, will mistake it for your real CV and start appending to it.)

## Data files

| File | Contents |
|------|----------|
| `_data/publications.yml` | All papers. `type` (preprint/conference/workshop/journal/abstract), `selected`, `award`, `award_type` (oral/spotlight), `cv_label`, `links`, ... |
| `_data/tech_reports.yml` | Non-publication artifacts (blog-style reports, benchmark writeups) |
| `_data/talks.yml` | Talks, grouped by `topic` in the CV; `selected`, `video`, `links` |
| `_data/people.yml` | Lab members & alumni: postdocs, PhD/MS/undergrad students, visitors (and pets) |
| `_data/awards.yml` | Awards; `selected` for the website's collapsed list, `cv_only` to hide from the web |
| `_data/grants.yml` | Grants with amounts (CV only; total is computed) |
| `_data/teaching.yml` | Courses, grouped by institution; enrollment/evaluations go to the CV only |
| `_data/service.yml` | Reviewing, editing, program committees, advisory roles, memberships |
| `_data/background.yml` | Education, academic appointments, work experience |

Each file starts with a comment documenting its schema.

## Make it yours

1. `_config.yml` — site title, description, `url`, and `baseurl` (see below)
2. `index.md` — the hero header (name, photo, bio, links) above the first `SYNC` marker
3. `cv/CV.tex` — name, email, links in the preamble; any hand-written sections
4. `sync.py` — the configuration block at the top: `PI_NAME` (bolded in CV author lists), `HIRING_NOTE`, talk topic names, year cutoffs
5. `_data/*.yml` — replace the placeholder data with your own
6. `assets/images/profile.png` and `assets/images/members/*` — replace the placeholder images with real photos
7. Run `python sync.py` and commit

## Deploying

Push to a GitHub repository and enable Pages (Settings → Pages → deploy from your
branch). **GitHub builds the Jekyll site for you** — you do not need Ruby or Jekyll
installed to publish. Build errors show up in the repo's Actions tab and GitHub
emails you. The Just-the-Docs theme is vendored directly here
(`_includes`/`_layouts`/`_sass`) and customized into a single-page layout, so there
is no theme gem or `remote_theme` to configure, and the only plugin used
(`jekyll-seo-tag`) is on the GitHub Pages allowlist.

### Set `baseurl` correctly

This is the one setting that silently breaks things if you get it wrong:

| Where the site lives | `baseurl` |
|---|---|
| `you.github.io` (repo named `you.github.io`) | `""` |
| `you.github.io/my-site` (any other repo name) | `"/my-site"` |

Assets are referenced through Jekyll's `relative_url` filter, so setting `baseurl`
is all that's needed — but if you leave it empty on a project site, the stylesheets,
icon fonts, and photos will 404 while the page itself loads fine.

Local preview is optional: `bundle install && bundle exec jekyll serve`.

### Website features

- **Show all / Show selected** toggles for publications, talks, and awards
- Award badges, per-paper links (arXiv, GitHub, summaries, datasets)
- Lab member list with photo icons, co-advising links, and alumni placements
- Single-page layout with the theme's sidebar hidden

### CV features

- Margin labels per paper (e.g., `NeurIPS'25`) with oral/spotlight callouts
- An `extended` boolean in `cv/CV.tex` toggles extra sections (media coverage, detailed grants)
- Grant totals computed automatically
- Hand-written LaTeX sections coexist with generated ones

## Credits

Template and sync tooling written by **Kangwook Lee**.

Built on:

- Website theme: [Just the Docs](https://github.com/just-the-docs/just-the-docs) (MIT)
- CV class: [`resume.cls` by Trey Hunner](https://github.com/treyhunner/resume) (MIT), as reworked into the "Medium Length Professional CV" template by [LaTeXTemplates.com](http://www.latextemplates.com)
- Icons: [Font Awesome](https://fontawesome.com/) 4.7, [Academicons](https://jpswalsh.github.io/academicons/) 1.9.1

## License

**MIT** — the whole template, including the CV. © 2026 Kangwook Lee, with the
vendored theme © Patrick Marsceill and the CV class © Trey Hunner, all under the
same MIT terms. Use it commercially, fork it, relicense your own additions.

The only pieces with separate terms are the bundled icon fonts (SIL OFL 1.1).
Your own site content — papers, talks, bio, photos — is yours and is not covered
by this license at all. See [LICENSE.txt](LICENSE.txt).
