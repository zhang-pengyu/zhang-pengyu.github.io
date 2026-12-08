#!/usr/bin/env python3
"""Build the static homepage from data/*.json. No network or publishing actions."""
from pathlib import Path
from collections import Counter
from datetime import date, datetime
from zoneinfo import ZoneInfo
from html import escape
from urllib.parse import urlsplit
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'

def read(name):
    try:
        return json.loads((DATA / (name + '.json')).read_text(encoding='utf-8'))
    except (ValueError, OSError) as exc:
        raise ValueError(f'data/{name}.json: {exc}') from exc

def e(value):
    return escape(str(value), quote=True)

def href(value):
    if not isinstance(value, str) or not value:
        raise ValueError('Link must be a non-empty string')
    parsed = urlsplit(value)
    if parsed.scheme and parsed.scheme not in ('https', 'http', 'mailto'):
        raise ValueError(f'Unsupported link scheme: {value}')
    if value.startswith('//'):
        raise ValueError(f'Use an explicit HTTPS link: {value}')
    return e(value)

def links(values, prefix=''):
    out = []
    for label, url in values.items():
        target = url if urlsplit(url).scheme or url.startswith('#') else prefix + url
        out.append(f'<a href="{href(target)}">{e(label)}</a>')
    return '<span class="separator" aria-hidden="true"> / </span>'.join(out)

def profile_links(values):
    icons = {
        'Email': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 6 9 7 9-7"/>',
        'Google Scholar': '<path d="m2 9 10-5 10 5-10 5L2 9Z"/><path d="M6 11v6c4 3 8 3 12 0v-6M22 9v7"/>',
        'GitHub': '<path d="M9 19c-4 1-4-2-6-2m12 5v-4a3.5 3.5 0 0 0-1-3c3-.4 6-1.4 6-6a4.7 4.7 0 0 0-1.3-3.3A4.4 4.4 0 0 0 18.6 2S17.4 1.6 15 3a12.5 12.5 0 0 0-6 0C6.6 1.6 5.4 2 5.4 2a4.4 4.4 0 0 0-.1 3.7A4.7 4.7 0 0 0 4 9c0 4.6 3 5.6 6 6a3.5 3.5 0 0 0-1 3v4"/>',
        'LinkedIn': '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M7 10v7M7 7v.01M11 17v-7m0 3a3 3 0 0 1 6 0v4"/>',
        'CV': '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8l-6-6Z"/><path d="M14 2v6h6M8 13h8M8 17h6"/>',
    }
    return ''.join(
        f'<a href="{href(url)}"><svg class="profile-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{icons.get(label, "")}</svg><span>{e(label)}</span></a>'
        for label, url in values.items())

def image(path, alt, prefix='', cls='paper-image'):
    if not path:
        return ''
    full = (ROOT / path).resolve()
    if not full.is_relative_to(ROOT) or not full.is_file():
        raise ValueError(f'Image missing or outside site folder: {path}')
    return f'<img class="{cls}" src="{href(prefix + path)}" alt="{e(alt)}" loading="lazy" decoding="async">'

def rich_text(text, link_map=None, emphasis=None):
    """Apply explicit plain-text annotations; never accept HTML from content files."""
    link_map = link_map or {}
    emphasis = set(emphasis or [])
    tokens = sorted(set(link_map) | emphasis, key=len, reverse=True)
    if not tokens:
        return e(text)
    pattern = re.compile('|'.join(re.escape(token) for token in tokens if token))
    result, end = [], 0
    for match in pattern.finditer(text):
        result.append(e(text[end:match.start()]))
        token = match.group()
        label = e(token)
        if token in emphasis:
            label = f'<strong class="red-highlight">{label}</strong>'
        if token in link_map:
            label = f'<a href="{href(link_map[token])}">{label}</a>'
        result.append(label)
        end = match.end()
    result.append(e(text[end:]))
    return ''.join(result)

def dated_rows(items, news_dates=False):
    return '<ul class="dated-list">' + ''.join(
        '<li' + (f' data-news-month="{news_month(item["date"])}"' if news_dates else '') + '><span class="date">' + e(item['date']) + '</span><div>' + rich_text(item['text'], emphasis=item.get('emphasis'))
        + (f'<span class="inline-links"> {links(item["links"])}</span>' if item.get('links') else '')
        + '</div></li>' for item in items) + '</ul>'

