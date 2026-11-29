#!/usr/bin/env python3
"""Generate the GitHub Pages site from the independently sourced catalog records."""
import argparse
import json
import re
from collections import Counter
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
DATA = ROOT / "data"
TITLE = "REM-Robot_Embodiment_World"
REPO = "https://github.com/chenxuh-autobot/REM-Robot_Embodiment_World"
ORIGIN = "https://chenxuh-autobot.github.io/REM-Robot_Embodiment_World/"
CATEGORIES = {
    "compact": ("半尺寸人形", "COMPACT HUMANOIDS", "紧凑双足、教学与全身控制", "unitree-g1"),
    "humanoid": ("全尺寸人形", "FULL-SIZE HUMANOIDS", "成人尺度的全身动力学与操作", "unitree-h1"),
    "arm": ("单臂机械臂", "SINGLE ARMS", "桌面采数、冗余逆解与力控", "franka-fr3"),
    "bimanual": ("双臂机械臂", "BIMANUAL SYSTEMS", "主从遥操作、双手协作与移动操作", "aloha-2"),
    "quadruped": ("四足机器人", "QUADRUPEDS", "多足接触、步态与巡检", "unitree-go2"),
    "wheeled": ("轮足机器人", "WHEEL-LEGGED", "轮式移动与腿式越障", "limx-tron-1"),
}
CATEGORY_ORDER = {key: i for i, key in enumerate(CATEGORIES)}
FEATURED = ["unitree-g1", "unitree-h2", "franka-fr3", "aloha-2", "unitree-go2", "limx-tron-1"]
KINDS = ("SDK", "仿真", "驱动", "文档", "数据", "论文", "硬件")
KIND_DESCRIPTIONS = {
    "SDK": "控制、状态读取与策略部署",
    "仿真": "从 URDF、MJCF 或仿真工程开始",
    "驱动": "ROS、总线及中间件接口",
    "文档": "厂商手册、接口说明与指南",
    "数据": "公开数据或遥操作采集项目",
    "论文": "平台、实验及复现背景",
    "硬件": "CAD、BOM 与硬件结构",
}
ART = {}


def esc(value):
    return escape(str(value), quote=True)


def url_ok(url):
    parts = urlsplit(url)
    return parts.scheme == "https" and bool(parts.hostname) and not parts.username


def read_catalog():
    records = [row for path in sorted(DATA.glob("*.json")) if path.name != "media.json"
               for row in json.loads(path.read_text())]
    ids = set()
    for row in records:
        slug = row["id"]
        assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) and slug not in ids, slug
        ids.add(slug)
        assert row["category"] in CATEGORIES, slug
        assert all(row[key] for key in ("name", "maker", "summary", "official", "specs", "resources", "notes", "tags")), slug
        date = row["release"]["date"]
        assert not date or re.fullmatch(r"\d{4}(?:-\d{2}(?:-\d{2})?)?", date), (slug, date)
        assert not date or url_ok(row["release"]["url"]), slug
        assert row["release"]["meaning"], slug
        for key in ("official", "specs", "variants", "resources"):
            assert all(url_ok(entry["url"]) for entry in row[key]), (slug, key)
        assert all(res["kind"] in KINDS and res["scope"] for res in row["resources"]), slug
        assert len(row["specs"]) == len({spec["label"] for spec in row["specs"]}), slug
    return sorted(records, key=lambda row: (CATEGORY_ORDER[row["category"]], row["name"].casefold()))


def write(path, contents, check):
    contents = re.sub(r"[ \t]+(?=\n)", "", contents)
    path = DOCS / path
    if check:
        assert path.is_file() and path.read_text() == contents, f"Generated file differs: {path.relative_to(ROOT)}"
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents)


def external(url, label, css=""):
    return f'<a class="{css}" href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(label)}<span class="sr-only">（新窗口）</span></a>'


def button(href, label, primary=True):
    cls = "btn btn--primary" if primary else "btn btn--secondary"
    return f'<a class="{cls}" href="{esc(href)}">{esc(label)}</a>'


def category_url(base, category):
    return f"{base}catalog/?category={category}"


