#!/usr/bin/env python3
"""Generate the GitHub Pages site from the independently sourced catalog records."""
import argparse
import json
import re
from collections import Counter
from html import escape
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
DATA = ROOT / "data"
TITLE = "REM-Robot_Embodiment_World"
REPO = "https://github.com/chenxuh-autobot/REM-Robot_Embodiment_World"
ORIGIN = "https://chenxuh-autobot.github.io/REM-Robot_Embodiment_World/"
CATEGORIES = {
    "compact": ("半尺寸人形", "COMPACT HUMANOIDS", "紧凑双足、教学与全身控制", "agibot-x2"),
    "humanoid": ("全尺寸人形", "FULL-SIZE HUMANOIDS", "成人尺度的全身动力学与操作", "unitree-h1"),
    "wheeled-humanoid": ("轮式人形", "WHEELED HUMANOIDS", "轮式底盘上的人形操作与数据采集", "unitree-g1-d"),
    "arm": ("单臂机械臂", "SINGLE ARMS", "桌面采数、冗余逆解与力控", "franka-fr3"),
    "bimanual": ("双臂机械臂", "BIMANUAL SYSTEMS", "主从遥操作、双手协作与移动操作", "aloha-2"),
    "quadruped": ("四足机器人", "QUADRUPEDS", "多足接触、步态与巡检", "unitree-go2"),
    "wheeled": ("轮足机器人", "WHEEL-LEGGED", "轮式移动与腿式越障", "unitree-go2-w"),
}
CATEGORY_ORDER = {key: i for i, key in enumerate(CATEGORIES)}
HERO_IMAGE = "embodiment-lab.webp"
HERO_IMAGE_SMALL = "embodiment-lab-704.webp"
HERO_LEAD = "追求小而精，涵盖具身智能业界和学界常见本体硬件，包含发布时间、本体参数、型号、开发接口、仿真资产和实机数据。"
STYLE_VERSION = sha256((DOCS / "assets/site.css").read_bytes()).hexdigest()[:10]
SCRIPT_VERSION = sha256((DOCS / "assets/site.js").read_bytes()).hexdigest()[:10]
PROFILE_SUFFIX = "-profiles.json"
OVERVIEW_FIELDS = (
    ("height", "整机高度"), ("dof", "整机自由度"), ("weight", "整机重量"),
    ("use", "应用场景"), ("price", "本体售价"), ("production", "量产情况"),
)
# Shared field sets make entries comparable within the same embodiment family.
OVERVIEW_STANDARDS = {
    "humanoid": (("height", "整机高度"), ("weight", "整机重量"), ("dof", "整机自由度"), ("arm_payload", "单臂负载"), ("walk_speed", "行走速度"), ("endurance", "续航时间"), ("use", "应用场景")),
    "arm": (("dof", "操作臂自由度"), ("arm_payload", "单臂负载"), ("reach", "工作半径／空间"), ("repeatability", "重复定位精度"), ("weight", "本体重量"), ("use", "应用场景")),
    "wheeled-humanoid": (("dof", "整机自由度"), ("arm_payload", "单臂负载"), ("work_height", "作业高度"), ("base_drive", "底盘形式"), ("walk_speed", "移动速度"), ("endurance", "续航与补能"), ("use", "应用场景")),
    "quadruped": (("weight", "整机重量"), ("body_payload", "整机负载"), ("walk_speed", "行走速度"), ("endurance", "续航时间"), ("dimensions", "本体尺寸"), ("use", "应用场景")),
    "wheeled": (("weight", "整机重量"), ("body_payload", "整机负载"), ("wheel_diameter", "轮径／轮胎"), ("walk_speed", "移动速度"), ("endurance", "续航时间"), ("dimensions", "本体尺寸"), ("use", "应用场景")),
}
OVERVIEW_STANDARDS["compact"] = OVERVIEW_STANDARDS["humanoid"]
OVERVIEW_STANDARDS["bimanual"] = OVERVIEW_STANDARDS["arm"]
SPEC_GROUPS = (
    ("机械性能", (
        ("joint_dof", "关节自由度"), ("max_torque", "最大关节扭矩"),
        ("arm_payload", "单臂负载"), ("walk_speed", "行走速度"), ("endurance", "续航时间"),
    )),
    ("硬件配置", (
        ("compute", "计算平台"), ("ai_power", "AI 算力"),
        ("sensors", "传感器配置"), ("bus", "通信总线"),
    )),
    ("开发能力", (
        ("sdk", "SDK 开放程度"), ("ros2", "ROS 2 支持"), ("torque_control", "底层力矩控制"),
        ("policy_deploy", "自定义 Policy 部署"), ("urdf", "URDF 模型"),
        ("isaac_lab", "Isaac Lab 支持"), ("mujoco", "MuJoCo 支持"),
        ("rl_training", "RL 训练代码"), ("teleop_data", "遥操作及数据采集"),
    )),
)
DEVELOPMENT_FIELDS = SPEC_GROUPS[2][1]
COMPUTING_FIELDS = SPEC_GROUPS[1][1]
PARAMETER_STANDARDS = {
    "humanoid": (
        ("运动与操作", (("joint_dof", "关节自由度"), ("max_torque", "最大关节扭矩"), ("arm_payload", "单臂负载"), ("walk_speed", "行走速度"), ("endurance", "续航时间"))),
        ("硬件配置", COMPUTING_FIELDS), ("开发能力", DEVELOPMENT_FIELDS),
    ),
    "arm": (
        ("机械臂性能", (("joint_dof", "关节自由度"), ("arm_payload", "末端负载"), ("reach", "工作半径"), ("repeatability", "重复定位精度"), ("max_torque", "关节扭矩"), ("walk_speed", "运动速度"), ("weight", "机械臂重量"))),
        ("控制与硬件", (("compute", "控制计算平台"), ("sensors", "力觉与视觉传感"), ("bus", "控制与通信接口"), ("endurance", "供电方式"), ("end_effector", "末端执行器"))),
        ("开发能力", DEVELOPMENT_FIELDS),
    ),
    "bimanual": (
        ("双臂与工作空间", (("joint_dof", "双臂自由度"), ("arm_payload", "单臂负载"), ("reach", "工作空间／臂展"), ("repeatability", "重复定位精度"), ("max_torque", "关节扭矩"), ("dimensions", "工作站尺寸"), ("weight", "整机重量"))),
        ("底盘与采集硬件", (("base_drive", "底盘形式"), ("walk_speed", "底盘速度"), ("endurance", "供电与续航"), ("compute", "计算平台"), ("sensors", "相机与传感器"), ("bus", "控制与通信接口"), ("end_effector", "夹爪／末端"))),
        ("开发与遥操作", DEVELOPMENT_FIELDS),
    ),
    "wheeled-humanoid": (
        ("上身操作", (("joint_dof", "全身／双臂自由度"), ("arm_payload", "单臂负载"), ("max_torque", "关节扭矩"), ("work_height", "作业高度"), ("end_effector", "末端执行器"))),
        ("移动底盘", (("base_drive", "底盘与驱动"), ("walk_speed", "移动速度"), ("endurance", "续航与补能"), ("body_payload", "整机负载"))),
        ("感知与计算", COMPUTING_FIELDS), ("开发能力", DEVELOPMENT_FIELDS),
    ),
    "quadruped": (
        ("足式运动", (("joint_dof", "腿部自由度"), ("max_torque", "最大关节扭矩"), ("walk_speed", "行走速度"), ("terrain", "地形通过能力"), ("step_height", "越障高度"), ("max_slope", "爬坡角度"), ("protection", "防护等级"), ("endurance", "续航时间"), ("body_payload", "整机负载"), ("dimensions", "本体尺寸"), ("weight", "整机重量"))),
        ("感知与计算", COMPUTING_FIELDS), ("开发能力", DEVELOPMENT_FIELDS),
    ),
    "wheeled": (
        ("轮足运动", (("joint_dof", "腿部与轮轴自由度"), ("max_torque", "腿部关节扭矩"), ("wheel_torque", "轮端扭矩"), ("wheel_diameter", "轮径／轮胎"), ("walk_speed", "轮足移动速度"), ("terrain", "越障能力"), ("step_height", "越障高度"), ("max_slope", "爬坡角度"), ("protection", "防护等级"), ("ground_clearance", "离地间隙"), ("body_payload", "整机负载"), ("endurance", "续航时间"), ("dimensions", "本体尺寸"), ("weight", "整机重量"))),
        ("感知与计算", COMPUTING_FIELDS), ("开发能力", DEVELOPMENT_FIELDS),
    ),
}
PARAMETER_STANDARDS["compact"] = PARAMETER_STANDARDS["humanoid"]
UNKNOWN_SPEC = "暂无可核实的公开资料"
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
    records = [row for path in sorted(DATA.glob("*.json")) if path.name != "media.json" and not path.name.endswith(PROFILE_SUFFIX)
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


def read_profiles(rows):
    profiles = {}
    for path in sorted(DATA.glob(f"*{PROFILE_SUFFIX}")):
        entries = json.loads(path.read_text())
        assert not profiles.keys() & entries.keys(), f"Duplicate profiles in {path.name}"
        profiles.update(entries)
    platform_ids = {row["id"] for row in rows}
    assert set(profiles) == platform_ids, (platform_ids - profiles.keys(), profiles.keys() - platform_ids)
    overview_keys = set(dict(OVERVIEW_FIELDS)) | {key for fields in OVERVIEW_STANDARDS.values() for key, _ in fields}
    spec_keys = {key for groups in PARAMETER_STANDARDS.values() for _, fields in groups for key, _ in fields}
    spec_keys.update(("arm_payload", "reach"))  # Optional mounted arm fields on mobile bases.

    def verify_fields(fields, keys, context):
        assert fields.keys() <= keys, (context, fields.keys() - keys)
        for key, item in fields.items():
            assert isinstance(item["value"], str) and item["value"].strip() and url_ok(item["url"]), (context, key)

    for slug, profile in profiles.items():
        assert profile["country"].strip() and profile["variants"], slug
        if profile.get("productUrl"):
            assert url_ok(profile["productUrl"]), slug
        verify_fields(profile["overview"], overview_keys, slug)
        verify_fields(profile["common"], spec_keys, slug)
        model_ids = set()
        for model in profile["variants"]:
            key = model["id"]
            assert key not in model_ids and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key), (slug, key)
            assert model["name"].strip(), (slug, key)
            model_ids.add(key)
            verify_fields(model["fields"], spec_keys, (slug, key))
    return profiles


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


