#!/usr/bin/env python3
"""Generate the GitHub Pages site from the independently sourced catalog records."""
import argparse
import json
import re
from html import escape
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
DATA = ROOT / "data"
ORIGIN = "https://chenxuh-autobot.github.io/REM-Robot_Embodiment_World/"
CATEGORIES = ("compact", "humanoid", "wheeled-humanoid", "arm", "bimanual", "quadruped", "wheeled")
CATEGORY_ORDER = {key: i for i, key in enumerate(CATEGORIES)}
STYLE_VERSION = sha256((DOCS / "assets/site.css").read_bytes()).hexdigest()[:10]
SCRIPT_VERSION = sha256((DOCS / "assets/site.js").read_bytes()).hexdigest()[:10]
PROFILE_SUFFIX = "-profiles.json"
OVERVIEW_KEYS = set("height weight dof use price production arm_payload reach repeatability endurance".split())
SPEC_KEYS = set("""
    height weight joint_dof dimensions arm_payload body_payload reach work_height repeatability
    walk_speed endurance max_torque end_effector base_drive terrain wheel_diameter wheel_torque
    protection lift compute ai_power sensors bus sdk ros2 torque_control policy_deploy urdf
    isaac_lab mujoco rl_training teleop_data
""".split())
KINDS = ("SDK", "仿真", "驱动", "文档", "数据", "论文", "硬件")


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
        assert date and re.fullmatch(r"\d{4}(?:-\d{2}(?:-\d{2})?)?", date), (slug, date)
        assert url_ok(row["release"]["url"]), slug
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
    def verify_fields(fields, keys, context):
        assert fields.keys() <= keys, (context, fields.keys() - keys)
        for key, item in fields.items():
            assert isinstance(item["value"], str) and item["value"].strip() and url_ok(item["url"]), (context, key)

    for slug, profile in profiles.items():
        assert profile["country"].strip() and profile["variants"], slug
        if profile.get("productUrl"):
            assert url_ok(profile["productUrl"]), slug
        verify_fields(profile["overview"], OVERVIEW_KEYS, slug)
        verify_fields(profile["common"], SPEC_KEYS, slug)
        model_ids = set()
        for model in profile["variants"]:
            key = model["id"]
            assert key not in model_ids and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key), (slug, key)
            assert model["name"].strip(), (slug, key)
            model_ids.add(key)
            verify_fields(model["fields"], SPEC_KEYS, (slug, key))
    return profiles


def write(path, contents, check):
    contents = re.sub(r"[ \t]+(?=\n)", "", contents)
    path = DOCS / path
    if check:
        assert path.is_file() and path.read_text() == contents, f"Generated file differs: {path.relative_to(ROOT)}"
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents)


EN = json.loads((DATA / "i18n/en.json").read_text())
MAKERS = {
    "agibot": "AGIBOT", "booster": "Booster Robotics", "unitree": "Unitree",
    "noetix": "Noetix Robotics", "engineai": "ENGINEAI", "fourier": "Fourier",
    "galbot": "Galbot", "xiaomi": "Xiaomi", "dobot": "DOBOT", "limx": "LimX Dynamics",
    "xpeng": "XPENG", "ubtech": "UBTECH", "deep": "DEEP Robotics", "franka": "Franka Robotics",
    "xhumanoid": "X-Humanoid", "piper": "AgileX Robotics", "cobot": "AgileX Robotics",
    "so": "The Robot Studio × Hugging Face", "bd": "Boston Dynamics",
}
NAMES = {
    "agibot-x2":"X2", "agibot-a2":"A2", "agibot-a3":"A3", "noetix-bumi":"Bumi",
    "galbot-et1":"ET1", "galbot-g1":"G1", "galbot-s1":"S1", "xiaomi-cyberone":"CyberOne",
    "xhumanoid-tienkung3":"Tien Kung 3.0", "agibot-genie-g1":"Genie G1",
    "agibot-genie-g1-max":"Genie G1 MAX", "agibot-genie-g2":"Genie G2",
}
FEATURED = ['unitree-g1', 'unitree-as2', 'piper', 'bd-atlas', 'agibot-x2', 'franka-fr3',
            'booster-t1', 'unitree-h2', 'galbot-et1', 'spot', 'openarm', 'agibot-genie-g2']


def pair(s):
    if not re.search('[一-鿿]', s):
        return [s, s]
    assert s in EN and EN[s].strip() and not re.search('[一-鿿]', EN[s]), s
    return [EN[s], s]


