#!/usr/bin/env python3
"""Sync CV and website from YAML data files.

The YAML files in _data/ are the single source of truth. This script
regenerates the sections between SYNC markers in index.md (website) and
cv/CV.tex (LaTeX CV), then compiles the CV to PDF.

Usage: python sync.py [--no-compile]

Copyright (c) 2026 Kangwook Lee. Released under the MIT license; see LICENSE.txt.
"""

import sys
import subprocess
import shutil
import yaml
from pathlib import Path
from collections import defaultdict

# ============================================================
#  Configuration — edit these for your own site
# ============================================================

PI_NAME = "Bokdol Lee"        # Bolded in CV author lists
DATA_DIR = Path("_data")
INDEX_MD = Path("index.md")
CV_TEX = Path("cv/CV.tex")
CV_PDF_SRC = Path("cv/CV.pdf")
CV_PDF_DST = Path("CV.pdf")   # Served by the website

# Note shown at the top of the website's people section ('' to disable)
HIRING_NOTE = "I am always looking for motivated students, postdocs, and collaborators with opposable thumbs — feel free to reach out."

# Publications/talks older than these years are collapsed into an
# "N and earlier" bucket on the website
PUB_OLD_YEAR_CUTOFF = 2017
TALK_OLD_YEAR_CUTOFF = 2016

# CV talk subsections, in order. Each talk's `topic` field must be a key here.
TALK_TOPICS = {
    'purpose_of_life': 'The Purpose of Life',
    'golden_ratio': 'The Golden Ratio of Food, Exercise, and Sleep',
    'biomechanics': 'Biomechanics of Running and Jumping',
    'other': 'Others',
}

# award_type values the CV knows how to stack under a paper's margin label.
CV_AWARD_TYPES = ('oral', 'long oral', 'spotlight')


def load_data(name):
    with open(DATA_DIR / f"{name}.yml") as f:
        return yaml.safe_load(f)


# ============================================================
#  Website generators
# ============================================================

def _web_pub_line(p):
    """Format a single publication for the website."""
    # Title with optional link
    if p.get('url'):
        title = f"[{p['title']}]({p['url']})"
    else:
        title = p['title']

    # Authors
    authors = p.get('authors', '')

    # Venue
    venue = p.get('venue', '')

    # Award badge
    award_str = ''
    if p.get('award_type'):
        award_str = f' <span class="label-award">({p["award_type"]})</span>'
    if p.get('award'):
        award_str = f' <span class="label-award">{p["award"]}</span>'

    # Extra links
    links_str = ''
    if p.get('links'):
        parts = []
        for key, val in p['links'].items():
            if val:
                label = key.capitalize()
                if key == 'github':
                    label = 'Github'
                elif key == 'huggingface':
                    label = 'HuggingFace'
                parts.append(f'[{label}]({val})')
        if parts:
            links_str = ' | ' + ' | '.join(parts)

    return f"- {title}\\\\\n{authors}\\\\\n{venue}{award_str}{links_str}"


_MONTH_ORDER = {
    'Jan.': 1, 'Feb.': 2, 'Mar.': 3, 'Apr.': 4, 'May': 5, 'June': 6,
    'July': 7, 'Aug.': 8, 'Sep.': 9, 'Oct.': 10, 'Nov.': 11, 'Dec.': 12,
    'January': 1, 'February': 2, 'March': 3, 'April': 4, 'Jun.': 6,
    'Jul.': 7, 'August': 8, 'Sept.': 9, 'September': 9, 'October': 10,
    'November': 11, 'December': 12,
}


def _sort_by_date_desc(items):
    """Sort items by year (desc), then month (desc)."""
    return sorted(items, key=lambda x: (-x.get('year', 0), -_MONTH_ORDER.get(x.get('month', ''), 0)))


def gen_web_tech_reports(reports):
    """Generate markdown for tech reports section."""
    lines = []
    for r in _sort_by_date_desc(reports):
        if r.get('url'):
            title = f"[{r['title']}]({r['url']})"
        else:
            title = r['title']
        authors = r.get('authors', '')
        year = r.get('year', '')

        links_str = ''
        if r.get('links'):
            parts = []
            for key, val in r['links'].items():
                if val:
                    label = {'summary': 'Summary', 'github': 'Github', 'huggingface': 'HuggingFace'}.get(key, key.capitalize())
                    parts.append(f'[{label}]({val})')
            if parts:
                links_str = ' | ' + ' | '.join(parts)

        month = r.get('month', '')
        date_str = f"{month} {year}".strip() if month else str(year)
        lines.append(f"- {title}\\\\\n{authors}\\\\\n{date_str}{links_str}")
    return '\n'.join(lines)