def display_name(row):
    return row.get("short_name", row["name"])


def display_maker(row):
    return row.get("maker_zh", row["maker"])


def icon(name):
    # CSS draws the small functional icons, keeping content images separate.
    return f'<span class="icon icon--{name}" aria-hidden="true"></span>'


def picture(slug, base, *, css="", eager=False):
    img = ART[slug]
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


def page(title, description, path, base, active, body, *, social=None, moment=False):
    canonical = ORIGIN + path
    social_file = ART[social]["file"] if social else HERO_IMAGE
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
<link rel="stylesheet" href="{base}assets/site.css?v={STYLE_VERSION}">
<script>document.documentElement.classList.add('m-enter');setTimeout(()=>document.documentElement.classList.add('m-enter-done'),700)</script>
</head>
<body class="page--{active}">
{navigation(base, active)}
{body}
{footer(base)}
<script type="module" src="{base}assets/taste/motion.js"></script>
<script type="module" src="{base}assets/site.js?v={SCRIPT_VERSION}"></script>
{module}
</body>
</html>
'''


def card(row, base):
    slug = row["id"]
    category = row["category"]
    name = display_name(row)
    release = row["release"]["date"] or ""
    year = release[:4] if release else "日期待核实"
    kinds = set(res["kind"] for res in row["resources"])
    models = row.get("profile", {}).get("variants", ())
    names = dict.fromkeys((name, row["name"]))
    tokens = " ".join([slug, *names, display_maker(row), row["maker"], *CATEGORIES[category][:2], row["summary"],
                       *row["tags"], *(item["name"] for item in row["variants"] + list(models))])
    card_img = picture(slug, base, css="robot-card__image")
    return f'''
  <article class="robot-card card" data-robot data-id="{slug}" data-category="{category}" data-date="{release}" data-name="{esc(name)}" data-kinds="{esc(" ".join(kind for kind in ("SDK", "仿真") if kind in kinds))}" data-search="{esc(tokens)}">
    <a class="robot-card__link" href="{base}robots/{slug}/">
      <div class="robot-card__visual robot-card__visual--{category}">
        <span class="robot-card__category">{CATEGORIES[category][0]}</span>
        {card_img}
      </div>
      <div class="robot-card__body">
        <div class="robot-card__eyebrow"><span>{esc(display_maker(row))}</span><span>{year}</span></div>
        <h3>{esc(name)}</h3>
        <div class="robot-card__flags">{''.join(f'<span>{kind}</span>' for kind in ("SDK", "仿真") if kind in kinds)}</div>
      </div>
    </a>
  </article>'''


def home(rows):
    counts = Counter(row["category"] for row in rows)
    tiles = "".join(f'''
    <a class="category-tile card category-tile--{key}" href="{category_url("./", key)}">
      <div class="category-tile__art">{picture(model, "./", css="category-tile__img")}</div>
      <div class="category-tile__body">
        <span class="category-tile__kicker">{english}</span>
        <h3>{cn}</h3><p>{desc}</p>
        <span class="category-tile__count">{counts[key]} 个条目</span>
      </div>
    </a>''' for key, (cn, english, desc, model) in CATEGORIES.items())
    return f'''