def normalize(row, profile, media):
    slug = row['id']
    maker = MAKERS.get(slug.split('-')[0], row['maker'])
    name = row.get('short_name',row['name'])
    english = NAMES.get(slug, name)
    assert not re.search('[一-鿿]', maker + english)
    sources = []
    def cite(url):
        assert url_ok(url), (slug,url)
        if url not in sources:
            sources.append(url)
        return sources.index(url) + 1

    def values(fields):
        return {key: [*pair(item['value']), cite(item['url'])] for key,item in fields.items()}

    official = [[*pair(x['title']),cite(x['url'])] for x in row['official']]
    release = row['release']
    event = [*pair(release['meaning']),cite(release['url'])]
    overview = values(profile['overview'])
    common = values(profile['common'])
    models = []
    for model in profile['variants']:
        fields = values(model['fields'])
        # A family range is never silently copied into an individual configuration.
        if len(profile['variants']) == 1:
            for key in ('height','weight','reach','repeatability','dimensions','endurance','walk_speed'):
                if key in overview and key not in common and key not in fields and not (key=='height' and row['category']=='arm'):
                    fields[key] = overview[key]
        entry = dict(id=model['id'], name=pair(model['name']), fields=fields)
        if 'predecessor' in model:
            prior = model['predecessor']
            assert prior != model['id'] and any(m['id']==prior for m in profile['variants'])
            entry.update(prior=prior, change=pair(model['change']))
        assert common or fields
        models.append(entry)
    resources = [dict(kind=item['kind'], title=pair(item['title']), scope=pair(item['scope']),
                      ref=cite(item['url'])) for item in row['resources']]
    return dict(id=slug,name=[english,name],maker=[maker,row['maker_zh']],country=pair(profile['country']),
                tags=[row['name'],row['maker'],*row['tags']],category=row['category'],date=release['date'],
                event=event,summary=pair(row['summary']),official=official,product=cite(profile['productUrl']),
                overview=overview,common=common,models=models,resources=resources,notes=list(map(pair,row['notes'])),
                sources=sources,photo=media['file'],credit=media['credit'],imageUrl=media['url'])


def fallback(items, base, robot):
    if not robot:
        return '<h1>Robot Embodiment Catalog</h1><ul>' + ''.join(
            f'<li><a href="{base}robots/{r["id"]}/">{esc(r["maker"][0])} · {esc(r["name"][0])}</a></li>'
            for r in items) + '</ul>'
    body = f'<a href="{base}">Catalog</a><h1>{esc(robot["name"][0])}</h1><p>{esc(robot["summary"][0])}</p>'
    for m in robot['models']:
        body += '<h2>'+esc(m['name'][0])+'</h2><dl>'
        for key,value in (robot['common'] | m['fields']).items():
            body += f'<dt>{esc(key.replace("_"," "))}</dt><dd><a href="{esc(robot["sources"][value[2]-1])}">{esc(value[0])}</a></dd>'
        body += '</dl>'
    return body


def build(check=False):
    rows = read_catalog()
    profiles = read_profiles(rows)
    media = json.loads((DATA / 'media.json').read_text())
    items = []
    for row in rows:
        slug = row['id']
        photo = media[slug]
        assert (DOCS/'assets/media'/photo['file']).is_file() and url_ok(photo['url'])
        assert photo['width']>0 and photo['height']>0 and photo['alt'] and photo['credit']
        assert photo.get('rights') or (photo['license'] and url_ok(photo['licenseUrl']))
        items.append(normalize(row, profiles[slug], photo))
    assert {item["category"] for item in items} == set(CATEGORIES)
    assert (DOCS / "assets/media/g1-catalog.png").is_file()
    items.sort(key=lambda r: FEATURED.index(r['id']) if r['id'] in FEATURED else len(FEATURED))
    catalog = 'window.REM = ' + json.dumps(items, ensure_ascii=False, separators=(',',':')) + ';\n'
    version = sha256(catalog.encode()).hexdigest()[:10]
    write('assets/catalog.js',catalog,check)

    def route(path, mode, title, robot=None):
        base = ORIGIN if mode=='error' else '../'*path.count('/') or './'
        text = robot['summary'][0] if robot else 'Compare robot hardware, model configurations and research resources with links to original sources.'
        photo = robot['photo'] if robot else 'g1-catalog.png'
        slug = robot['id'] if robot else ''
        write(path if mode=='error' else path+'index.html',f'''<!doctype html>
<html lang="en" data-type="software" data-motion data-radius="soft">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | REM</title>
<meta name="description" content="{esc(text)}">
<meta name="theme-color" content="#ffffff">
<meta name="page-type" content="software">
<meta name="site-kind" content="software">
<meta property="og:title" content="{esc(title)} | REM">
<meta property="og:description" content="{esc(text)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{ORIGIN}{path}">
<meta property="og:image" content="{ORIGIN}assets/media/{photo}">
<link rel="canonical" href="{ORIGIN}{path}">
<link rel="icon" href="{base}assets/rem.svg">
<link rel="preload" href="{base}assets/fonts/geist.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}assets/taste/motion.css">
<link rel="stylesheet" href="{base}assets/site.css?v={STYLE_VERSION}">
<script>document.documentElement.classList.add('m-enter');setTimeout(()=>document.documentElement.classList.add('m-enter-done'),700)</script>
<script defer src="{base}assets/catalog.js?v={version}"></script>
<script defer src="{base}assets/site.js?v={SCRIPT_VERSION}"></script>
<script type="module" src="{base}assets/taste/motion.js"></script>
</head>
<body data-base="{base}" data-mode="{mode}" data-robot="{slug}">
<a href="#main" class="skip">Skip to content</a>
<header class="nav"></header>
<main id="main"><noscript>{fallback(items,base,robot)}</noscript></main>
<footer class="closing"></footer>
<div id="toast" role="status"></div>
</body>
</html>
''',check)

    for path in ('','catalog/'):
        route(path,'catalog','Robot Embodiment Catalog')
    route('compare/','compare','Compare models')
    route('about/','guide','Reading guide')
    route('404.html','error','Page not found')
    for r in items:
        route(f'robots/{r["id"]}/','detail',r['maker'][0]+' · '+r['name'][0],r)
    assert not set(DOCS.glob('robots/*/index.html')) - {DOCS/'robots'/r['id']/'index.html' for r in items}
    print(f"{len(items)} platforms, {sum(len(r['models']) for r in items)} configurations, {len(CATEGORIES)} categories")


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    build(parser.parse_args().check)