def gen_web_publications(pubs):
    """Generate markdown for publications section (selected + full by year)."""
    lines = []

    # --- Selected publications ---
    lines.append('<div id="pub-selected" markdown="1">')
    lines.append('')
    lines.append('### Selected Publications')
    lines.append('')

    selected = _sort_by_date_desc([p for p in pubs if p.get('selected')])
    for p in selected:
        lines.append(_web_pub_line(p))

    lines.append('')
    lines.append('')
    lines.append('</div>')
    lines.append('')
    lines.append('<div id="pub-full" style="display: none;" markdown="1">')
    lines.append('')

    # --- Full publications by section ---
    # First: Preprints
    preprints = [p for p in pubs if p.get('type') == 'preprint']
    if preprints:
        lines.append('### Preprints')
        lines.append('')
        for p in preprints:
            lines.append(_web_pub_line(p))

    # Then: by year
    non_preprints = _sort_by_date_desc([p for p in pubs if p.get('type') != 'preprint'])
    by_year = defaultdict(list)
    for p in non_preprints:
        y = p.get('year', 0)
        by_year[y].append(p)

    # Sort years descending
    for year in sorted(by_year.keys(), reverse=True):
        if year <= PUB_OLD_YEAR_CUTOFF:
            # Collect all old pubs into one bucket
            old_pubs = []
            for y in sorted(by_year.keys(), reverse=True):
                if y <= PUB_OLD_YEAR_CUTOFF:
                    old_pubs.extend(by_year[y])
            lines.append(f'\n### {PUB_OLD_YEAR_CUTOFF} and earlier')
            lines.append('')
            for p in old_pubs:
                lines.append(_web_pub_line(p))
            break
        else:
            lines.append(f'\n### {year}')
            lines.append('')
            for p in by_year[year]:
                lines.append(_web_pub_line(p))

    lines.append('')
    lines.append('')
    lines.append('</div>')

    return '\n'.join(lines)


def _web_talk_line(t, italic_title=False):
    """Format a single talk for the website."""
    month = t.get('month', '')
    year = t.get('year', '')
    venue = t.get('venue', '')
    title = t.get('title', '')
    link_parts = []
    if t.get('video'):
        link_parts.append(f'[(video)]({t["video"]})')
    if t.get('links'):
        for label, url in t['links'].items():
            link_parts.append(f'[({label})]({url})')
    link_str = (' ' + ' '.join(link_parts)) if link_parts else ''
    if title:
        title_str = f'*{title}*' if italic_title else title
        return f"- ({month} {year}) {venue}{link_str} — {title_str}"
    return f"- ({month} {year}) {venue}{link_str}"


def gen_web_talks(talks):
    """Generate markdown for talks section (selected + full by year)."""
    lines = []

    # --- Selected talks ---
    lines.append('<div id="talk-selected" markdown="1">')
    lines.append('')
    lines.append('### Selected Talks')
    lines.append('')

    selected = [t for t in talks if t.get('selected')]
    for t in selected:
        lines.append(_web_talk_line(t))

    lines.append('')
    lines.append('')
    lines.append('</div>')
    lines.append('')
    lines.append('<div id="talk-full" style="display: none;" markdown="1">')
    lines.append('')
    lines.append('### All Talks')
    lines.append('')

    # --- Full talks by year ---
    by_year = defaultdict(list)
    for t in talks:
        y = t.get('year', 0)
        by_year[y].append(t)

    for year in sorted(by_year.keys(), reverse=True):
        if year <= TALK_OLD_YEAR_CUTOFF:
            old_talks = []
            for y in sorted(by_year.keys(), reverse=True):
                if y <= TALK_OLD_YEAR_CUTOFF:
                    old_talks.extend(by_year[y])
            lines.append(f'#### {TALK_OLD_YEAR_CUTOFF} and earlier')
            for t in old_talks:
                lines.append(_web_talk_line(t, italic_title=True))
            lines.append('')
            lines.append('')
            break
        else:
            lines.append(f'#### {year}')
            for t in by_year[year]:
                lines.append(_web_talk_line(t, italic_title=True))
            lines.append('')
            lines.append('')

    lines.append('')
    lines.append('</div>')

    return '\n'.join(lines)


def gen_web_people(people):
    """Generate markdown for people list with icons."""
    lines = []

    if HIRING_NOTE:
        lines.append(HIRING_NOTE)
        lines.append('')

    for p in people:
        photo = p.get('photo', '')
        name = p.get('name', '')
        link = p.get('link')
        role = p.get('role', '')
        co_advised = p.get('co_advised')
        co_advised_link = p.get('co_advised_link')
        graduation_year = p.get('graduation_year')
        current_position = p.get('current_position')
        fellowship = p.get('fellowship')
        institution = p.get('institution')
        postdoc_years = p.get('postdoc_years')
        note = p.get('note')

        # Photo. relative_url keeps this correct when the site is served from a
        # subpath (a GitHub Pages project site sets baseurl to /<repo>).
        if photo:
            photo_url = "{{ '/assets/images/members/" + photo + "' | relative_url }}"
            img = f'<img src="{photo_url}" class="member-icon">'
        else:
            img = ''

        # Name with optional link
        if link:
            name_str = f'[{name}]({link})'
        else:
            name_str = name

        # Role description
        role_parts = []
        if graduation_year:
            # Alumni
            if role == 'phd':
                role_parts.append(f'PhD ({graduation_year})')
            elif role == 'ms':
                role_parts.append(f'MS ({graduation_year})')
            elif role == 'postdoc':
                if postdoc_years:
                    role_parts.append(f'postdoc ({postdoc_years})')
                else:
                    role_parts.append(f'postdoc')
            elif role == 'undergrad':
                if fellowship:
                    role_parts.append(f'undergraduate ({fellowship})')
                else:
                    role_parts.append(f'undergraduate')
            elif role == 'visiting':
                base = f'visiting researcher ({institution})' if institution else 'visiting researcher'
                role_parts.append(f'{base}, {graduation_year}')
        else:
            # Current member
            if role == 'postdoc':
                role_parts.append('postdoc')
            elif role == 'phd':
                role_parts.append('PhD student')
                if co_advised:
                    if co_advised_link:
                        # Handle multiple co-advisors
                        if ' and ' in co_advised:
                            advisors = co_advised.split(' and ')
                            links_parts = []
                            for advisor in advisors:
                                advisor = advisor.strip()
                                links_parts.append(f'[{advisor}]({co_advised_link})')
                            role_parts[-1] += f' (co-advised with {" and ".join(links_parts)})'
                        else:
                            role_parts[-1] += f' (co-advised with [{co_advised}]({co_advised_link}))'
                    else:
                        role_parts[-1] += f' (co-advised with {co_advised})'
            elif role == 'ms':
                role_parts.append('MS student')
            elif role == 'undergrad':
                if fellowship:
                    role_parts.append(f'undergraduate ({fellowship})')
                else:
                    role_parts.append('undergraduate')
            elif role == 'visiting':
                role_parts.append(f'visiting researcher ({institution})' if institution else 'visiting researcher')
            elif role == 'furry':
                role_parts.append(f'furry collaborator ({note})' if note else 'furry collaborator')

        role_str = ', '.join(role_parts)

        # Current position
        if current_position:
            role_str += f' => {current_position}'

        line = f"- {img} {name_str}, {role_str}"
        lines.append(line)

    return '\n'.join(lines)