def icon(name):
    # CSS draws the small functional icons, keeping content images separate.
    return f'<span class="icon icon--{name}" aria-hidden="true"></span>'


def picture(slug, base, *, css="", eager=False):
    img = ART.get(slug)
    if not img:
        return ""
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return (f'<img class="{css}" src="{base}assets/media/{esc(img["file"])}" '
            f'alt="{esc(img["alt"])}" width="{img["width"]}" height="{img["height"]}" {load}>')


def navigation(base, active):
    def link(path, title, key):
        current = ' aria-current="page"' if active == key else ""
        return f'<a class="nav__link" href="{base}{path}"{current}>{title}</a>'
    return f'''
<header class="nav">
  <div class="wrap nav__bar">
    <a class="skip-link" href="#main">跳到主要内容</a>
    <a class="brand" href="{base}" aria-label="REM 首页"><img src="{base}assets/rem.svg" alt="" width="32" height="32"><span>REM<span class="brand__sub">本体图鉴</span></span></a>
    <nav class="nav__links" aria-label="主导航">
      {link("", "首页", "home")}{link("catalog/", "本体目录", "catalog")}{link("about/", "资料口径", "about")}
    </nav>
    {external(REPO, "GitHub", "nav__repo")}
  </div>
</header>'''


def footer(base):
    return f'''
<footer class="site-footer closing">
  <div class="wrap footer__inner">
    <div><a class="footer__brand" href="{base}">{TITLE}</a><p>个人整理资料，仅供学习参考使用。</p></div>
    <div class="footer__links"><a href="{base}about/#media">图像来源</a><a href="{base}catalog/#filters">检索机型</a>{external(REPO, "GitHub 源码")}</div>
  </div>
</footer>'''


def page(title, description, path, base, active, body, *, social="unitree-g1", moment=False):
    canonical = ORIGIN + path
    social_file = ART.get(social, ART.get("unitree-g1", {})).get("file", "unitree-g1.png")
    module = f'<script type="module" src="{base}assets/moments/moments.js"></script>' if moment else ""
    noindex = '<meta name="robots" content="noindex">' if path == "404.html" else ""
    return f'''<!doctype html>
<html lang="zh-CN" data-type="product" data-radius="soft" data-motion>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="theme-color" content="#0a0a0a">
<meta name="page-type" content="product">
<meta name="site-kind" content="tech">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{ORIGIN}assets/media/{esc(social_file)}">
<meta name="twitter:card" content="summary_large_image">
{noindex}
<link rel="canonical" href="{canonical}">
<link rel="icon" href="{base}assets/rem.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;600;700;800;900&amp;family=Martian+Mono:wght@400;500&amp;display=swap">
<link rel="stylesheet" href="{base}assets/taste/motion.css">
<link rel="stylesheet" href="{base}assets/site.css">
<script>document.documentElement.classList.add('m-enter');setTimeout(()=>document.documentElement.classList.add('m-enter-done'),700)</script>
</head>
<body class="page--{active}">
{navigation(base, active)}
{body}
{footer(base)}
<script type="module" src="{base}assets/taste/motion.js"></script>
<script type="module" src="{base}assets/site.js"></script>
{module}
</body>
</html>
'''


def card(row, base):
    slug = row["id"]
    category = row["category"]
    release = row["release"]["date"] or ""
    year = release[:4] if release else "日期待核实"
    kinds = set(res["kind"] for res in row["resources"])
    tokens = " ".join([slug, row["name"], row["maker"], *CATEGORIES[category][:2], row["summary"],
                       *row["tags"], *(item["name"] for item in row["variants"])])
    metrics = "".join(f'<span>{esc(item["value"])}</span>' for item in row["specs"][:2])
    card_img = picture(slug, base, css="robot-card__image")
    if not card_img:
        card_img = f'<div class="robot-card__metrics"><span>{esc(row["maker"])}</span>{metrics}</div>'
    return f'''
  <article class="robot-card card" data-robot data-id="{slug}" data-category="{category}" data-date="{release}" data-name="{esc(row["name"])}" data-kinds="{esc(" ".join(kind for kind in ("SDK", "仿真") if kind in kinds))}" data-search="{esc(tokens)}">
    <a class="robot-card__link" href="{base}robots/{slug}/">
      <div class="robot-card__visual robot-card__visual--{category}">
        <span class="robot-card__category">{CATEGORIES[category][0]}</span>
        {card_img}
      </div>
      <div class="robot-card__body">
        <div class="robot-card__eyebrow"><span>{esc(row["maker"])}</span><span>{year}</span></div>
        <h3>{esc(row["name"])}</h3>
        <div class="robot-card__flags">{''.join(f'<span>{kind}</span>' for kind in ("SDK", "仿真") if kind in kinds)}</div>
      </div>
    </a>
  </article>'''