def news_month(value):
    months = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
    if re.fullmatch(r'\d{4}', value):
        return int(value) * 12  # Legacy year-only entries are archived as January.
    parts = value.split()
    if len(parts) != 2 or parts[0] not in months or not re.fullmatch(r'\d{4}', parts[1]):
        raise ValueError(f'News date must use Mon YYYY: {value}')
    return int(parts[1]) * 12 + months.index(parts[0])

def news_markup(news, today=None):
    today = today or datetime.now(ZoneInfo('America/Edmonton')).date()
    current = today.year * 12 + today.month - 1
    ordered = sorted(news, key=lambda item: news_month(item['date']), reverse=True)
    published = [item for item in ordered if news_month(item['date']) <= current]
    count = max(5, sum(news_month(item['date']) >= current - 11 for item in published))
    recent = dated_rows(published[:count], news_dates=True)
    archive = dated_rows(published[count:], news_dates=True)
    hidden = ' hidden' if len(published) <= count else ''
    return '<div class="recent-news">' + recent + '</div><details class="older-news"' + hidden + '><summary>Earlier news</summary>' + archive + '</details>'

def activities_markup(groups):
    return ''.join(f'<div class="activity-group"><h3>{e(group["category"])}</h3>{dated_rows(group["items"])}</div>' for group in groups)

def paper_markup(paper, prefix='', id_prefix=''):
    author_names = re.split(r'[,，]\s*', paper['authors'])
    author_text = ', '.join(author_names[:3]) + (', et al.' if len(author_names) > 3 else '')
    authors = e(author_text).replace('Pengyu Zhang', '<strong>Pengyu Zhang</strong>').replace('张鹏宇', '<strong>张鹏宇</strong>')
    visual = image(paper.get('image'), paper['title'] + ' — research figure', prefix)
    if visual:
        visual = f'<a class="figure-link" href="{href(prefix + paper["image"])}" target="_blank" rel="noopener" data-figure-title="{e(paper["title"])}" aria-label="View enlarged figure: {e(paper["title"])}">{visual}</a>'
    else:
        visual = f'<div class="venue-mark"><span>{e(paper["abbr"])}</span><span>{paper["year"]}</span></div>'
    title = e(paper['title'])
    if paper['links'].get('Paper'):
        title = f'<a href="{href(paper["links"]["Paper"])}">{title}</a>'
    summary_text = paper.get('summary', '')
    summary_prefix = '<strong>TL;DR:</strong> ' if summary_text.startswith('TL;DR: ') else ''
    if summary_prefix:
        summary_text = summary_text[len('TL;DR: '):]
    summary = '<p class="paper-summary">' + summary_prefix + rich_text(summary_text, emphasis=paper.get('summary_emphasis')) + '</p>' if summary_text else ''
    return (
        f'<article class="paper" id="{id_prefix}{e(paper["id"])}" data-topics="{e(" ".join(paper["topics"]))}">'
        f'<div class="paper-visual">{visual}</div><div class="paper-copy"><h3>{title}</h3>'
        f'<p class="authors" title="{e(paper["authors"])}" aria-label="Authors: {e(paper["authors"])}">{authors}</p><p class="venue"><em>{e(paper["venue"])}</em> '
        f'<strong>({e(paper["abbr"])})</strong>, {paper["year"]}.</p>'
        f'<div class="paper-links">{links(paper["links"])}</div>{summary}</div></article>'
    )

def publication_markup(papers, topics, prefix='', filters=True, id_prefix=''):
    counts = Counter(tag for p in papers for tag in p['topics'])
    categories = [('all', 'All', len(papers))]
    controls = ''
    if filters:
        def filter_button(key, label, count, cls=''):
            return f'<button type="button" class="{cls}" data-filter="{e(key)}" aria-pressed="{str(key == "all").lower()}" aria-controls="{id_prefix}publication-list">{e(label)} <span>({count})</span></button>'
        controls = '<div class="publication-filters" role="group" aria-label="Filter publications by topic" hidden>'
        controls += ''.join(filter_button(key, label, count) for key, label, count in categories)
        for topic in topics:
            if (not topic.get('children') and not topic.get('show')) or topic.get('hidden'):
                continue
            if counts[topic['id']] or topic.get('show_empty'):
                controls += filter_button(topic['id'], topic['label'], counts[topic['id']])
        controls += '</div>'
        controls += f'<p class="filter-count" aria-live="polite" role="status">{len(papers)} papers · newest first</p>'
        controls += '<p class="publication-empty" hidden>No preprints yet.</p>'
    grouped = []
    for year in sorted({p['year'] for p in papers}, reverse=True):
        rows = ''.join(paper_markup(p, prefix, id_prefix) for p in papers if p['year'] == year)
        grouped.append(f'<section class="publication-year-group" aria-label="Publications from {year}"><h3 class="publication-year">{year}</h3>{rows}</section>')
    return f'<div class="publication-browser">{controls}<div id="{id_prefix}publication-list">' + ''.join(grouped) + '</div></div>'