def _web_award_line(a):
    """Format one award as a markdown bullet."""
    title = a.get('title', '')
    detail = a.get('detail', '')
    year = a.get('year', '')
    link = a.get('link')
    years_range = a.get('years_range')

    parts = [title]
    if detail:
        if link:
            parts = [f"{title}, [{detail}]({link})"]
        else:
            parts = [f"{title}, {detail}"]

    if years_range:
        parts.append(years_range)

    entry = ', '.join(parts)
    if year and not years_range:
        entry += f', {year}'

    # Add link if not already in detail
    if link and not detail:
        entry += f' [(link)]({link})'

    return f"- {entry}"


def gen_web_awards(awards, service):
    """Generate markdown for awards and service."""
    lines = []

    # Awards (selected + full, toggled like publications/talks)
    web_awards = [a for a in awards if not a.get('cv_only')]

    lines.append('<div class="section-header" markdown="1">')
    lines.append('')
    lines.append('### Awards and Honors')
    lines.append('')
    lines.append('<button id="award-toggle-btn" class="pub-toggle-btn" onclick="toggleAwards()">Show all</button>')
    lines.append('')
    lines.append('</div>')
    lines.append('')
    lines.append('<div id="award-selected" markdown="1">')
    lines.append('')
    for a in web_awards:
        if a.get('selected'):
            lines.append(_web_award_line(a))
    lines.append('')
    lines.append('</div>')
    lines.append('')
    lines.append('<div id="award-full" style="display: none;" markdown="1">')
    lines.append('')
    for a in web_awards:
        lines.append(_web_award_line(a))
    lines.append('')
    lines.append('</div>')
    lines.append('')

    # Service (selected only)
    lines.append('### Selected Services')

    # Conference Senior PC
    senior_pcs = [s for s in service if s.get('type') == 'senior_pc' and s.get('selected')]
    if senior_pcs:
        for s in senior_pcs:
            role = s.get('role', '')
            venue = s.get('venue', '')
            years = s.get('years', '')
            lines.append(f'- {role}, {venue} {years}')

    # Journal Editor
    editors = [s for s in service if s.get('type') == 'editor' and s.get('selected')]
    if editors:
        for s in editors:
            role = s.get('role', '')
            venue = s.get('venue', '')
            years = s.get('years', '')
            lines.append(f'- {role}, {venue}, {years}')

    # Advisory Roles
    advisories = [s for s in service if s.get('type') == 'advisory' and s.get('selected')]
    if advisories:
        for s in advisories:
            role = s.get('role', '')
            venue = s.get('venue', '')
            years = s.get('years', '')
            lines.append(f'- {role}, {venue}, {years}')

    return '\n'.join(lines)


def gen_web_teaching(teaching):
    """Generate markdown for teaching list, grouped by institution."""
    lines = []

    by_inst = {}
    for t in teaching:
        by_inst.setdefault(t.get('institution', 'Unknown'), []).append(t)

    for inst, courses in by_inst.items():
        lines.append(f'### At {inst}')

        for t in courses:
            course = t.get('course', '')
            semester = t.get('semester', '')
            link = t.get('link')
            role = t.get('role')
            award = t.get('award')

            if role:
                role_str = f"{role} ({award})" if award else role
                entry = f"- {role_str}, {course}, {semester}."
                if link:
                    entry += f" [webpage]({link})"
            elif link:
                entry = f"- [{course}]({link}), {semester}"
            else:
                entry = f"- {course}, {semester}."

            lines.append(entry)

        lines.append('')
        lines.append('')

    return '\n'.join(lines)


def gen_web_background(bg):
    """Generate markdown for background section."""
    lines = []

    lines.append('### Academic Appointments')
    for a in bg.get('appointments', []):
        entry = f"- {a['title']}, {a['institution']}, {a['years']}"
        if a.get('mentor'):
            entry += f"<br>Mentor: {a['mentor']}"
        lines.append(entry)

    lines.append('')
    lines.append('')
    lines.append('### Education')
    for e in bg.get('education', []):
        field = f" ({e['field']})" if e.get('field') else ''
        entry = f"- {e['degree']}, {e['institution']}, {e['years']}{field}"
        if e.get('advisor'):
            entry += f"<br>Advisor: {e['advisor']}"
        if e.get('note'):
            entry += f"<br>{e['note']}"
        lines.append(entry)

    lines.append('')
    lines.append('')
    lines.append('### Work Experience')
    for w in bg.get('work', []):
        lines.append(f"- {w['title']}, {w['company']}, {w['years']}")

    return '\n'.join(lines)