def home(rows):
    counts = Counter(row["category"] for row in rows)
    by_id = {row["id"]: row for row in rows}
    tiles = "".join(f'''
    <a class="category-tile card category-tile--{key}" href="{category_url("./", key)}">
      <div class="category-tile__art">{picture(model, "./", css="category-tile__img")}</div>
      <div class="category-tile__body">
        <span class="category-tile__kicker">{english}</span>
        <h3>{cn}</h3><p>{desc}</p>
        <span class="category-tile__count">{counts[key]} 个条目</span>
      </div>
    </a>''' for key, (cn, english, desc, model) in CATEGORIES.items())
    highlights = "".join(card(by_id[slug], "./") for slug in FEATURED if slug in by_id)
    hero_art = "g1-photo" if "g1-photo" in ART else "unitree-g1"
    hero_kind = "实机照片" if hero_art == "g1-photo" else "MuJoCo 模型"
    return f'''
<main id="main">
  <section class="hero home-hero" data-enter aria-labelledby="home-title">
    <div class="wrap hero__wrap">
      <div class="hero__copy hero-text">
        <p class="kicker hero__eyebrow"><span></span> ROBOT EMBODIMENT WORLD</p>
        <h1 id="home-title">机器人<span>本体世界</span></h1>
        <p class="hero__lead">具身智能的硬件图鉴。从本体参数、型号与发布时间，查到开发接口、仿真模型和实机数据。</p>
        <div class="btn-row">{button("./catalog/", "浏览机型")}{button("#categories", "按形态查找", False)}</div>
        <dl class="hero__facts">
          <div><dt>本体形态</dt><dd>{len(CATEGORIES):02}</dd></div>
          <div><dt>收录平台</dt><dd>{len(rows):02}</dd></div>
          <div><dt>目录更新</dt><dd class="date">2026.11</dd></div>
        </dl>
      </div>
      <div class="hero__stage" data-visual>
        <div class="stage-marks" aria-hidden="true"></div>
        <a class="hero__sample" href="./robots/unitree-g1/"><span>{hero_kind}</span><strong>UNITREE G1</strong><span class="sr-only">查看详情</span></a>
        {picture(hero_art, "./", css="hero__image" + (" hero__image--photo" if hero_art == "g1-photo" else ""), eager=True)}
        <span class="hero__stage-type" aria-hidden="true">G1</span>
      </div>
    </div>
  </section>
  <section id="categories" class="home-categories">
    <div class="wrap">
      <div class="section-head"><div><p class="kicker">EMBODIMENTS</p><h2>按本体形态浏览</h2></div></div>
      <div class="category-grid grid">{tiles}</div>
    </div>
  </section>
  <section id="featured" class="home-featured">
    <div class="wrap">
      <div class="section-head"><div><p class="kicker">SELECTED PLATFORMS</p><h2>代表机型</h2></div><a class="section-link" href="./catalog/">查看完整目录</a></div>
      <div class="robot-grid grid">{highlights}</div>
    </div>
  </section>
  <section class="source-band" data-moment="giant-type-pass" data-moment-opts='{{"image":"../../media/unitree-go2.png","focusY":48}}'>
    <div class="wrap source-band__inner">
      <p class="kicker">DATA &amp; SOURCES</p><h2 class="mo-gt__type">从参数到代码</h2>
      <div class="source-band__links"><p>规格、时间与开发链接都可追溯到条目的来源。不同版本、实机接口与仿真模型分别标注。</p><a class="btn btn--secondary" href="./about/">查看资料口径</a></div>
    </div>
  </section>
</main>'''