def timeline(items, link_map=None):
    out = []
    for item in items:
        title = e(item['title'])
        if item.get('url'):
            title = f'<a href="{href(item["url"])}">{title}</a>'
        out.append(f'<li><span class="date">{e(item["date"])}</span><div><strong>{title}</strong><p>{rich_text(item["description"], link_map)}</p></div></li>')
    return '<ul class="dated-list timeline">' + ''.join(out) + '</ul>'

def shell(profile, title, content, prefix='', suffix=''):
    robots = 'index,follow' if profile.get('indexing') else 'noindex,nofollow'
    canonical = profile['base_url'].rstrip('/') + '/' + suffix
    footer = (
        f'<footer><p>© {date.today().year} {e(profile["name"])} · Updated {e(profile["updated"])}</p>'
        '<p>Layout inspired by <a href="https://jonbarron.info/">Jon Barron</a> · '
        'Publication organization inspired by <a href="https://richzhang.github.io/">Richard Zhang</a></p></footer>'
    )
    return (
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{e(title)}</title><meta name="robots" content="{robots}">'
        f'<meta name="description" content="{e(profile["name"])} — Video perception, multimodal tracking, video segmentation and event-based vision.">'
        f'<link rel="canonical" href="{href(canonical)}">'
        f'<meta property="og:title" content="{e(title)}"><meta property="og:type" content="website">'
        f'<meta property="og:image" content="{href(profile["base_url"].rstrip("/") + "/" + profile["photo"])}">'
        f'<link rel="icon" type="image/svg+xml" href="{prefix}assets/favicon.svg">'
        f'<link rel="stylesheet" href="{prefix}assets/site.css"><script src="{prefix}assets/site.js" defer></script>'
        f'</head><body><a class="skip-link" href="#main">Skip to content</a><main id="main" class="page">{content}{footer}</main></body></html>\n'
    )

def write(path, value):
    output = ROOT / path
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(value, encoding='utf-8')