# ============================================================
#  CV generators
# ============================================================

def _tex_escape(s):
    """Escape special LaTeX characters in a string."""
    if not s:
        return s
    s = s.replace('&', '\\&')
    s = s.replace('#', '\\#')
    s = s.replace('_', '\\_')
    return s


def _authors_to_tex(authors_web, authors_tex=None):
    """Convert web authors to LaTeX format, bolding the PI's name."""
    if authors_tex:
        return authors_tex
    authors = authors_web or ''
    # Bold the PI's name
    authors = authors.replace(PI_NAME, '\\textbf{' + PI_NAME + '}')
    # Handle \* (asterisk footnote markers)
    authors = authors.replace('\\*', '$^\\star$')
    return authors


def _pub_links_tex(p):
    """Generate LaTeX link string from a publication's links dict."""
    links = p.get('links') or {}
    parts = []
    for key, val in links.items():
        if val:
            label = {'summary': 'Summary', 'github': 'Github', 'huggingface': 'HuggingFace', 'dataset': 'Dataset'}.get(key, key.capitalize())
            parts.append('\\href{' + val + '}{' + label + '}')
    if not parts:
        return ''
    return '\n~~[' + ' $\\cdot$ '.join(parts) + ']'


def gen_cv_tech_reports(reports):
    """Generate LaTeX for tech reports section."""
    lines = []
    for r in _sort_by_date_desc(reports):
        authors = _authors_to_tex(r.get('authors', ''), r.get('authors_tex'))
        title = r['title']
        year = r.get('year', '')
        month = r.get('month', '')
        date_str = f"{month} {year}".strip() if month else str(year)
        arxiv = r.get('arxiv', '')
        if arxiv:
            entry = f'\\item [\\href{{https://arxiv.org/abs/{arxiv}}}{{Arxiv}}] {authors}, ``{title}," {date_str}.'
        else:
            entry = f'\\item {authors}, ``{title}," {date_str}.'
        entry += _pub_links_tex(r)
        lines.append(entry)
    return '\n'.join(lines)


def gen_cv_publications(pubs):
    """Generate LaTeX for publications (by type: preprints, conference, workshop, journal, abstract)."""
    lines = []

    # --- Preprints ---
    preprints = [p for p in pubs if p.get('type') == 'preprint']
    if preprints:
        lines.append('\\begin{rSubsection}{Preprints}{}{}{}')
        for p in preprints:
            authors = _authors_to_tex(p.get('authors', ''), p.get('authors_tex'))
            title = p['title']
            year = p.get('year', '')
            arxiv = p.get('arxiv', '')
            if arxiv:
                entry = f'\\item [\\href{{https://arxiv.org/abs/{arxiv}}}{{Arxiv}}] {authors}, ``{title}," {year}.'
            else:
                entry = f'\\item {authors}, ``{title}," {year}.'
            entry += _pub_links_tex(p)
            lines.append(entry)
        lines.append('\\end{rSubsection}')
        lines.append('')

    # --- Conference papers ---
    conferences = [p for p in pubs if p.get('type') == 'conference']
    if conferences:
        lines.append('\\begin{rSubsection}{Peer-reviewed Conference Papers}{}{}{}')
        lines.append('\\setlength\\labelwidth{3in}')
        for p in sorted(conferences, key=lambda x: (-x.get('year', 0), -_MONTH_ORDER.get(x.get('month', ''), 0), x.get('title', ''))):
            authors = _authors_to_tex(p.get('authors', ''), p.get('authors_tex'))
            title = p['title']
            venue_full = (p.get('venue_full') or p.get('venue') or '').replace('&', '\\&')
            location = p.get('location', '')
            month = p.get('month', '')
            year = p.get('year', '')
            cv_label = p.get('cv_label', '')
            award_type = p.get('award_type')
            award = p.get('award')

            # Build label
            if award_type and award_type in CV_AWARD_TYPES:
                lbl = cv_label if cv_label else f"?'{str(year)[2:]}"
                label_tex = (
                    r"\smash{\raisebox{-0.35\height}{\begin{tabular}{@{}c@{}}"
                    + lbl
                    + r"\\[-2pt]\textcolor{blue}{\textbf{"
                    + award_type
                    + r"}}\end{tabular}}}"
                )
            else:
                label_tex = cv_label if cv_label else f"?'{str(year)[2:]}"

            # Build entry
            loc_str = f", {location}" if location else ""
            month_str = f", {month}" if month else ""
            entry = f'\\item [{label_tex}] {authors}, ``{title}," \\emph{{{venue_full}}}{loc_str}{month_str}, {year}.'

            # Add award
            if award and 'Paper Award' in award:
                entry += f'\n~~\\textbf{{$\\triangleright$ {award}}}'

            entry += _pub_links_tex(p)
            lines.append(entry)
        lines.append('\\end{rSubsection}')
        lines.append('')

    # --- Workshop papers ---
    workshops = [p for p in pubs if p.get('type') == 'workshop']
    if workshops:
        lines.append('\\begin{rSubsection}{Peer-reviewed Workshop Papers}{}{}{}')
        for p in sorted(workshops, key=lambda x: (-x.get('year', 0), x.get('title', ''))):
            authors = _authors_to_tex(p.get('authors', ''), p.get('authors_tex'))
            title = p['title']
            venue = (p.get('venue_full') or p.get('venue') or '').replace('&', '\\&')
            cv_label = p.get('cv_label', '')
            award_type = p.get('award_type')

            if award_type:
                label_tex = (
                    r"\smash{\raisebox{-0.35\height}{\begin{tabular}{@{}c@{}}"
                    + cv_label
                    + r"\\[-2pt]\textcolor{blue}{\textbf{"
                    + award_type
                    + r"}}\end{tabular}}}"
                )
            else:
                label_tex = cv_label if cv_label else ''

            if label_tex:
                entry = f'\\item [{label_tex}] {authors}, ``{title}," {venue}'
            else:
                entry = f'\\item {authors}, ``{title}," {venue}'
            entry += _pub_links_tex(p)
            lines.append(entry)
        lines.append('\\end{rSubsection}')
        lines.append('')

    # --- Journal papers ---
    journals = [p for p in pubs if p.get('type') == 'journal']
    if journals:
        lines.append('\\begin{rSubsection}{Peer-Reviewed Journal Papers}{}{}{}')
        lines.append('\\setlength\\labelwidth{3in}')
        for p in sorted(journals, key=lambda x: (-x.get('year', 0), x.get('title', ''))):
            authors = _authors_to_tex(p.get('authors', ''), p.get('authors_tex'))
            title = p['title']
            venue_full = (p.get('venue_full') or p.get('venue') or '').replace('&', '\\&')
            cv_label = p.get('cv_label', '')
            award = p.get('award')

            label_tex = cv_label if cv_label else ''
            if label_tex:
                entry = f'\\item [{label_tex}] {authors}, ``{title}," \\emph{{{venue_full}}}'
            else:
                entry = f'\\item {authors}, ``{title}," \\emph{{{venue_full}}}'

            if award:
                entry += f'\n~~\\textbf{{$\\triangleright$ {award}}}'

            entry += _pub_links_tex(p)
            lines.append(entry)
        lines.append('\\end{rSubsection}')

    # --- Abstracts ---
    abstracts = [p for p in pubs if p.get('type') == 'abstract']
    if abstracts:
        lines.append('')
        lines.append('\\begin{rSubsection}{Non Peer-reviewed Conference Abstracts}{}{}{}')
        lines.append('\\setlength\\labelwidth{3in}')
        for p in abstracts:
            authors = _authors_to_tex(p.get('authors', ''), p.get('authors_tex'))
            title = p['title']
            venue = p.get('venue_full', p.get('venue', ''))
            cv_label = p.get('cv_label', '')
            if cv_label:
                lines.append(f'\\item [{cv_label}] {authors}, ``{title}," \\emph{{{venue}}}')
            else:
                lines.append(f'\\item {authors}, ``{title}," \\emph{{{venue}}}')
        lines.append('\\end{rSubsection}')

    return '\n'.join(lines)