def catalog(rows):
    tags = "".join(f'<button type="button" class="filter-chip" data-category-filter="{key}" aria-pressed="false">{cn}</button>'
                   for key, (cn, *_) in CATEGORIES.items())
    return f'''
<main id="main">
  <section class="hero catalog-hero" data-enter>
    <div class="wrap catalog-hero__inner">
      <div><p class="kicker">PLATFORM INDEX</p><h1>本体目录</h1></div>
      <p>按名称、厂商和型号查找，或按形态、SDK 与仿真资产筛选。</p>
    </div>
  </section>
  <section id="filters" class="catalog">
    <div class="wrap">
      <h2 class="sr-only">筛选与机型结果</h2>
      <form class="filter-panel" data-filter-form role="search">
        <div class="filter-primary">
          <label for="robot-query">搜索平台</label>
          <div class="filter-search">{icon("search")}<input type="search" name="q" id="robot-query" placeholder="机型、厂商、型号，例如 G1 EDU" autocomplete="off"></div>
          <label class="filter-sort"><span>排序</span><select name="sort" aria-label="排序"><option value="">按形态</option><option value="new">发布时间从新到旧</option><option value="name">按机型名称</option></select></label>
        </div>
        <div class="filter-options">
          <fieldset><legend>本体形态</legend><div class="filter-chips">
            <button type="button" class="filter-chip" data-category-filter="" aria-pressed="true">全部</button>{tags}
          </div></fieldset>
          <fieldset class="filter-resources"><legend>开发资源</legend><div><label><input type="checkbox" name="sdk"> 有 SDK</label><label><input type="checkbox" name="sim"> 有仿真</label></div></fieldset>
        </div>
      </form>
      <div class="result-line"><p role="status" id="catalog-status" aria-live="polite">共 {len(rows)} 个平台</p><button type="button" class="text-button" data-reset hidden>清除筛选</button></div>
      <noscript><p>开启 JavaScript 可使用即时筛选。下方仍可浏览所有条目。</p></noscript>
      <div class="robot-grid grid" data-grid>{''.join(card(row, "../") for row in rows)}</div>
      <div class="empty-state" data-empty hidden><h3>没有符合条件的机型</h3><p>试试简短的关键词，或清除部分筛选。</p><button class="btn btn--secondary" type="button" data-clear>清除筛选</button></div>
    </div>
  </section>
</main>'''


def specs_markup(row):
    return "".join(f'<div class="spec-row"><dt>{esc(spec["label"])}</dt><dd>{esc(spec["value"])}</dd>'
                   f'<dd class="spec-ref">{external(spec["url"], "来源")}</dd></div>' for spec in row["specs"])


def versions_markup(row):
    if not row["variants"]:
        return '<li class="dim">暂无独立版本资料。</li>'
    return "".join(f'<li class="version-row"><h3>{esc(item["name"])}</h3><p>{esc(item["detail"])}</p>'
                   f'{external(item["url"], "来源", "version-source")}</li>' for item in row["variants"])


def resource_group(row, kind):
    entries = [res for res in row["resources"] if res["kind"] == kind]
    if not entries and kind not in ("SDK", "仿真"):
        return ""
    links = (''.join(f'<li>{external(res["url"], res["title"], "resource-title")}<p>{esc(res["scope"])}</p></li>' for res in entries)
             if entries else '<li class="dim">暂未找到可核实的公开入口。</li>')
    return f'<section class="resource-group"><h3>{kind}</h3><p>{KIND_DESCRIPTIONS[kind]}</p><ul>{links}</ul></section>'