<main id="main">
  <section class="hero home-hero" data-enter aria-labelledby="home-title">
    <div class="wrap hero__wrap">
      <div class="hero__copy hero-text">
        <p class="kicker hero__eyebrow"><span></span> ROBOT EMBODIMENT WORLD</p>
        <h1 id="home-title">机器人<span>本体世界</span></h1>
        <p class="hero__lead">{HERO_LEAD}</p>
        <div class="btn-row">{button("./catalog/", "浏览机型")}{button("#categories", "按形态查找", False)}</div>
        <dl class="hero__facts">
          <div><dt>本体类别</dt><dd>{len(CATEGORIES):02}</dd></div>
          <div><dt>共收录本体</dt><dd>{len(rows):02}</dd></div>
          <div><dt>目录更新</dt><dd class="date">2026.11</dd></div>
        </dl>
      </div>
      <div class="hero__stage" data-visual>
        <img class="hero__image" src="./assets/media/{HERO_IMAGE}" srcset="./assets/media/{HERO_IMAGE_SMALL} 704w, ./assets/media/{HERO_IMAGE} 1402w" sizes="(max-width: 650px) calc(100vw - 36px), (max-width: 1440px) 45vw, 628px" alt="AI 生成的机器人实验室概念图，包含人形机器人、轮足机器人和机械臂" width="1402" height="1122" fetchpriority="high">
      </div>
    </div>
  </section>
  <section id="categories" class="home-categories">
    <div class="wrap">
      <div class="section-head"><div><p class="kicker">EMBODIMENTS</p><h2>按本体形态浏览</h2></div></div>
      <div class="category-grid grid">{tiles}</div>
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