def gen_cv_talks(talks):
    """Generate LaTeX for talks (by topic)."""
    lines = []

    for topic, topic_name in TALK_TOPICS.items():
        topic_talks = [t for t in talks if t.get('topic') == topic]
        if not topic_talks:
            continue

        lines.append(f'\\begin{{rSubsection}}{{{topic_name}}}{{}}{{}}{{}}')
        for t in topic_talks:
            venue_tex = t.get('venue_tex', t.get('venue', '')).replace('&', '\\&')
            title = t.get('title')
            if title:
                lines.append(f'\\item {venue_tex}\\\\')
                lines.append(f'\\textit{{{title}}}')
            else:
                lines.append(f'\\item {venue_tex}')
        lines.append('\\end{rSubsection}')

    return '\n'.join(lines)


def gen_cv_grants(grants):
    """Generate LaTeX for grants."""
    lines = []
    lines.append('\\begin{rSubsection}{}{}{}{}')

    total = sum(g.get('amount_num', 0) for g in grants)
    lines.append(f'\\item [Total] \\textbf{{\\${total:,}}}')

    for g in grants:
        gid = g.get('id', '')
        name = g.get('name', '')
        title = g.get('title', name)
        amount = g.get('amount', '').replace('$', '\\$')
        lines.append(f'\\item [({gid})] {g.get("years", "")} {title}. Amount: {amount}')

    lines.append('\\end{rSubsection}')
    return '\n'.join(lines)


def gen_cv_teaching(teaching):
    """Generate LaTeX for teaching experience, grouped by institution."""
    lines = []

    by_inst = {}
    for t in teaching:
        by_inst.setdefault(t.get('institution', 'Unknown'), []).append(t)

    for inst, courses in by_inst.items():
        lines.append(f'\\begin{{rSubsection}}{{{_tex_escape(inst)}}}{{}}{{}}{{}}')
        for t in courses:
            course = t['course'].replace('&', '\\&')
            semester = t.get('semester', '')
            details = []
            if t.get('role'):
                details.append(f'-- {t["role"]}')
            if t.get('enrollment'):
                details.append('-- ${}$ students enrolled'.format(t['enrollment']))
            if t.get('evaluation'):
                details.append(f'-- Course evaluation: {t["evaluation"]}')
            if t.get('award'):
                details.append(f'-- \\textbf{{{t["award"]}}}')

            entry = f'\\item {course} ({semester})'
            if details:
                entry += '\\\\\n' + '\\\\\n'.join(details)
            lines.append(entry)
        lines.append('\\end{rSubsection}')

    return '\n'.join(lines)


