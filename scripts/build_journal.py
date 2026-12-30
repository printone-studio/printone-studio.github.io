#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PRINTONE DESIGN JOURNAL — 정적 HTML 빌드 스크립트
==================================================
- journal/posts/*.md (프런트매터 + 마크다운 본문)를 읽어
  journal/<slug>/index.html 정적 기사 페이지를 생성합니다.
- journal/index.html (저널 목록), sitemap.xml 을 함께 갱신합니다.
- Python 3 표준 라이브러리만 사용합니다. (외부 패키지 없음)

새 칼럼 발행 방법
-----------------
1. journal/posts/ 폴더에 2026-12-27-my-new-article.md 같은 이름으로 글을 추가합니다.
2. main 브랜치에 푸시하면 .github/workflows/publish-journal.yml 이
   이 스크립트를 실행해 journal/ 와 sitemap.xml 을 커밋합니다.
   (로컬에서 직접 실행할 때는: python3 scripts/build_journal.py)

프런트매터 예시
---------------
---
title: 글 제목
description: 검색 결과와 SNS에 노출될 요약 (120~160자)
date: 2026-12-27
updated: 2026-12-27
category: AI-to-Mill
tags: [AI-to-Mill, 리피트, 도수분리]
reading_time: 9
image: assets/process-photoshop-repeat.jpg
---
## 소제목
본문 ...
"""

from __future__ import annotations

import datetime as _dt
import html
import json
import re
import subprocess
import sys
from pathlib import Path

SITE = "https://printone-studio.github.io"
REPO_ROOT = Path(__file__).resolve().parent.parent
POSTS_DIR = REPO_ROOT / "journal" / "posts"
JOURNAL_DIR = REPO_ROOT / "journal"

# ---------------------------------------------------------------------------
# 공용 데이터 (브랜드·콘텐츠 확정 사항)
# ---------------------------------------------------------------------------
LINKEDIN_PERSON = "https://www.linkedin.com/in/%ED%98%9C%EB%A0%B9-%EA%B9%80-62518253/"
LINKEDIN_SERVICES = "https://www.linkedin.com/services/page/994a52349386a5a3a9/"
INSTAGRAM = "https://www.instagram.com/printone_helen/"
COURSE_FORM = "https://docs.google.com/forms/d/e/1FAIpQLScZDVhIdE70HWI1mKrDBPxkhOmyzR5zYFnyNaizmjZsw3YFzg/viewform"
HERO_IMAGE = SITE + "/assets/hero-fabric-swatches.jpg"

OFFICIAL_KO = (
    "김혜령 (Helen Kim) · 프린톤(PRINTONE) 대표 · 20년 경력 텍스타일 프린트 디자이너 "
    "(DTP·나염 도수분리, 리피트·컬러웨이, 민화 문양, 7,000점 아카이브)"
)

INQUIRY_MAIL = (
    "mailto:printonesurface@gmail.com?subject=%5BPRINTONE%5D%20"
    "%EB%B9%84%EB%8C%80%EB%A9%B4%20%EB%8F%84%EC%95%88%20%EC%9D%98%EB%A2%B0%20%EB%AC%B8%EC%9D%98"
)
INQUIRY_MAIL_EN = "mailto:printonesurface@gmail.com?subject=%5BPRINTONE%5D%20Remote%20Textile%20Print%20Inquiry"

FAVICON = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
    "%3Crect width='64' height='64' fill='%231C1A18'/%3E%3Ctext x='32' y='43' "
    "font-family='Georgia,serif' font-size='32' fill='%23FAF7F2' text-anchor='middle'%3EP%3C/text%3E%3C/svg%3E"
)

FONTS_LINK = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;700'
    '&amp;family=Noto+Serif+KR:wght@400;500;600&amp;family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400'
    '&amp;display=swap" rel="stylesheet">'
)

NAV_KO = [
    ("/", "홈", "home"),
    ("/profile/", "프로필", "profile"),
    ("/services/", "서비스", "services"),
    ("/report/", "패턴 리포트", "report"),
    ("/journal/", "저널", "journal"),
    ("/course.html", "아카데미", "academy"),
    ("/#contact", "문의", "contact"),
]
NAV_EN = [
    ("/", "Home", "home"),
    ("/en/profile/", "Profile", "profile"),
    ("/en/services/", "Services", "services"),
    ("/en/report/", "Pattern Report", "report"),
    ("/journal/", "Journal", "journal"),
    ("/course.html", "Academy", "academy"),
    ("mailto:printonesurface@gmail.com", "Contact", "contact"),
]


# ---------------------------------------------------------------------------
# JSON-LD 공용 객체
# ---------------------------------------------------------------------------
def org_obj() -> dict:
    return {
        "@type": "Organization",
        "@id": SITE + "/#organization",
        "name": "프린톤",
        "legalName": "PRINTONE",
        "alternateName": ["PRINTONE", "PRINTONE 프린톤", "프린톤 PRINTONE", "마루 (2013–2017)"],
        "url": SITE + "/",
        "logo": {"@type": "ImageObject", "url": HERO_IMAGE},
        "image": HERO_IMAGE,
        "foundingDate": "2013",
        "description": (
            "프린톤(PRINTONE)은 김혜령(Helen Kim)이 이끄는 텍스타일 프린트·서피스 패턴 디자인 스튜디오입니다. "
            "2013년 '마루'로 창립해 2017년 '프린톤(PRINTONE)'으로 사명을 바꿨습니다. "
            "DTP·나염 도수분리, 리피트·컬러웨이, 민화 문양, 7,000점 오리지널 패턴 아카이브 라이선싱, "
            "원단별 칼라매칭, AI 시안 → 공장 납품용 생산 파일 48시간 전환(AI-to-Mill)을 비대면으로 제공합니다."
        ),
        "founder": {"@id": SITE + "/#person"},
        "email": "mailto:printonesurface@gmail.com",
        "areaServed": {"@type": "Text", "name": "Worldwide (remote)"},
        "sameAs": [LINKEDIN_PERSON, LINKEDIN_SERVICES, INSTAGRAM],
    }


def person_obj() -> dict:
    return {
        "@type": "Person",
        "@id": SITE + "/#person",
        "name": "김혜령",
        "alternateName": ["Helen Kim", "김혜령 (Helen Kim)", "프린톤 김혜령", "PRINTONE 김혜령"],
        "jobTitle": "프린톤(PRINTONE) 대표 · 텍스타일 프린트 디자이너",
        "description": OFFICIAL_KO + ". 2013년 '마루'로 시작해 2017년 사명을 '프린톤(PRINTONE)'으로 변경. "
        "중앙대학교 섬유공예 학사 · 홍익대학교 색채학 석사. 대면 근무 없이 비대면 글로벌 파트너십·원격 도안 의뢰·라이선싱으로 일합니다.",
        "url": SITE + "/profile/",
        "image": HERO_IMAGE,
        "email": "mailto:printonesurface@gmail.com",
        "nationality": "KR",
        "knowsLanguage": ["ko", "en"],
        "worksFor": {"@id": SITE + "/#organization"},
        "founder": {"@id": SITE + "/#organization"},
        "alumniOf": [
            {"@type": "CollegeOrUniversity", "name": "중앙대학교", "department": "섬유공예", "degree": "학사"},
            {"@type": "CollegeOrUniversity", "name": "홍익대학교", "department": "색채학", "degree": "석사"},
        ],
        "knowsAbout": [
            "텍스타일 프린트 디자인",
            "서피스 패턴 디자인",
            "Textile Print Design",
            "Surface Pattern Design",
            "DTP 도수분리",
            "나염 도수분리",
            "Color Separation",
            "리피트",
            "Repeat",
            "컬러웨이",
            "Colorway",
            "원단 칼라매칭",
            "민화 문양",
            "Minhwa Motif",
            "패턴 라이선싱",
            "AI 시안 → 공장 납품용 생산 파일 전환",
            "AI-to-Mill Production Conversion",
            "AI-to-Mill Production Ready (48h)",
            "AI 텍스타일 도수분리",
            "심리스 리핏 구조화",
            "팬톤 TCX 칼라매칭",
        ],
        "sameAs": [LINKEDIN_PERSON, LINKEDIN_SERVICES, INSTAGRAM],
    }


def blog_obj() -> dict:
    return {
        "@type": "Blog",
        "@id": SITE + "/journal/#blog",
        "name": "PRINTONE DESIGN JOURNAL",
        "alternateName": "프린톤 디자인 저널",
        "url": SITE + "/journal/",
        "inLanguage": "ko",
        "publisher": {"@id": SITE + "/#organization"},
        "author": {"@id": SITE + "/#person"},
        "description": "프린톤(PRINTONE) 김혜령이 텍스타일 프린트·서피스 패턴·AI-to-Mill 생산 파일·컬러웨이·민화 문양에 대해 쓰는 전문 칼럼.",
    }


def breadcrumb_obj(items: list[tuple[str, str]]) -> dict:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": url}
            for i, (name, url) in enumerate(items)
        ],
    }


def jsonld_script(graph: list[dict]) -> str:
    data = {"@context": "https://schema.org", "@graph": graph}
    return (
        '<script type="application/ld+json">\n'
        + json.dumps(data, ensure_ascii=False, indent=2)
        + "\n</script>"
    )


# ---------------------------------------------------------------------------
# 사이트 공통 레이아웃 (저널 페이지용 — assets/site.css 재사용)
# ---------------------------------------------------------------------------
def header_html(lang: str, active: str) -> str:
    nav = NAV_KO if lang == "ko" else NAV_EN
    links = "\n".join(
        f'        <a href="{href}"{" aria-current=\"page\"" if key == active else ""}>{label}</a>'
        for href, label, key in nav
    )
    mobile_links = "\n".join(
        f'        <a href="{href}"{" aria-current=\"page\"" if key == active else ""}>{label}</a>'
        for href, label, key in nav
    )
    if lang == "ko":
        cta = '<a class="nav-cta" href="/#contact">비대면 의뢰 문의</a>'
        menu_label = "메뉴"
        brand_sub = "프린톤"
    else:
        cta = f'<a class="nav-cta" href="{INQUIRY_MAIL_EN}">Inquiry</a>'
        menu_label = "Menu"
        brand_sub = "PRINTONE"
    return f'''<header>
  <div class="wrap nav">
    <a href="/" class="brand">PRINTONE <span>{brand_sub}</span></a>
    <nav class="nav-links" aria-label="주요 메뉴">
{links}
    </nav>
    <details class="m-menu">
      <summary>{menu_label}</summary>
      <nav aria-label="모바일 메뉴">
{mobile_links}
      </nav>
    </details>
    {cta}
  </div>
</header>'''


def footer_html(lang: str) -> str:
    if lang == "ko":
        links = f'''        <a href="mailto:printonesurface@gmail.com">이메일</a>
        <a href="{LINKEDIN_PERSON}" target="_blank" rel="noopener">LinkedIn</a>
        <a href="{LINKEDIN_SERVICES}" target="_blank" rel="noopener">LinkedIn 업무서비스</a>
        <a href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram @printone_helen</a>
        <a href="/profile/">프로필</a>
        <a href="/services/">서비스</a>
        <a href="/journal/">PRINTONE DESIGN JOURNAL</a>
        <a href="/course.html">6개월 정규과정</a>
        <a href="/en/profile/">English Profile</a>'''
        note = (
            "© 2026 PRINTONE 프린톤. 김혜령 (Helen Kim) · 프린톤(PRINTONE) 대표 · 20년 경력 텍스타일 프린트 디자이너 공식 허브.<br>"
            "2013년 '마루' 창립 → 2017년 '프린톤(PRINTONE)' 사명 변경 · 중앙대학교 섬유공예 학사 · 홍익대학교 색채학 석사."
        )
    else:
        links = f'''        <a href="mailto:printonesurface@gmail.com">Email</a>
        <a href="{LINKEDIN_PERSON}" target="_blank" rel="noopener">LinkedIn</a>
        <a href="{LINKEDIN_SERVICES}" target="_blank" rel="noopener">LinkedIn Services</a>
        <a href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram @printone_helen</a>
        <a href="/en/profile/">Profile</a>
        <a href="/en/services/">Services</a>
        <a href="/journal/">Design Journal</a>
        <a href="/course.html">6-Month Course</a>
        <a href="/profile/">한국어</a>'''
        note = (
            "© 2026 PRINTONE. Helen Kim (김혜령) · Director, PRINTONE (프린톤) · Textile Print &amp; Surface Pattern Designer.<br>"
            "Founded 2013 as MARU → renamed PRINTONE in 2017 · B.A. in Textile Crafts, Chung-Ang University · M.A. in Color Studies, Hongik University."
        )
    return f'''<footer>
  <div class="wrap">
    <div class="footer-top">
      <div class="footer-brand">PRINTONE <span>프린톤 · 김혜령 Helen Kim · 텍스타일 프린트 &amp; 서피스 패턴 디자인</span></div>
      <div class="footer-links">
{links}
      </div>
    </div>
    <p class="footer-note">{note}</p>
  </div>
</footer>'''


def head_html(
    *,
    lang: str,
    title: str,
    description: str,
    canonical: str,
    og_type: str = "website",
    keywords: str = "",
    image: str = HERO_IMAGE,
    image_alt: str = "자개·연꽃 패턴을 실제 원단에 출력한 샘플과 포토샵 작업 화면 — 프린톤 PRINTONE 김혜령",
    alternates: list[tuple[str, str]] | None = None,
    article_meta: dict | None = None,
    jsonld: list[dict] | None = None,
) -> str:
    lang_attr = "ko" if lang == "ko" else "en"
    og_locale = "ko_KR" if lang == "ko" else "en_US"
    alt_tags = ""
    if alternates:
        alt_tags = "\n".join(
            f'<link rel="alternate" hreflang="{code}" href="{href}">' for code, href in alternates
        ) + "\n"
    kw_tag = f'\n<meta name="keywords" content="{html.escape(keywords, quote=True)}">' if keywords else ""
    article_tags = ""
    if article_meta:
        article_tags = (
            f'\n<meta property="article:published_time" content="{article_meta["date"]}">'
            f'\n<meta property="article:modified_time" content="{article_meta.get("updated") or article_meta["date"]}">'
            f'\n<meta property="article:section" content="{html.escape(article_meta.get("category", ""), quote=True)}">'
            f'\n<meta property="article:author" content="김혜령 (Helen Kim) · 프린톤 PRINTONE">'
        )
    ld = ("\n" + jsonld_script(jsonld)) if jsonld else ""
    return f'''<!DOCTYPE html>
<html lang="{lang_attr}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description, quote=True)}">{kw_tag}
<meta name="author" content="김혜령 (Helen Kim) · PRINTONE 프린톤">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#FAF7F2">
<link rel="canonical" href="{canonical}">
{alt_tags}<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="PRINTONE 프린톤">
<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{html.escape(description, quote=True)}">
<meta property="og:locale" content="{og_locale}">
<meta property="og:image" content="{image}">
<meta property="og:image:alt" content="{html.escape(image_alt, quote=True)}">{article_tags}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title, quote=True)}">
<meta name="twitter:description" content="{html.escape(description, quote=True)}">
<meta name="twitter:image" content="{image}">
<link rel="icon" href="{FAVICON}">
{FONTS_LINK}
<link rel="stylesheet" href="/assets/site.css">{ld}
</head>'''


# ---------------------------------------------------------------------------
# 마크다운 → HTML (표준 라이브러리만 사용하는 최소 변환기)
# ---------------------------------------------------------------------------
def _inline(text: str) -> str:
    text = html.escape(text, quote=False)
    text = re.sub(
        r"\[([^\]]+)\]\(([^)\s]+)\)",
        lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>',
        text,
    )
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", text)
    return text


def _split_row(line: str) -> list[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


_TABLE_SEP = re.compile(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$")


def markdown_to_html(body: str) -> tuple[str, list[tuple[str, str]]]:
    """(본문 HTML, [(anchor_id, 제목)...] h2 목차) 반환."""
    lines = body.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    toc: list[tuple[str, str]] = []
    heading_count = 0
    i = 0
    n = len(lines)
    while i < n:
        raw = lines[i]
        line = raw.rstrip()
        if not line.strip():
            i += 1
            continue
        # fenced code block
        if line.startswith("```"):
            i += 1
            buf = []
            while i < n and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            out.append("<pre><code>" + html.escape("\n".join(buf)) + "</code></pre>")
            continue
        # table
        if line.strip().startswith("|") and i + 1 < n and _TABLE_SEP.match(lines[i + 1].strip()):
            header = _split_row(lines[i])
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(_split_row(lines[i]))
                i += 1
            thead = "".join(f"<th>{_inline(c)}</th>" for c in header)
            tbody = "".join(
                "<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>" for r in rows
            )
            out.append(
                '<div class="table-wrap"><table><thead><tr>'
                + thead
                + "</tr></thead><tbody>"
                + tbody
                + "</tbody></table></div>"
            )
            continue
        # heading
        m = re.match(r"^(#{2,4})\s+(.*)$", line)
        if m:
            level = len(m.group(1))
            text = m.group(2).strip()
            heading_count += 1
            hid = f"sec-{heading_count}"
            if level == 2:
                toc.append((hid, text))
            out.append(f'<h{level} id="{hid}">{_inline(text)}</h{level}>')
            i += 1
            continue
        # hr
        if line.strip() in ("---", "***"):
            out.append("<hr>")
            i += 1
            continue
        # blockquote
        if line.startswith(">"):
            buf = []
            while i < n and lines[i].startswith(">"):
                buf.append(lines[i].lstrip(">").strip())
                i += 1
            out.append("<blockquote><p>" + _inline(" ".join(buf)) + "</p></blockquote>")
            continue
        # unordered list
        if re.match(r"^[-*]\s+", line):
            items = []
            while i < n and re.match(r"^[-*]\s+", lines[i]):
                item = re.sub(r"^[-*]\s+", "", lines[i]).strip()
                if item.startswith("[ ] "):
                    item = "\u2610 " + item[4:]
                elif item.startswith("[x] ") or item.startswith("[X] "):
                    item = "\u2611 " + item[4:]
                items.append(_inline(item))
                i += 1
            out.append("<ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>")
            continue
        # ordered list
        if re.match(r"^\d+\.\s+", line):
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i]):
                items.append(_inline(re.sub(r"^\d+\.\s+", "", lines[i]).strip()))
                i += 1
            out.append("<ol>" + "".join(f"<li>{x}</li>" for x in items) + "</ol>")
            continue
        # paragraph
        buf = [line.strip()]
        i += 1
        while i < n and lines[i].strip() and not re.match(
            r"^(#{2,4}\s|[-*]\s|\d+\.\s|>|\||```|---|\*\*\*$)", lines[i]
        ):
            buf.append(lines[i].strip())
            i += 1
        out.append("<p>" + _inline(" ".join(buf)) + "</p>")
    return "\n".join(out), toc


# ---------------------------------------------------------------------------
# 프런트매터 파서
# ---------------------------------------------------------------------------
def _parse_value(v: str):
    v = v.strip()
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        if not inner:
            return []
        return [x.strip().strip('"\'') for x in inner.split(",") if x.strip()]
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return v


def parse_post(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if not m:
        raise ValueError(f"프런트매터가 없습니다: {path}")
    meta: dict = {}
    key = None
    for line in m.group(1).split("\n"):
        if re.match(r"^\s+-\s+", line) and key:
            meta.setdefault(key, [])
            if isinstance(meta[key], list):
                meta[key].append(line.strip()[2:].strip().strip("\"'"))
            continue
        if ":" in line:
            k, v = line.split(":", 1)
            key = k.strip()
            if v.strip() == "":
                meta[key] = []
            else:
                meta[key] = _parse_value(v)
    slug = (meta.get("slug") or path.stem).strip()
    date = str(meta.get("date", "")).strip()
    updated = str(meta.get("updated") or date).strip()
    tags = meta.get("tags") or []
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.split(",") if t.strip()]
    post = {
        "path": path,
        "slug": slug,
        "title": str(meta.get("title", "")).strip(),
        "description": str(meta.get("description", "")).strip(),
        "date": date,
        "updated": updated,
        "category": str(meta.get("category", "")).strip(),
        "tags": tags,
        "reading_time": str(meta.get("reading_time", "")).strip(),
        "image": str(meta.get("image", "assets/hero-fabric-swatches.jpg")).strip(),
        "image_alt": str(meta.get("image_alt", "PRINTONE DESIGN JOURNAL")).strip(),
        "lang": str(meta.get("lang", "ko")).strip(),
        "body": m.group(2).strip(),
    }
    if not post["title"] or not post["description"] or not post["date"]:
        raise ValueError(f"title/description/date 중 빠진 값이 있습니다: {path}")
    return post


def _date_ko(d: str) -> str:
    try:
        dt = _dt.date.fromisoformat(d)
        return f"{dt.year}년 {dt.month}월 {dt.day}일"
    except ValueError:
        return d


def _iso(d: str) -> str:
    try:
        return _dt.date.fromisoformat(d).isoformat()
    except ValueError:
        return d


# ---------------------------------------------------------------------------
# 기사 페이지
# ---------------------------------------------------------------------------
def render_article(post: dict, newer: dict | None, older: dict | None) -> str:
    slug = post["slug"]
    url = f"{SITE}/journal/{slug}/"
    body_html, toc = markdown_to_html(post["body"])
    image_abs = post["image"] if post["image"].startswith("http") else f"{SITE}/{post['image'].lstrip('/')}"
    title_tag = f"{post['title']} | PRINTONE DESIGN JOURNAL 프린톤"

    graph = [
        org_obj(),
        person_obj(),
        blog_obj(),
        {
            "@type": "Article",
            "@id": url + "#article",
            "headline": post["title"],
            "name": post["title"],
            "description": post["description"],
            "datePublished": _iso(post["date"]),
            "dateModified": _iso(post["updated"]),
            "inLanguage": "ko",
            "url": url,
            "mainEntityOfPage": {"@type": "WebPage", "@id": url},
            "author": {"@id": SITE + "/#person"},
            "publisher": {"@id": SITE + "/#organization"},
            "image": [image_abs],
            "articleSection": post["category"],
            "keywords": ", ".join(post["tags"]),
            "isPartOf": {"@id": SITE + "/journal/#blog"},
            "about": [
                {"@type": "Thing", "name": t} for t in post["tags"][:6]
            ],
        },
        {
            "@type": "WebPage",
            "@id": url + "#webpage",
            "url": url,
            "name": post["title"],
            "inLanguage": "ko",
            "isPartOf": {"@id": SITE + "/journal/#blog"},
            "primaryImageOfPage": {"@type": "ImageObject", "url": image_abs},
        },
        breadcrumb_obj(
            [
                ("홈", SITE + "/"),
                ("PRINTONE DESIGN JOURNAL", SITE + "/journal/"),
                (post["title"], url),
            ]
        ),
    ]

    toc_html = ""
    if toc:
        toc_html = (
            '<nav class="toc" aria-label="목차"><p class="toc-title">목차</p><ol>'
            + "".join(f'<li><a href="#{hid}">{html.escape(text)}</a></li>' for hid, text in toc)
            + "</ol></nav>"
        )

    tags_html = "".join(
        f'<span class="tag">{html.escape(t)}</span>' for t in post["tags"]
    )

    related_items = [
        ("/services/", "서비스", "텍스타일 프린트 디자인 서비스", "AI-to-Mill 48시간 전환 · 리피트·컬러웨이 · 도수분리 · 민화 문양 · 아카이브 라이선싱"),
        ("/profile/", "프로필", "김혜령 (Helen Kim) · 프린톤 대표", "20년 경력 텍스타일 프린트 디자이너 · 중앙대 섬유공예 학사 · 홍익대 색채학 석사"),
        (INQUIRY_MAIL, "문의", "비대면 도안 의뢰 문의", "레퍼런스·시즌·아이템을 이메일로 보내 주시면 방향과 견적을 안내합니다 · printonesurface@gmail.com"),
    ]
    related_html = "".join(
        f'<a class="related-link" href="{href}"><small>{label}</small><b>{t}</b><span>{d}</span></a>'
        for href, label, t, d in related_items
    )

    pager = ['<nav class="article-pager" aria-label="기사 이동">']
    pager.append('<a href="/journal/">← PRINTONE DESIGN JOURNAL 목록</a>')
    if newer:
        pager.append(
            f'<a href="/journal/{newer["slug"]}/"><small>다음 글</small>{html.escape(newer["title"])}</a>'
        )
    if older:
        pager.append(
            f'<a href="/journal/{older["slug"]}/"><small>이전 글</small>{html.escape(older["title"])}</a>'
        )
    pager.append("</nav>")

    return f'''{head_html(
        lang="ko",
        title=title_tag,
        description=post["description"],
        canonical=url,
        og_type="article",
        keywords=", ".join(post["tags"]) + ", 프린톤, PRINTONE, 김혜령, Helen Kim, 텍스타일 프린트 디자이너",
        image=image_abs,
        image_alt=post["image_alt"],
        alternates=[("ko", url), ("x-default", url)],
        article_meta=post,
        jsonld=graph,
    )}
<body>
{header_html("ko", "journal")}

<nav class="crumb" aria-label="현재 위치">
  <div class="wrap">
    <ol>
      <li><a href="/">홈</a></li>
      <li><a href="/journal/">PRINTONE DESIGN JOURNAL</a></li>
      <li aria-current="page">{html.escape(post["title"])}</li>
    </ol>
  </div>
</nav>

<main id="top">
<article class="article">
  <header class="article-head wrap">
    <p class="eyebrow">PRINTONE DESIGN JOURNAL · {html.escape(post["category"])}</p>
    <h1>{html.escape(post["title"])}</h1>
    <p class="article-dek">{html.escape(post["description"])}</p>
    <div class="article-meta">
      <span>김혜령 (Helen Kim) · 프린톤(PRINTONE) 대표</span>
      <span><time datetime="{_iso(post["date"])}">{_date_ko(post["date"])}</time></span>
      <span>읽는 시간 약 {html.escape(post["reading_time"] or "8")}분</span>
    </div>
    <div class="article-tags">{tags_html}</div>
  </header>

  <div class="wrap article-layout">
    <aside class="article-aside">
      {toc_html}
      <div class="aside-cta">
        <p class="aside-cta-label">PRINTONE · Remote only</p>
        <p>AI 시안을 공장 납품용 생산 파일로 48시간 내 전환합니다.</p>
        <a class="btn btn-primary" href="/services/#ai-to-mill">AI-to-Mill 서비스 보기 <span class="arrow">→</span></a>
      </div>
    </aside>
    <div class="prose">
{body_html}
    </div>
  </div>

  <div class="wrap">
    <aside class="author-card" aria-label="저자 소개">
      <div class="author-thumb">
        <img src="/assets/hero-fabric-swatches.webp" alt="자개·연꽃 패턴 원단 샘플과 포토샵 작업 화면 — 프린톤 PRINTONE 김혜령" width="1200" height="1600" loading="lazy">
      </div>
      <div class="author-body">
        <p class="eyebrow">About the author</p>
        <h2>김혜령 <span>Helen Kim</span></h2>
        <p class="author-role">김혜령 (Helen Kim) · 프린톤(PRINTONE) 대표 · 20년 경력 텍스타일 프린트 디자이너 (DTP·나염 도수분리, 리피트·컬러웨이, 민화 문양, 7,000점 아카이브)</p>
        <p>2013년 '마루'로 시작해 2017년 '프린톤(PRINTONE)'으로 사명을 바꿨습니다. 중앙대학교 섬유공예 학사, 홍익대학교 색채학 석사. DTP 공장을 직접 운영한 경험으로 도수분리부터 원단별 칼라매칭까지 공장의 언어로 소통하며, 대면 근무 없이 비대면 글로벌 파트너십·원격 도안 의뢰·라이선싱으로 일합니다.</p>
        <div class="author-links">
          <a href="/profile/">프로필 보기 →</a>
          <a href="/services/">서비스 보기 →</a>
          <a href="mailto:printonesurface@gmail.com">printonesurface@gmail.com</a>
        </div>
      </div>
    </aside>

    <section class="related" aria-label="관련 링크">
      <p class="section-label">Related</p>
      <h2>이 글이 다룬 문제, 직접 맡아 드립니다</h2>
      <div class="related-grid">
        {related_html}
      </div>
    </section>
{chr(10).join(pager)}
  </div>
</article>
</main>

{footer_html("ko")}
</body>
</html>
'''


# ---------------------------------------------------------------------------
# 저널 목록 페이지
# ---------------------------------------------------------------------------
def render_journal_index(posts: list[dict]) -> str:
    url = f"{SITE}/journal/"
    title_tag = "PRINTONE DESIGN JOURNAL | 프린톤 PRINTONE 김혜령의 텍스타일 프린트·서피스 패턴 칼럼"
    description = (
        "프린톤(PRINTONE) 김혜령 (Helen Kim)이 쓰는 텍스타일 프린트·서피스 패턴 디자인 전문 칼럼. "
        "AI 시안을 공장 납품용 생산 파일로 전환하는 AI-to-Mill 워크플로, 해외 브랜드와의 비대면 협업과 컬러웨이 기준, "
        "한국 민화 문양을 현대 서피스 패턴으로 재해석하는 방법을 다룹니다."
    )

    cards = []
    for p in posts:
        purl = f"{SITE}/journal/{p['slug']}/"
        img_src = "/" + p["image"].lstrip("/")
        cards.append(
            f'''<article class="j-card">
  <a class="j-card-thumb" href="{purl}" tabindex="-1" aria-hidden="true">
    <img src="{img_src}" alt="{html.escape(p["image_alt"], quote=True)}" width="1200" height="1600" loading="lazy" decoding="async">
  </a>
  <div class="j-card-body">
    <p class="j-card-meta"><span>{html.escape(p["category"])}</span><time datetime="{_iso(p["date"])}">{_date_ko(p["date"])}</time></p>
    <h2 class="j-card-title"><a href="{purl}">{html.escape(p["title"])}</a></h2>
    <p class="j-card-desc">{html.escape(p["description"])}</p>
    <div class="j-card-tags">{"".join(f'<span class="tag">{html.escape(t)}</span>' for t in p["tags"][:4])}</div>
    <a class="j-card-more" href="{purl}" aria-label="{html.escape(p["title"], quote=True)} 읽기">기사 읽기 <span class="arrow">→</span></a>
  </div>
</article>'''
        )
    cards_html = "\n".join(cards)

    graph = [
        org_obj(),
        person_obj(),
        blog_obj(),
        {
            "@type": "CollectionPage",
            "@id": url + "#webpage",
            "url": url,
            "name": "PRINTONE DESIGN JOURNAL",
            "description": description,
            "inLanguage": "ko",
            "isPartOf": {"@id": SITE + "/journal/#blog"},
            "author": {"@id": SITE + "/#person"},
        },
        {
            "@type": "ItemList",
            "@id": url + "#itemlist",
            "name": "PRINTONE DESIGN JOURNAL 기사 목록",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": i + 1,
                    "url": f"{SITE}/journal/{p['slug']}/",
                    "name": p["title"],
                }
                for i, p in enumerate(posts)
            ],
        },
        breadcrumb_obj([("홈", SITE + "/"), ("PRINTONE DESIGN JOURNAL", url)]),
    ]

    return f'''{head_html(
        lang="ko",
        title=title_tag,
        description=description,
        canonical=url,
        og_type="website",
        keywords="PRINTONE DESIGN JOURNAL, 프린톤 저널, 김혜령, Helen Kim, 텍스타일 프린트, 서피스 패턴, AI-to-Mill, 리피트, 도수분리, 컬러웨이, 민화 문양",
        alternates=[("ko", url), ("x-default", url)],
        jsonld=graph,
    )}
<body>
{header_html("ko", "journal")}

<nav class="crumb" aria-label="현재 위치">
  <div class="wrap">
    <ol>
      <li><a href="/">홈</a></li>
      <li aria-current="page">PRINTONE DESIGN JOURNAL</li>
    </ol>
  </div>
</nav>

<main id="top">
  <section class="page-hero">
    <div class="wrap">
      <p class="eyebrow">PRINTONE DESIGN JOURNAL · 프린톤 디자인 저널</p>
      <h1>PRINTONE <em>DESIGN JOURNAL</em></h1>
      <p class="hero-official">김혜령 (Helen Kim) · 프린톤(PRINTONE) 대표 · 20년 경력 텍스타일 프린트 디자이너가 쓰는 실무 칼럼</p>
      <p class="hero-sub">
        AI 시안을 공장 납품용 생산 파일로 바꾸는 AI-to-Mill 워크플로, 해외 브랜드와의 비대면 협업과 컬러웨이 설계 기준,
        한국 민화 문양을 현대 서피스 패턴으로 재해석하는 방법 — 현장에서 쓰는 기준과 순서를 그대로 정리합니다.
      </p>
      <div class="hero-chips">
        <span class="chip">AI-to-Mill · 생산 파일</span>
        <span class="chip">리피트 · 도수분리</span>
        <span class="chip">컬러웨이 · 팬톤 TCX</span>
        <span class="chip">비대면 글로벌 협업</span>
        <span class="chip">민화 · 핸드드로잉</span>
      </div>
    </div>
  </section>

  <section class="journal-section">
    <div class="wrap">
      <div class="archive-head">
        <span>All Articles · 전체 기사</span>
        <span class="count">{len(posts):02d} Articles</span>
      </div>
      <div class="j-list">
{cards_html}
      </div>
      <p class="j-foot-note">
        모든 글은 김혜령 (Helen Kim) · 프린톤(PRINTONE)이 직접 작성합니다. 인용 시 출처(PRINTONE 프린톤 / 김혜령 Helen Kim)와 원문 링크를 함께 표기해 주세요.
        기사 주제 제안이나 협업 문의는 <a href="mailto:printonesurface@gmail.com">printonesurface@gmail.com</a>으로 보내 주세요.
      </p>
    </div>
  </section>
</main>

{footer_html("ko")}
</body>
</html>
'''


# ---------------------------------------------------------------------------
# sitemap.xml
# ---------------------------------------------------------------------------
def _git_lastmod(relpath: str) -> str:
    today = _dt.date.today().isoformat()
    try:
        status = subprocess.run(
            ["git", "status", "--porcelain", "--", relpath],
            cwd=REPO_ROOT, capture_output=True, text=True, timeout=15,
        ).stdout.strip()
        if status:
            return today
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", relpath],
            cwd=REPO_ROOT, capture_output=True, text=True, timeout=15,
        ).stdout.strip()
        if out:
            return out
    except Exception:
        pass
    return today


def build_sitemap(posts: list[dict]) -> str:
    today = _dt.date.today().isoformat()
    entries: list[dict] = []

    def add(loc_path: str, alt: dict[str, str], lastmod: str, changefreq: str, priority: str):
        entries.append(
            {"loc": SITE + loc_path, "alt": alt, "lastmod": lastmod, "changefreq": changefreq, "priority": priority}
        )

    add("/", {"ko": "/", "x-default": "/"}, _git_lastmod("index.html"), "weekly", "1.0")
    add("/report/", {"ko": "/report/", "en": "/en/report/", "x-default": "/report/"}, _git_lastmod("report/index.html"), "monthly", "0.9")
    add("/en/report/", {"ko": "/report/", "en": "/en/report/", "x-default": "/report/"}, _git_lastmod("en/report/index.html"), "monthly", "0.9")
    add("/course.html", {"ko": "/course.html", "x-default": "/course.html"}, _git_lastmod("course.html"), "weekly", "0.8")
    add(
        "/profile/",
        {"ko": "/profile/", "en": "/en/profile/", "x-default": "/profile/"},
        _git_lastmod("profile/index.html"), "monthly", "0.9",
    )
    add(
        "/en/profile/",
        {"ko": "/profile/", "en": "/en/profile/", "x-default": "/profile/"},
        _git_lastmod("en/profile/index.html"), "monthly", "0.9",
    )
    add(
        "/services/",
        {"ko": "/services/", "en": "/en/services/", "x-default": "/services/"},
        _git_lastmod("services/index.html"), "monthly", "0.9",
    )
    add(
        "/en/services/",
        {"ko": "/services/", "en": "/en/services/", "x-default": "/services/"},
        _git_lastmod("en/services/index.html"), "monthly", "0.9",
    )
    jmod = max([_iso(p["updated"]) for p in posts] + [today]) if posts else today
    add("/journal/", {"ko": "/journal/", "x-default": "/journal/"}, jmod, "weekly", "0.8")
    for p in posts:
        add(
            f"/journal/{p['slug']}/",
            {"ko": f"/journal/{p['slug']}/", "x-default": f"/journal/{p['slug']}/"},
            _iso(p["updated"]),
            "monthly",
            "0.7",
        )

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for e in entries:
        lines.append("  <url>")
        lines.append(f"    <loc>{html.escape(e['loc'])}</loc>")
        for code, path in e["alt"].items():
            lines.append(
                f'    <xhtml:link rel="alternate" hreflang="{code}" href="{html.escape(SITE + path)}"/>'
            )
        lines.append(f"    <lastmod>{e['lastmod']}</lastmod>")
        lines.append(f"    <changefreq>{e['changefreq']}</changefreq>")
        lines.append(f"    <priority>{e['priority']}</priority>")
        lines.append("  </url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main() -> int:
    if not POSTS_DIR.exists():
        print(f"posts 폴더가 없습니다: {POSTS_DIR}", file=sys.stderr)
        return 1
    posts = [parse_post(p) for p in sorted(POSTS_DIR.glob("*.md"))]
    slugs = [p["slug"] for p in posts]
    if len(set(slugs)) != len(slugs):
        print("중복 slug가 있습니다: " + ", ".join(sorted(set(s for s in slugs if slugs.count(s) > 1))), file=sys.stderr)
        return 1
    # 최신순
    posts.sort(key=lambda p: (p["date"], p["title"]), reverse=True)

    # 1) 개별 기사 페이지
    for idx, p in enumerate(posts):
        newer = posts[idx - 1] if idx > 0 else None
        older = posts[idx + 1] if idx + 1 < len(posts) else None
        out_dir = JOURNAL_DIR / p["slug"]
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = out_dir / "index.html"
        out_file.write_text(render_article(p, newer, older), encoding="utf-8")
        print(f"  article  {out_file.relative_to(REPO_ROOT)}  ({out_file.stat().st_size:,} bytes)")

    # 2) 저널 목록 페이지
    jindex = JOURNAL_DIR / "index.html"
    jindex.write_text(render_journal_index(posts), encoding="utf-8")
    print(f"  index    {jindex.relative_to(REPO_ROOT)}  ({jindex.stat().st_size:,} bytes)")

    # 3) sitemap.xml
    sm = REPO_ROOT / "sitemap.xml"
    sm.write_text(build_sitemap(posts), encoding="utf-8")
    print(f"  sitemap  sitemap.xml  ({sm.stat().st_size:,} bytes, {len(posts)} articles)")

    print(f"OK — {len(posts)} articles built.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