def build():
    profile, news, papers, topics, awards, activities, resources = [read(k) for k in ('profile', 'news', 'publications', 'topics', 'awards', 'activities', 'resources')]
    known = {t['id'] for t in topics}
    ids = set()
    for p in papers:
        if p['id'] in ids:
            raise ValueError('Duplicate paper id: ' + p['id'])
        ids.add(p['id'])
        if not isinstance(p['year'], int) or not p['topics'] or set(p['topics']) - known:
            raise ValueError('Invalid year or topics for paper: ' + p['id'])
    if len({t['id'] for t in topics}) != len(topics):
        raise ValueError('Duplicate topic id')
    parents = {}
    for topic in topics:
        for child in topic.get('children', []):
            if child not in known or child == topic['id']:
                raise ValueError('Invalid child topic: ' + child)
            parents.setdefault(child, []).append(topic['id'])
    # Derive parent membership without requiring duplicate tags in content files.
    papers = [dict(p, topics=list(dict.fromkeys(p['topics'] + [parent for tag in p['topics'] for parent in parents.get(tag, [])]))) for p in papers]
    date.fromisoformat(profile['updated'])
    intro = (
        '<header class="introduction">' + image(profile['photo'], 'Portrait of ' + profile['name'], cls='portrait')
        + f'<div class="biography"><h1>{e(profile["name"])} <span lang="zh">{e(profile["chinese_name"])}</span></h1>'
        + f'<p class="affiliation">{e(profile["title"])} · <a href="{href(profile["affiliation_url"])}">{e(profile["affiliation"])}</a></p>'
        + ''.join('<p>' + rich_text(p, profile.get('bio_links'), profile.get('bio_emphasis')) + '</p>' for p in profile['bio'])
        + '</div><div class="introduction-details">'
        + ('<p class="research-focus">' + rich_text(profile['research'], emphasis=profile.get('bio_emphasis')) + '</p>' if profile.get('research') else '')
        + ('<p class="collaboration">' + rich_text(profile['collaboration']['text'], profile['collaboration'].get('links'), profile['collaboration'].get('emphasis')) + '</p>' if profile.get('collaboration') else '')
        + '<nav class="profile-links" aria-label="Profile links">' + profile_links(profile['links']) + '</nav></div></header>'
    )
    news_html = news_markup(news)
    scholar = profile['links']['Google Scholar']
    pubheading = f'<div class="section-heading"><h2>Publications</h2><a href="{href(scholar)}">Google Scholar</a></div><p class="publication-note">* Corresponding author.</p>'
    resources_html = ''
    for item in resources:
        pic = image(item.get('image'), item['title'] + ' overview')
        resources_html += f'<article class="resource" id="resource-{e(item["id"])}">' + (f'<div class="resource-visual">{pic}</div>' if pic else '<div class="resource-type">Survey</div>') + f'<div><h3>{e(item["title"])}</h3><p>{e(item["description"])}</p><div class="resource-links">{links(item["links"])}</div></div></article>'
    content = intro
    content += '<section class="page-section" id="news"><h2>News</h2>' + news_html + '</section>'
    content += '<section class="page-section" id="publications">' + pubheading + publication_markup(papers, topics) + '</section>'
    content += '<section class="page-section" id="awards"><h2>Awards</h2>' + dated_rows(awards) + '</section>'
    content += '<section class="page-section" id="academic-activity"><h2>Academic Activity</h2>' + activities_markup(activities) + '</section>'
    content += '<section class="page-section" id="resources"><h2>Resources</h2>' + resources_html + '</section>'
    write('index.html', shell(profile, profile['name'] + ' | Academic Homepage', content))
    cv = f'<nav class="back-link"><a href="../">Home</a></nav><h1>{e(profile["name"])} <span lang="zh">{e(profile["chinese_name"])}</span></h1><p>{e(profile["title"])} · {e(profile["affiliation"])}</p><p>{links({k:v for k,v in profile["links"].items() if k != "CV"})}</p>'
    for label, data in [('Appointments', profile['appointments']), ('Education', profile['education'])]:
        cv += f'<section class="page-section"><h2>{label}</h2>{timeline(data, profile.get("bio_links"))}</section>'
    cv += '<section class="page-section"><h2>Awards</h2>' + dated_rows(awards) + '</section>'
    cv += '<section class="page-section"><h2>Academic Activity</h2>' + activities_markup(activities) + '</section>'
    cv += '<section class="page-section"><h2>Patents</h2>' + timeline(profile['patents']) + '</section>'
    cv += '<section class="page-section"><h2>Publications</h2>' + publication_markup(papers, topics, '../', False, 'cv-') + '</section>'
    write('cv/index.html', shell(profile, 'Curriculum Vitae | ' + profile['name'], cv, '../', 'cv/'))
    # Compatibility links point into the single-page homepage without duplicating content.
    for old, target in [('publications', 'publications'), ('publication', 'publications'), ('research', 'resources'), ('downloads', 'resources')]:
        write(old + '/index.html', '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url=../#' + target + '"><title>Page moved</title></head><body><a href="../#' + target + '">Continue to ' + target + '</a></body></html>')
    write('404.html', shell(profile, 'Page not found', '<h1>Page not found</h1><p><a href="/">Return to homepage</a></p>', '/'))
    write('.nojekyll', '')
    robots = 'User-agent: *\n' + ('Allow: /\nSitemap: ' + profile['base_url'].rstrip('/') + '/sitemap.xml\n' if profile.get('indexing') else 'Disallow: /\n')
    write('robots.txt', robots)
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{e(profile["base_url"].rstrip("/") + "/" + suffix)}</loc><lastmod>{e(profile["updated"])}</lastmod></url>' for suffix in ('', 'cv/')) + '</urlset>\n')
    print(f'Built homepage and CV: {len(papers)} papers, {len(resources)} resources. No files uploaded or deployed.')

if __name__ == '__main__':
    try:
        build()
    except (ValueError, KeyError, TypeError) as exc:
        print(f'Build failed: {exc}', file=sys.stderr)
        sys.exit(1)