def gen_cv_awards(awards):
    """Generate LaTeX for awards."""
    lines = []
    lines.append('\\begin{rSubsection}{}{}{}{}')

    for a in awards:
        title = _tex_escape(a.get('title', ''))
        detail = _tex_escape(a.get('detail', ''))
        year = a.get('year', '')
        years_range = a.get('years_range')

        entry = f'\\textbf{{{title}}}'
        if detail:
            entry += f', {detail}'
        if years_range:
            entry += f', {years_range}.'
        elif year:
            entry += f', {year}.'

        lines.append(f'\\item {entry}')

    lines.append('\\end{rSubsection}')
    return '\n'.join(lines)


def gen_cv_service(service):
    """Generate LaTeX for professional activities."""
    lines = []

    # Journal Editor
    editors = [s for s in service if s.get('type') == 'editor']
    if editors:
        lines.append('\\begin{rSubsection}{Journal Editor}{}{}{}')
        for s in editors:
            lines.append(f'\\item {s["role"]}s, {s["venue"]} ({s["years"]})')
        lines.append('\\end{rSubsection}')

    # Journal Reviewer
    reviewers = [s for s in service if s.get('type') == 'journal_reviewer']
    if reviewers:
        lines.append('\\begin{rSubsection}{Journal Reviewer}{}{}{}')
        for s in reviewers:
            lines.append(f'\\item {s["venue"]} ({s["years"]})')
        lines.append('\\end{rSubsection}')

    # Senior PC
    senior_pcs = [s for s in service if s.get('type') == 'senior_pc']
    if senior_pcs:
        lines.append('\\begin{rSubsection}{Conference Senior Program Committee Member}{}{}{}')
        for s in senior_pcs:
            lines.append(f'\\item {s["venue"]} {s["role"]} ({s["years"]})')
        lines.append('\\end{rSubsection}')

    # PC Reviewer
    pc_reviewers = [s for s in service if s.get('type') == 'pc_reviewer']
    if pc_reviewers:
        lines.append('\\begin{rSubsection}{Conference Program Committee Member (Reviewer)}{}{}{}')
        for s in pc_reviewers:
            lines.append(f'\\item {s["venue"]} ({s["years"]})')
        lines.append('\\end{rSubsection}')

    # Workshop PC
    workshop_pcs = [s for s in service if s.get('type') == 'workshop_pc']
    if workshop_pcs:
        lines.append('\\begin{rSubsection}{Workshop Program Committee Member}{}{}{}')
        for s in workshop_pcs:
            lines.append(f'\\item {s["venue"]}')
        lines.append('\\end{rSubsection}')

    # Advisory Roles
    advisories = [s for s in service if s.get('type') == 'advisory']
    if advisories:
        lines.append('\\begin{rSubsection}{Advisory Roles}{}{}{}')
        for s in advisories:
            lines.append(f'\\item {s["role"]}, {s["venue"]}, {s.get("years", "")}')
        lines.append('\\end{rSubsection}')

    # Memberships
    members = [s for s in service if s.get('type') == 'membership']
    if members:
        lines.append('\\begin{rSubsection}{Memberships}{}{}{}')
        for s in members:
            lines.append(f'\\item {s["role"]}, {s["venue"]}, {s.get("years", "")}')
        lines.append('\\end{rSubsection}')

    return '\n'.join(lines)


def gen_cv_people(people):
    """Generate LaTeX for research trainees."""
    lines = []

    # Postdocs
    postdocs = [p for p in people if p.get('role') == 'postdoc']
    if postdocs:
        lines.append('\\begin{rSubsection}{Postdocs}{}{}{}')
        for p in postdocs:
            name = p['name'].replace('Dr. ', '')
            if p.get('graduation_year'):
                pos = p.get('current_position', '')
                years = p.get('postdoc_years', '')
                entry = f'\\item {name}, {years}'
                if pos:
                    entry += f'\\\\$\\Rightarrow$ {pos}'
            else:
                entry = f'\\item {name}, {p.get("years", "present")}'
            lines.append(entry)
        lines.append('\\end{rSubsection}')

    # PhD students
    phds = [p for p in people if p.get('role') == 'phd']
    if phds:
        lines.append('\\begin{rSubsection}{PhD Students}{}{}{}')
        for p in phds:
            name = p['name'].replace('Dr. ', '')
            co = f" (co-advised with {p['co_advised']})" if p.get('co_advised') else ''
            if p.get('graduation_year'):
                pos = p.get('current_position', '')
                entry = f'\\item {name}{co}\\\\$\\Rightarrow$ {pos}' if pos else f'\\item {name}{co}'
            else:
                entry = f'\\item {name}{co}'
            lines.append(entry)
        lines.append('\\end{rSubsection}')

    # MS students
    ms = [p for p in people if p.get('role') == 'ms']
    if ms:
        lines.append('\\begin{rSubsection}{MS Students}{}{}{}')
        for p in ms:
            pos = p.get('current_position', '')
            entry = f'\\item {p["name"]}'
            if pos:
                entry += f'\\\\$\\Rightarrow$ {pos}'
            lines.append(entry)
        lines.append('\\end{rSubsection}')

    # Undergrads
    ugs = [p for p in people if p.get('role') == 'undergrad']
    if ugs:
        lines.append('\\begin{rSubsection}{Undergraduate Students}{}{}{}')
        for p in ugs:
            name = p['name']
            fellowship = f', \\emph{{{p["fellowship"]}}}' if p.get('fellowship') else ''
            pos = p.get('current_position', '')
            entry = f'\\item {name}{fellowship}'
            if pos:
                entry += f'\\\\$\\Rightarrow$ {pos}'
            lines.append(entry)
        lines.append('\\end{rSubsection}')

    # Visiting
    visitors = [p for p in people if p.get('role') == 'visiting']
    if visitors:
        lines.append('\\begin{rSubsection}{Visiting Researchers}{}{}{}')
        for p in visitors:
            inst = f' ({p["institution"]})' if p.get('institution') else ''
            year = f', {p["graduation_year"]}' if p.get('graduation_year') else ''
            pos = p.get('current_position', '')
            entry = f'\\item {p["name"]}{inst}{year}'
            if pos:
                entry += f'\\\\$\\Rightarrow$ {pos}'
            lines.append(entry)
        lines.append('\\end{rSubsection}')

    return '\n'.join(lines)