def robot_detail(row, rows):
    base = "../../"
    slug = row["id"]
    category = row["category"]
    label, english, *_ = CATEGORIES[category]
    release = row["release"]
    date = f'<time datetime="{release["date"]}">{release["date"]}</time>' if release["date"] else "待核实"
    date_ref = f' · {external(release["url"], "来源")}' if release["url"] else ""
    detail_img = picture(slug, base, css="detail-hero__img", eager=True)
    lead_specs = "".join(f'<div><dt>{esc(spec["label"])}</dt><dd>{esc(spec["value"])}</dd></div>' for spec in row["specs"][:2])
    art = f'<div class="detail-hero__art detail-hero__art--{category}" data-visual>{detail_img}</div>' if detail_img else ""
    related = [item for item in rows if item["category"] == category and item["id"] != slug][:3]
    return f'''
<main id="main">
  <section class="hero detail-hero" data-enter>
    <div class="wrap">
      <nav class="breadcrumb" aria-label="面包屑"><a href="{base}catalog/">本体目录</a><span aria-hidden="true">/</span><a href="{category_url(base, category)}">{label}</a></nav>
      <div class="detail-hero__grid {'detail-hero__grid--with-art' if art else ''}">
        <div class="detail-hero__copy">
          <p class="kicker">{english}</p><h1>{esc(row["name"])}</h1>
          <p class="detail-maker">{esc(row["maker"])}</p>
          <p class="detail-summary">{esc(row["summary"])}</p>
          <p class="detail-release"><span>公开时间</span> {date} <span class="dim">· {esc(release["meaning"])}</span>{date_ref}</p>
          <div class="btn-row">{external(row["official"][0]["url"], row["official"][0]["title"], "btn btn--primary")}{button("#resources", "找开发资源", False)}</div>
        </div>
        {art}
      </div>
      <dl class="detail-key-specs">{lead_specs}</dl>
    </div>
  </section>
  <nav class="section-nav" aria-label="机型详情导航"><div class="wrap"><a href="#specifications">本体参数</a><a href="#variants">型号差异</a><a href="#resources">开发资源</a><a href="#notes">开发笔记</a></div></nav>
  <section id="specifications" class="detail-section">
    <div class="wrap detail-layout">
      <div><p class="kicker">SPECIFICATIONS</p><h2>本体参数</h2></div>
      <dl class="spec-list">{specs_markup(row)}</dl>
    </div>
  </section>
  <section id="variants" class="detail-section">
    <div class="wrap detail-layout">
      <div><p class="kicker">CONFIGURATIONS</p><h2>型号和配置</h2></div>
      <ul class="version-list">{versions_markup(row)}</ul>
    </div>
  </section>
  <section id="resources" class="detail-section resources">
    <div class="wrap">
      <div class="section-head"><div><p class="kicker">DEVELOPER RESOURCES</p><h2>开发资源</h2></div></div>
      <div class="resource-grid">{''.join(resource_group(row, kind) for kind in KINDS)}</div>
    </div>
  </section>
  <section id="notes" class="detail-section">
    <div class="wrap detail-layout">
      <div><p class="kicker">INTEGRATION NOTES</p><h2>开发笔记</h2></div>
      <div class="detail-notes">
        <ul>{''.join(f'<li>{esc(note)}</li>' for note in row["notes"])}</ul>
        <h3>官方资料</h3><ul class="official-list">{''.join(f'<li>{external(item["url"], item["title"])}</li>' for item in row["official"])}</ul>
      </div>
    </div>
  </section>
  <section class="detail-section related">
    <div class="wrap">
      <div class="section-head"><div><p class="kicker">IN THIS CATEGORY</p><h2>同类平台</h2></div><a class="section-link" href="{category_url(base, category)}">查看{label}</a></div>
      <div class="robot-grid grid">{''.join(card(item, base) for item in related)}</div>
    </div>
  </section>
</main>'''