def overview_fact(profile, key):
    """Use a family summary when available; never pass one variant off as all."""
    if key in profile["overview"]:
        return profile["overview"][key]
    source_key = "joint_dof" if key == "dof" else key
    facts = [(profile["common"] | model["fields"]).get(source_key) for model in profile["variants"]]
    known = [fact for fact in facts if fact]
    if not known:
        return None
    if len(known) == len(facts) and len({fact["value"] for fact in known}) == 1:
        return known[0]
    return {"value": "按型号区分，查看本体参数", "url": "#specifications"}


def product_overview(profile, category):
    stats = []
    for key, label in OVERVIEW_STANDARDS[category]:
        fact = overview_fact(profile, key)
        if fact and fact["url"].startswith("#"):
            value = f'<a class="overview-value" href="{fact["url"]}">{esc(fact["value"])}</a>'
        else:
            value = (external(fact["url"], fact["value"], "overview-value") if fact
                     else f'<span class="dim">{UNKNOWN_SPEC}</span>')
        stats.append(f'<div class="overview-item"><dt>{label}</dt><dd>{value}</dd></div>')
    procurement = []
    for key, label in (("price", "公开售价"), ("production", "供货情况")):
        fact = profile["overview"].get(key)
        if fact:
            procurement.append(f'<p>{label} · {external(fact["url"], fact["value"])}</p>')
    purchasing = ('<details class="overview-purchasing"><summary>售价与供货参考</summary>' + "".join(procurement) + '</details>') if procurement else ""
    return f'<dl class="product-overview" aria-label="整机概览">{"".join(stats)}</dl>{purchasing}'