def gen_cv_background(bg):
    """Generate LaTeX for education, appointments, work."""
    lines = []

    # Industry Experience (interns are listed manually in the CV if desired)
    work = [w for w in bg.get('work', []) if 'Intern' not in w.get('title', '')]
    if work:
        lines.append('\\begin{rSection}{Industry Experience}')
        lines.append('')
        for w in work:
            company = w['company'].replace('&', '\\&')
            title = w['title'].replace('&', '\\&')
            years = w['years']
            lines.append(f'{{\\bf {company}}} \\hfill {{\\em {years}}} \\\\')
            lines.append(f'{title}')
            lines.append('')
        lines.append('\\end{rSection}')
        lines.append('')

    # Academic Appointments
    lines.append('\\begin{rSection}{Academic Appointments}')
    lines.append('')
    for a in bg.get('appointments', []):
        inst = a['institution'].replace('&', '\\&')
        title = a['title'].replace('&', '\\&')
        years = a['years']
        dept = a.get('department', '').replace('&', '\\&') if a.get('department') else ''
        mentor = a.get('mentor', '')
        note = a.get('note', '')
        lines.append(f'{{\\bf {inst}}} \\hfill {{\\em {years}}} \\\\')
        if dept:
            lines.append(f'{{\\bf Dept.~of {dept}}}\\\\')
        lines.append(f'{title}')
        if mentor:
            lines.append(f'\\\\Mentor: {mentor}')
        if note:
            lines.append(f'\\\\\\emph{{{note}}}')
        lines.append('')
    lines.append('\\end{rSection}')
    lines.append('')

    # Education
    lines.append('\\begin{rSection}{Education}')
    lines.append('')
    for e in bg.get('education', []):
        inst = e['institution']
        degree = e['degree']
        field = e.get('field', '')
        year = e.get('year', '')
        advisor = e.get('advisor', '')
        lines.append(f'{{\\bf {inst}}} \\hfill {{\\em {year}}} \\\\')
        lines.append(f'{degree} in {field}')
        if advisor:
            lines.append(f'\\\\Advisor: {advisor}')
        note = e.get('note', '')
        if note:
            lines.append(f'\\\\{note}')
        lines.append('')
    lines.append('\\end{rSection}')

    return '\n'.join(lines)


# ============================================================
#  Validation
# ============================================================

class SyncError(Exception):
    """A data or template problem that must be fixed before publishing."""


# Roles the generators know how to render. This mirrors the branches in
# gen_people() and gen_cv_people() -- it is not a configuration knob, so adding
# a role here without adding it there just moves the silent failure.
PEOPLE_ROLES = ('postdoc', 'phd', 'ms', 'undergrad', 'visiting', 'furry')


def validate(pubs, talks, people):
    """Return a list of data mistakes that would otherwise fail silently.

    Every check here exists because the generator downstream degrades quietly
    rather than raising: it drops the entry, or prints a placeholder into the
    PDF. Several produce a website and a CV that disagree with each other,
    which is the exact drift this script exists to prevent.
    """
    problems = []

    for p in people or []:
        role = p.get('role')
        if role not in PEOPLE_ROLES:
            problems.append(
                f"people.yml: {p.get('name', '<unnamed>')!r} has role={role!r}, "
                f"which is not one of {', '.join(PEOPLE_ROLES)}. The website would "
                f"print the name with an empty role and a dangling comma."
            )

    for t in talks or []:
        topic = t.get('topic')
        if topic not in TALK_TOPICS:
            label = t.get('title') or t.get('venue') or '<untitled>'
            problems.append(
                f"talks.yml: {label!r} has topic={topic!r}, which is not a key "
                f"in TALK_TOPICS ({', '.join(TALK_TOPICS)}). It would be "
                f"dropped from the CV but still appear on the website."
            )

    for p in pubs or []:
        title = p.get('title', '<untitled>')

        award_type = p.get('award_type')
        if award_type is not None and award_type not in CV_AWARD_TYPES:
            problems.append(
                f"publications.yml: {title!r} has award_type={award_type!r}; "
                f"expected one of {', '.join(CV_AWARD_TYPES)} (lowercase). "
                f"The website would print it verbatim but the CV would omit it."
            )

        # Honors other than award_type go in `award`, but the CV only renders
        # those whose text contains "Paper Award" (see gen_cv_publications).
        award = p.get('award')
        if award and 'Paper Award' not in award:
            problems.append(
                f"publications.yml: {title!r} has award={award!r}, which the "
                f"CV only renders if the text contains 'Paper Award'. Either "
                f"reword it, or use award_type for oral/spotlight status."
            )

        if p.get('type') == 'conference' and not p.get('cv_label'):
            problems.append(
                f"publications.yml: {title!r} is a conference paper with no "
                f"cv_label, so the CV margin would read \"?'"
                f"{str(p.get('year', ''))[2:]}\"."
            )

        month = p.get('month')
        if month and month not in _MONTH_ORDER:
            problems.append(
                f"publications.yml: {title!r} has month={month!r}, which is "
                f"not a recognized month name, so it would sort last within "
                f"its year. Use e.g. 'Dec.' or 'December'."
            )

    return problems