def about():
    attribution = "".join(f'<li><strong>{esc(entry["alt"])}</strong> · {esc(entry["credit"])} · '
                          f'{external(entry["licenseUrl"], entry["license"])} · {external(entry["url"], "原始素材")}</li>'
                          for entry in ART.values())
    return f'''
<main id="main">
  <section class="hero catalog-hero" data-enter>
    <div class="wrap catalog-hero__inner">
      <div><p class="kicker">ABOUT THE INDEX</p><h1>资料口径</h1></div>
      <p>这份图鉴收录公开资料可核实、适合学习或开发的具身智能机器人本体。</p>
    </div>
  </section>
  <section class="detail-section">
    <div class="wrap detail-layout">
      <div><p class="kicker">EDITORIAL POLICY</p><h2>如何读条目</h2></div>
      <div class="about-copy">
        <h3>收录范围</h3><p>根据科研论文、开放数据、开发生态和公开产品资料选择代表平台。半尺寸人形指紧凑型双足。固定或装在轮式底座的双臂系统归入双臂。轮足组要求轮子是腿端或多模态腿部配置的一部分。</p>
        <h3>时间与版本</h3><p>公开时间可能对应首次官宣、论文发布或商售，条目单列事件类型。规格按官方版本或学术平台记录。对渠道配置名称和用户自组构型，标明其对应关系的证据情况。</p>
        <h3>参数口径</h3><p>自由度、单臂载荷、整机载荷分别依来源定义。关节与夹爪、手指是否计入，以及峰值与额定值，在来源能区分时分别标注。</p>
        <h3>实机与仿真</h3><p>开发资源列出适用的型号、格式及项目维护方。同一家族不同硬件版的模型、固件和接口可能有差异。资源链接存在表示找到了可核实入口，具体权限、控制模式、授权和仿真效果以来源为准。</p>
        <h3>资料入口</h3><p>{external("https://robotic-transformer-x.github.io/", "Open X-Embodiment")} · {external("https://huggingface.co/docs/lerobot/main/api/robots", "LeRobot")} · {external("https://github.com/google-deepmind/mujoco_menagerie", "MuJoCo Menagerie")}</p>
        <p>{external(REPO + "/blob/main/data/README.md", "查看原始数据与字段说明")}</p>
      </div>
    </div>
  </section>
  <section class="detail-section" id="media">
    <div class="wrap detail-layout">
      <div><p class="kicker">VISUAL SOURCES</p><h2>图像来源</h2></div>
      <div class="about-copy"><p>图鉴使用上游仿真项目的模型图，以及原厂模型的独立渲染。每幅图的构型、来源和许可列在下方。</p><ul class="credits">{attribution}</ul></div>
    </div>
  </section>
</main>'''


def build(check=False):
    global ART
    ART = json.loads((DATA / "media.json").read_text())
    for key, asset in ART.items():
        assert (DOCS / "assets/media" / asset["file"]).is_file(), key
        assert url_ok(asset["url"]) and url_ok(asset["licenseUrl"]), key
    rows = read_catalog()
    assert set(CATEGORIES) == {row["category"] for row in rows}, "All six categories need records"
    assert set(FEATURED) <= {row["id"] for row in rows}, "A featured model is missing"
    write("index.html", page(TITLE, "具身智能机器人本体图鉴。查询六类本体的版本、规格、开发接口、仿真资产与实机数据。", "", "./", "home", home(rows), moment=True), check)
    write("catalog/index.html", page(f"本体目录 | {TITLE}", "按形态、关键词、SDK 和仿真资源筛选机器人平台。", "catalog/", "../", "catalog", catalog(rows)), check)
    write("about/index.html", page(f"资料口径 | {TITLE}", "机型收录范围、时间与规格口径、图像来源。", "about/", "../", "about", about()), check)
    for row in rows:
        slug = row["id"]
        path = f"robots/{slug}/"
        write(path + "index.html", page(f'{row["name"]} | {TITLE}', row["summary"], path, "../../", "detail",
                                       robot_detail(row, rows), social=slug), check)
    old = set(DOCS.glob("robots/*/index.html")) - {DOCS / "robots" / row["id"] / "index.html" for row in rows}
    if old:
        raise RuntimeError(f"Remove obsolete generated routes: {', '.join(str(path.relative_to(ROOT)) for path in sorted(old))}")
    write("404.html", page(f"页面未找到 | {TITLE}", "返回机器人本体目录。", "404.html", ORIGIN, "error",
                          '<main id="main" class="wrap not-found"><h1>页面未找到</h1>' + button(ORIGIN + "catalog/", "返回本体目录") + '</main>'), check)
    print(f"{len(rows)} robots, {len(CATEGORIES)} categories, {len(ART)} images")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check data and confirm committed HTML matches the source")
    build(parser.parse_args().check)