def parameter_groups(fields, category):
    groups = []
    for title, metrics in PARAMETER_STANDARDS[category]:
        items = []
        if category == "quadruped" and title == "足式运动" and "reach" in fields:
            metrics += (("reach", "扩展机械臂工作半径"),)
        if category == "quadruped" and title == "足式运动" and "arm_payload" in fields and "机械臂" in fields["arm_payload"]["value"] and "不适用" not in fields["arm_payload"]["value"]:
            metrics += (("arm_payload", "扩展机械臂负载"),)
        for key, label in metrics:
            fact = fields.get(key)
            value = esc(fact["value"]) if fact else f'<span class="dim">{UNKNOWN_SPEC}</span>'
            source = external(fact["url"], "来源") if fact else ""
            items.append(f'<div class="spec-row"><dt>{label}</dt><dd>{value}</dd><dd class="spec-ref">{source}</dd></div>')
        groups.append(f'<div class="parameter-group"><h4>{title}</h4><dl class="spec-list">{"".join(items)}</dl></div>')
    return "".join(groups)


def product_parameters(profile, category):
    models = profile["variants"]
    options = "".join(f'<option value="{model["id"]}">{esc(model["name"])}</option>' for model in models)
    controls = (f'<div class="model-picker" data-model-controls hidden><label for="model-select">型号</label>'
                f'<select id="model-select" data-model-select>{options}</select></div>' if len(models) > 1 else "")
    panels = "".join(f'<section class="model-panel" data-model-panel="{model["id"]}" aria-label="{esc(model["name"])}">'
                     f'<h3 class="model-panel__name">{esc(model["name"])}</h3>'
                     f'{parameter_groups(profile["common"] | model["fields"], category)}</section>' for model in models)
    return f'''
  <section id="specifications" class="detail-section" data-model-specs>
    <div class="wrap">
      <div class="section-head parameter-head">
        <div><p class="kicker">SPECIFICATIONS</p><h2>本体参数</h2></div>{controls}
      </div>
      {panels}
    </div>
  </section>'''


def resource_group(row, kind):
    entries = [res for res in row["resources"] if res["kind"] == kind]
    if not entries and kind not in ("SDK", "仿真"):
        return ""
    links = (''.join(f'<li>{external(res["url"], res["title"], "resource-title")}<p>{esc(res["scope"])}</p></li>' for res in entries)
             if entries else '<li class="dim">暂未找到可核实的公开入口。</li>')
    return f'<section class="resource-group"><h3>{kind}</h3><p>{KIND_DESCRIPTIONS[kind]}</p><ul>{links}</ul></section>'