# ============================================================
#  File insertion
# ============================================================

def replace_section(content, section_name, new_content, comment_style="html"):
    """Replace content between SYNC markers."""
    if comment_style == "html":
        begin = f"<!-- SYNC:{section_name}:BEGIN -->"
        end = f"<!-- SYNC:{section_name}:END -->"
    else:  # latex
        begin = f"% SYNC:{section_name}:BEGIN"
        end = f"% SYNC:{section_name}:END"

    begin_idx = content.find(begin)
    end_idx = content.find(end)

    if begin_idx == -1 or end_idx == -1:
        # Silently returning the content unchanged would freeze this section at
        # its old text forever, with no sign anything went wrong.
        raise SyncError(
            f"SYNC markers for {section_name} not found (style={comment_style}). "
            f"Expected both {begin!r} and {end!r}. If they were edited away, "
            f"restore the pair -- the section between them is generated."
        )

    # Replace content between markers (exclusive of markers themselves)
    before = content[:begin_idx + len(begin)]
    after = content[end_idx:]

    return before + '\n' + new_content + '\n' + after


def compile_cv():
    """Run pdflatex twice and copy the PDF. Returns True on success."""
    print("\nCompiling CV...")
    cv_dir = CV_TEX.parent
    tex_name = CV_TEX.name

    for i in range(2):
        result = subprocess.run(
            ['pdflatex', '-interaction=nonstopmode', tex_name],
            cwd=cv_dir,
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
            print(f"  ERROR: pdflatex pass {i+1} returned {result.returncode}")
            # Print last 20 lines of output for debugging
            for line in result.stdout.split('\n')[-20:]:
                if line.strip():
                    print(f"    {line}")
            # Deliberately do NOT copy. cv/CV.pdf is a committed artifact, so it
            # still exists from the last good build -- copying it here would
            # publish a stale CV while reporting success.
            print(f"  {CV_PDF_DST} left untouched (still the last good build).")
            return False

    if not CV_PDF_SRC.exists():
        print(f"  ERROR: {CV_PDF_SRC} not found after compilation")
        return False

    shutil.copy2(CV_PDF_SRC, CV_PDF_DST)
    print(f"  Copied {CV_PDF_SRC} -> {CV_PDF_DST}")
    return True


def main():
    no_compile = '--no-compile' in sys.argv

    print("Loading data...")
    pubs = load_data("publications")
    tech_reports = load_data("tech_reports")
    talks = load_data("talks")
    awards = load_data("awards")
    grants = load_data("grants")
    teaching = load_data("teaching")
    people = load_data("people")
    service = load_data("service")
    bg = load_data("background")

    # Check before writing anything, so a data mistake never lands half-applied.
    problems = validate(pubs, talks, people)
    if problems:
        print(f"\n{len(problems)} problem(s) found in _data/ -- nothing was written:")
        for problem in problems:
            print(f"  - {problem}")
        return 1

    # --- Update index.md ---
    print("\nUpdating index.md...")
    content = INDEX_MD.read_text()
    content = replace_section(content, "TECH_REPORTS", gen_web_tech_reports(tech_reports))
    content = replace_section(content, "PUBLICATIONS", gen_web_publications(pubs))
    content = replace_section(content, "TALKS", gen_web_talks(talks))
    content = replace_section(content, "PEOPLE", gen_web_people(people))
    content = replace_section(content, "AWARDS", gen_web_awards(awards, service))
    content = replace_section(content, "TEACHING", gen_web_teaching(teaching))
    content = replace_section(content, "BACKGROUND", gen_web_background(bg))
    INDEX_MD.write_text(content)
    print("  Done.")

    # --- Update CV ---
    print("\nUpdating CV...")
    content = CV_TEX.read_text()
    content = replace_section(content, "TECH_REPORTS", gen_cv_tech_reports(tech_reports), "latex")
    content = replace_section(content, "PUBLICATIONS", gen_cv_publications(pubs), "latex")
    content = replace_section(content, "TALKS", gen_cv_talks(talks), "latex")
    content = replace_section(content, "GRANTS", gen_cv_grants(grants), "latex")
    content = replace_section(content, "TEACHING", gen_cv_teaching(teaching), "latex")
    content = replace_section(content, "AWARDS", gen_cv_awards(awards), "latex")
    content = replace_section(content, "SERVICE", gen_cv_service(service), "latex")
    content = replace_section(content, "PEOPLE", gen_cv_people(people), "latex")
    content = replace_section(content, "BACKGROUND", gen_cv_background(bg), "latex")
    CV_TEX.write_text(content)
    print("  Done.")

    # --- Compile CV ---
    if not no_compile:
        if not compile_cv():
            print("\nCV compilation FAILED. index.md and cv/CV.tex were updated,")
            print("but CV.pdf was not. Fix the LaTeX error and re-run.")
            return 1
    else:
        print("\nSkipping CV compilation (--no-compile)")

    print("\nSync complete!")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SyncError as err:
        print(f"\nERROR: {err}", file=sys.stderr)
        sys.exit(1)