def robot_detail(row, rows, profile):
    base = "../../"
    slug = row["id"]
    category = row["category"]
    label, english, *_ = CATEGORIES[category]
    release = row["release"]
    date = f'<time datetime="{release["date"]}">{release["date"]}</time>' if release["date"] else "待核实"
    detail_img = picture(slug, base, css="detail-hero__img", eager=True)
    first_official = row["official"][0]
    hero_details = f'''
          <dl class="detail-meta">
            <div class="detail-meta__maker"><dt class="sr-only">生产公司</dt><dd>{esc(display_maker(row))}</dd></div>
            <div><dt>所属国家</dt><dd>{esc(profile["country"])}</dd></div>
            <div><dt>发布时间</dt><dd>{date}</dd></div>
          </dl>
          <div class="btn-row">{external(profile.get("productUrl") or first_official["url"], "访问产品官网", "btn btn--primary")}{button("#resources", "查看开发资源", False)}</div>'''
    overview = product_overview(profile, category)
    parameters = product_parameters(profile, category)
    release_source = f'<li>{external(release["url"], "发布资料")}</li>' if release["url"] else ""

    related = [item for item in rows if item["category"] == category and item["id"] != slug][:3]
    return f'''
<main id="main">
  <section class="hero detail-hero product-hero" data-enter>
    <div class="wrap">
      <nav class="breadcrumb" aria-label="面包屑"><a href="{base}catalog/">本体目录</a><span aria-hidden="true">/</span><a href="{category_url(base, category)}">{label}</a></nav>
      <div class="detail-hero__grid">
        <div class="detail-hero__copy">
          <p class="kicker">{english}</p><h1>{esc(display_name(row))}</h1>
          {hero_details}
        </div>
        <div class="detail-hero__art detail-hero__art--{category}" data-visual>{detail_img}</div>
      </div>
      {overview}
    </div>
  </section>
  <nav class="section-nav" aria-label="机型详情导航"><div class="wrap"><a href="#specifications">本体参数</a><a href="#resources">开发资源</a><a href="#notes">开发笔记</a></div></nav>
  {parameters}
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
        <h3>官方资料</h3><ul class="official-list">{release_source}{''.join(f'<li>{external(item["url"], item["title"])}</li>' for item in row["official"])}</ul>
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


def image_credit(entry):
    attribution = [f'<strong>{esc(entry["alt"])}</strong>', esc(entry["credit"])]
    if entry.get("licenseUrl"):
        attribution.append(external(entry["licenseUrl"], entry["license"]))
    elif entry.get("rights"):
        attribution.append(esc(entry["rights"]))
    attribution.append(external(entry["url"], "原始素材"))
    return f'<li>{" · ".join(attribution)}</li>'


def about():
    attribution = "".join(image_credit(entry) for entry in ART.values())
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
        <h3>收录范围</h3><p>根据科研论文、开放数据、开发生态和公开产品资料选择代表平台。半尺寸人形指紧凑型双足。采用轮式底盘的人形上半身平台归入轮式人形，同一产品家族的固定底座配置一并列出。双臂组收录桌面、固定式与移动双臂操作系统。轮足组的轮子是腿部结构的一部分。</p>
        <h3>时间与版本</h3><p>发布时间可能对应首次官宣、论文发布或商售，具体事件见条目发布资料。条目的首屏概览汇总同家族本体，选择型号后可查看适用的参数与开发接口。价格和量产进展按公开来源标注。</p>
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
      <div class="about-copy"><p>首页配图由 ImageGen 创作，展示虚构的机器人实验室。机型配图来自厂商产品素材或项目团队公开的实机画面。各图的来源及权利信息见下方。</p><ul class="credits">{attribution}</ul></div>
    </div>
  </section>
</main>'''


def build(check=False):
    global ART
    ART = json.loads((DATA / "media.json").read_text())
    for key, asset in ART.items():
        assert (DOCS / "assets/media" / asset["file"]).is_file(), key
        assert url_ok(asset["url"]), key
        assert asset["width"] > 0 and asset["height"] > 0 and asset["alt"] and asset["credit"], key
        if asset.get("licenseUrl"):
            assert asset.get("license") and url_ok(asset["licenseUrl"]), key
        else:
            assert asset.get("rights"), key
    rows = read_catalog()
    profiles = read_profiles(rows)
    assert set(CATEGORIES) == {row["category"] for row in rows}, "All categories need records"
    missing_images = {row["id"] for row in rows} - ART.keys()
    assert not missing_images, f"Robot images missing: {', '.join(sorted(missing_images))}"
    for slug in profiles:
        assert ART[slug].get("kind") in {"product-render", "official-photo"}, slug
    for row in rows:
        row["profile"] = profiles[row["id"]]
    assert all((DOCS / "assets/media" / file).is_file() for file in (HERO_IMAGE, HERO_IMAGE_SMALL)), "The homepage illustration is missing"
    write("index.html", page(TITLE, HERO_LEAD, "", "./", "home", home(rows), moment=True), check)
    write("catalog/index.html", page(f"本体目录 | {TITLE}", "按形态、关键词、SDK 和仿真资源筛选机器人平台。", "catalog/", "../", "catalog", catalog(rows)), check)
    write("about/index.html", page(f"资料口径 | {TITLE}", "机型收录范围、时间与规格口径、图像来源。", "about/", "../", "about", about()), check)
    for row in rows:
        slug = row["id"]
        path = f"robots/{slug}/"
        write(path + "index.html", page(f'{display_name(row)} | {TITLE}', row["summary"], path, "../../", "detail",
                                       robot_detail(row, rows, row["profile"]), social=slug), check)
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
