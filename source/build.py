"""Build both static editions with Python 3.10+. No network, dependencies or private inputs."""
from pathlib import Path
from html import escape

import json
import wave
from array import array
from sys import byteorder
from functools import lru_cache

from catalog import CATEGORIES, read_catalog

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://evret12.github.io'
EXHIBITS = {
    'humloom': ('Quantization|量化强度','Move each onset toward its nearest grid line. The hollow marks keep the original timing.|拖动滑块，让每个起音逐渐靠近网格线。空心标记保留原始时刻。', 100, 40),
    'splats': ('Viewing angle|观察角度','Rotate a synthetic bowl of points. Watch which parts of the rim move in front of the food.|旋转点云构成的碗，观察碗沿如何遮挡碗内的物体。', 360, 20),
    'airflow': ('Wind direction|风向','Switch wind direction for layout D. The calibrated model predicts 16 qualifying seats in both winds. CFD gives 18 across the railing and 8 along it. The white line marks the 15-seat target.|切换布局 D 的来风方向。校准模型在两种风向下都预测有 16 座达标。CFD 核验结果为垂直栏杆来风时 18 座、沿栏杆来风时 8 座。白线标出 15 座门槛。', 1, 0),
    'scoring': ('Scoring frame|评分帧','Scrub past the bounce at frame 12. A larger gap after contact can make a successful interception look like a miss.|拖动至第 12 帧的碰撞时刻，再继续向后看。碰撞后距离变远，成功拦截也可能被误判。', 20, 12),
    'pendulum': ('Frequency error|频率偏差','The two traces share a starting position. Change one frequency to see how a small error accumulates.|两条轨迹从相同位置出发。改变其中一条的频率，观察微小的误差如何累积。', 15, 5),
}
ICONS = {
    'search': '<circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/>',
    'arrow': '<path d="M3 12h17m-7-7 7 7-7 7"/>',
    'out': '<path d="M5 19 19 5M6 5h13v13"/>',
    'mail': '<rect x="2" y="4" width="20" height="16" rx="3"/><path d="m3 6 9 7 9-7"/>',
    'grid': '<path fill="currentColor" stroke="none" d="M3 3h7v7H3zm11 0h7v7h-7zM3 14h7v7H3zm11 0h7v7h-7z"/>',
    'list': '<path d="M3 5h18M3 12h18M3 19h18"/>',
    'world': '<circle cx="12" cy="12" r="9.5"/><ellipse cx="12" cy="12" rx="4.4" ry="9.5"/><path d="M3 12h18"/>',
    'swap': '<path d="M3 7h3c5 0 7 10 12 10h3m-4-4 4 4-4 4M3 17h3c1 0 2-.6 3-2m6-6c1-1.2 2-2 3-2h3m-4-4 4 4-4 4"/>',
    'git': '<path stroke="none" fill="currentColor" d="M12 1a11 11 0 0 0-3.5 21.4c.55.1.75-.23.75-.53v-2c-3.05.67-3.7-1.3-3.7-1.3-.5-1.27-1.22-1.61-1.22-1.61-.99-.68.08-.67.08-.67 1.1.07 1.68 1.12 1.68 1.12.98 1.68 2.57 1.2 3.2.92.1-.7.39-1.2.7-1.48-2.43-.28-4.98-1.2-4.98-5.42 0-1.2.42-2.19 1.13-2.96-.12-.27-.5-1.4.1-2.92 0 0 .91-.3 3.02 1.13a10.3 10.3 0 0 1 5.5 0c2.1-1.43 3.02-1.13 3.02-1.13.6 1.52.22 2.65.1 2.92.7.77 1.13 1.76 1.13 2.96 0 4.22-2.56 5.14-5 5.42.4.34.76 1 .76 2.05v3c0 .3.2.63.76.53A11 11 0 0 0 12 1"/>',
    'play': '<path fill="currentColor" stroke="none" d="M6 3.7a1 1 0 0 1 1.5-.85l13 8.3a1 1 0 0 1 0 1.7l-13 8.3A1 1 0 0 1 6 20.3Z"/>',
    'pause': '<path fill="currentColor" stroke="none" d="M5 4h5v16H5zM14 4h5v16h-5z"/>',
    'next': '<path fill="currentColor" stroke="none" d="M4 4v16l12-8zm13 0h2.5v16H17z"/>',
    'sound': '<path stroke-width="2.2" d="M2 10v4m4-8v12m4-15v18m4-14v10m4-12v14m4-9v4"/>',
}
FEATURED = ('sustech', 'airflow', 'cobbl', 'humloom', 'litho', 'listeners')


def icon(name, cls=''):
    return f'<svg class="icon {cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'

class Edition:
    """Keep language and project lookup local to a single rendering pass."""

    def __init__(self, catalog, zh):
        self.zh = zh
        self.base = '/zh' if zh else ''
        self.projects = [project.localized(zh) for project in catalog]
        self.items = {p['slug']: p for p in self.projects}
        self.featured = [self.items[slug] for slug in FEATURED]

    def trans(self, pair):
        return escape(pair.split('|')[self.zh])


def contact_links(trans):
    return f"""<div class="actions">
      <a class="solid" href="mailto:elton@linkscape.app">{icon('mail')}{trans('Email me|发邮件')}</a>
      <a class="github" href="https://github.com/evret12">{icon('git')}GitHub {icon('out')}</a>
    </div>"""

def write_if_changed(target, text):
    if target.is_file() and target.read_text(encoding='utf-8') == text:
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding='utf-8', newline='\n')


def page(edition, path, title, desc, body, kind):
    zh, base, trans = edition.zh, edition.base, edition.trans
    altpath=('' if zh else '/zh')+path
    locale='zh-CN' if zh else 'en'
    altlang='en' if zh else 'zh-CN'
    head=title+' — Dengshuo Liu' if kind!='home' else title
    pattern=path+'index.html' if path.endswith('/') else path
    target=ROOT/(base+pattern).lstrip('/')
    here=lambda k: ' aria-current="page"' if k==kind else ''
    html = f"""<!doctype html>
<html lang="{locale}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{head}</title>
  <meta name="description" content="{desc}">
  <meta name="theme-color" content="#fafafa">
  {'<meta name="robots" content="noindex">' if kind=='detail' and path.split('/')[-2] not in FEATURED else ''}
  <link rel="canonical" href="{ORIGIN}{base}{path}">
  <link rel="alternate" hreflang="{altlang}" href="{ORIGIN}{altpath}">
  <link rel="icon" href="/assets/mark.svg">
  <link rel="preload" href="/assets/fonts/dm-sans.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/site.css">
  <script defer src="/assets/site.js"></script>
  {'<script defer src="/assets/sculpture.js"></script>' if kind=='home' else ''}
  {'<script defer src="/assets/exhibit.js"></script>' if path.split('/')[-2] in EXHIBITS else ''}
  {'<script defer src="/assets/listen.js"></script><link rel="stylesheet" href="/assets/listen.css">' if path=='/work/cobbl/' else ''}
</head>
<body class="{kind}" id="top">
  <a class="skip" href="#main">{trans('Skip to content|跳到正文')}</a>
  <header class="shell">
    <a class="brand" href="{base}/" aria-label="{trans('evret12 · Dengshuo Liu, home|evret12 · Dengshuo Liu 首页')}"><img src="/assets/mark.svg" width="34" height="32" alt="">evret12</a>
    <nav aria-label="{trans('Main|主导航')}">
      <a href="{base}/#work">{trans('Work|项目')}</a>
      <a href="{base}/about/"{here('about')}>{trans('About|关于')}</a>
      <a href="{base}/cv.html"{here('cv')}>CV {icon('out')}</a>
      <a class="lang" href="{altpath}" hreflang="{altlang}" lang="{altlang}">{icon('world')}{'EN' if zh else '中文'}</a>
    </nav>
  </header>
  <main id="main" class="shell">{body}</main>
  <footer class="shell" id="contact">
    <div class="foot">
      <div><h2>{trans('Get in touch|联系我')}</h2>
        <a href="mailto:elton@linkscape.app">elton@linkscape.app</a>
        <a href="mailto:eltonlds@163.com">eltonlds@163.com</a>
        <a href="mailto:eltonliu0616@gmail.com">eltonliu0616@gmail.com</a>
      </div>
      <div class="social">
        <a href="https://github.com/evret12">GitHub {icon('out')}</a>
        <a href="https://www.instagram.com/evret12/">Instagram {icon('out')}</a>
        <span>Discord · evret12</span>
      </div>
    </div>
    <div class="end"><span>© 2027 Dengshuo Liu</span><a href="#top">{trans('Back to top|回到顶部')}{icon('arrow','up')}</a></div>
  </footer>
</body>
</html>
"""
    write_if_changed(target, '\n'.join(line.rstrip() for line in html.splitlines()) + '\n')

def art(p, eager=False):
    slug=p['slug']
    src=p['cover']
    loading='eager' if eager else 'lazy'
    return f'<div class="art {slug}" style="--transition:cover-{slug}"><img alt="" width="1152" height="720" loading="{loading}" src="{src}"></div>'

def card(p,i):
    return f"""<a class="card" id="project-{p['slug']}" href="{p['href']}" data-category="{p['cat']}" data-alternate="{p['alternate']}">
      {art(p,i<3)}
      <div class="caption">
        <h3>{p['title']}{icon('out')}</h3>
        <p>{p['short']}</p>
        <span class="credit">{p['status']}</span>
        <span class="tools" hidden>{p['stack']}</span>
      </div>
    </a>"""

def home(edition):
    trans, base, projects = edition.trans, edition.base, edition.featured
    desc=trans('I go by Elton. I’m a high school student in Shanghai. I lead math modeling teams, play keys and guitar, and build tools for musicians.|叫我 Elton 就好。我在上海读高中，带队参加数学建模比赛。我也在乐队弹键盘和吉他，给乐手写软件。')
    topics={k:t for k,t in CATEGORIES.items() if any(p['cat']==k for p in projects)}
    filters=''.join(f'<button type="button" aria-pressed="{str(k=="all").lower()}" data-filter="{k}">{trans(t)}</button>' for k,t in {'all':'All|全部',**topics}.items())
    cards='\n'.join(card(p,i) for i,p in enumerate(projects))
    body=f"""
    <section class="hero" aria-labelledby="name">
      <div class="bio">
        <p class="kicker">{trans('Mathematical modeling & music|数学建模与音乐')}</p>
        <h1 id="name">Dengshuo Liu<span>.</span></h1>
        <p class="intro">{desc}</p>{contact_links(trans)}
      </div>
      <div class="sculpture">
        <img id="still" loading="lazy" src="/assets/knot.webp" width="1480" height="968" alt="{trans('Blue point cloud in a trefoil knot|蓝色三叶结点云')}">
        <canvas id="cloud" width="1480" height="968" role="img" tabindex="0" hidden
          aria-label="{trans('Point cloud. Drag or use arrow keys to rotate.|点云雕塑，可拖动或用方向键旋转。')}"></canvas>
        <div class="figure-tools">
          <span class="hint">{trans('Drag to rotate|拖动旋转')}</span>
          <button type="button" id="reshape" hidden>
            <span class="a11y">{trans('Change point cloud shape|切换点云形态')}</span>
            <span aria-live="polite" id="shape">01</span> / 03 {icon('swap')}
          </button>
        </div>
      </div>
    </section>
    <div id="research"></div><div id="projects"></div>
    <section id="work" aria-labelledby="work-title">
      <div class="bar">
        <h2 id="work-title">{trans('Work|项目')}<sup id="count" aria-live="polite">{len(projects)}</sup></h2>
        <div class="filters" hidden>{filters}</div>
        <div class="views" hidden>
          <button type="button" aria-expanded="false" id="search-button" aria-controls="find" aria-label="{trans('Search work|搜索项目')}">{icon('search')}</button>
          <button type="button" aria-pressed="true" data-mode="grid" aria-label="{trans('Grid view|网格视图')}">{icon('grid')}</button>
          <button type="button" aria-pressed="false" data-mode="list" aria-label="{trans('List view|列表视图')}">{icon('list')}</button>
        </div>
      </div>
      <div id="find" hidden><input type="search" autocomplete="off" aria-label="{trans('Search titles, descriptions and tools|搜索标题、简介和工具')}" placeholder="{trans('Search titles, descriptions and tools…|搜索标题、简介和工具…')}"></div>
      <p id="empty" hidden>{trans('No matching projects.|没有匹配的项目。')} <button type="button" id="reset">{trans('Clear search and filters|清除搜索和筛选')}</button></p>
      <div id="gallery">{cards}</div>
    </section>
    <section class="more" id="experience">
      <h2>{trans('About me|关于我')}</h2>
      <p>{trans('I founded a physics debate club at school and co-founded TeensCreate, where student musicians share demos and put on shows.|我在学校创办了物理辩论社，也和朋友一起创办了 TeensCreate，让学生音乐人交流小样、一起演出。')}</p>
      <a class="inline" href="{base}/about/">{trans('Read more|更多经历')} {icon('arrow')}</a>
    </section>"""
    page(edition, '/',trans('Dengshuo Liu — Research & Projects|Dengshuo Liu — 研究与作品'),desc,body,'home')

def exhibit(slug, trans):
    if slug not in EXHIBITS:
        return ''
    note = ('Simulation results · 7.5 m domain · Dots show counts only|仿真结果 · 计算域高度 7.5 米 · 圆点仅表示数量'
            if slug=='airflow' else 'Illustration with synthetic data|使用合成数据的交互示意')
    label, help_text, maximum, start = EXHIBITS[slug]
    fallback = f'<section><h2>{trans("Layout D|布局 D")}</h2><p>{trans(help_text)}</p></section>' if slug=='airflow' else ''
    return f"""<noscript>{fallback}</noscript><section id="demo" hidden data-kind="{slug}">
        <h2>{trans('Try it|动手试试')}</h2>
        <div>
          <p>{trans(help_text)}</p>
          <div class="instrument">
            <canvas width="1440" height="520" aria-hidden="true"></canvas>
            <label for="parameter">{trans(label)} <output for="parameter"></output></label>
            <input id="parameter" type="range" min="0" max="{maximum}" value="{start}">
          </div>
          <small>{trans(note)}</small>
        </div>
      </section>"""

@lru_cache
def peaks(filename):
    # RMS envelope of each existing synthetic sound, scaled to its own peak.
    with wave.open(str(ROOT/'cobbl-shanghai'/'demo'/filename),'rb') as wav:
        assert wav.getsampwidth()==2 and wav.getnchannels()==1
        raw=array('h',wav.readframes(wav.getnframes()))
    if byteorder=='big':
        raw.byteswap()
    energy=[]
    for i in range(180):
        block=raw[len(raw)*i//180:len(raw)*(i+1)//180]
        energy.append(sum(x*x for x in block)/len(block))
    return [round(100*(x/max(energy))**.5) for x in energy]

def player(tr):
    places=[
        ('The Bund|外滩','Ship horns on the Huangpu|黄浦江上的汽笛'),
        ('Wukang Road|武康路','A bicycle bell under the plane trees|梧桐树下的自行车铃'),
        ('Century Park|世纪公园','Birdsong in the trees|林间鸟鸣')]
    tracks=[]
    manifest=json.loads((ROOT/'cobbl-shanghai/demo/manifest.json').read_text('utf-8'))
    for row, (place,title) in zip(manifest, places, strict=True):
        scene=row['id'].removeprefix('demo-')
        if not (ROOT/'assets'/'scenes'/(scene+'.webp')).is_file() or row['source']!='synthesis':
            raise ValueError(f'Check the sound and illustration for {scene}')
        tracks.append(dict(id=scene,place=tr(place),title=tr(title),duration=row['seconds'],
                           src='/cobbl-shanghai/demo/'+row['file'],wave=peaks(row['file'])))
    tabs=''.join(f'<button type="button" data-track="{i}" aria-pressed="{str(i==0).lower()}"><span>0{i+1}</span>{t["place"]}</button>' for i,t in enumerate(tracks))
    fallback=''.join(f'<li><a href="{t["src"]}">{t["place"]} · {t["title"]}</a></li>' for t in tracks)
    label=tr("Shanghai in sound|上海声景")
    text=f'<h2 id="place">{tracks[0]["place"]}</h2><p id="sound-title">{tracks[0]["title"]}</p>'
    return f"""
    <section class="listen" aria-label="{tr('Cobbl audio player|Cobbl 声景播放器')}">
      <div class="poster">
        <img class="scene" fetchpriority="high" src="/assets/scenes/bund.webp" width="2016" height="780" alt="">
        <div class="sleeve">
          <div class="tag">{icon('sound')} {label}</div>
          {text}
        </div>
        <div class="deck" hidden>
          <button type="button" class="play" aria-label="{tr('Play|播放')}">{icon('play','start')}{icon('pause','stop')}</button>
          <div class="now" aria-live="polite"><b id="track-name">{tracks[0]['place']}</b><small>{tr('Synthesized soundscape|合成声景')}</small></div>
          <div class="timeline">
            <canvas height="90" width="1400" aria-hidden="true"></canvas>
            <input type="range" min="0" max="{tracks[0]['duration']}" step="0.1" value="0" aria-label="{tr('Seek audio|播放进度')}">
          </div>
          <span class="clock"><span id="time">0:00</span> / <span id="duration">0:22</span></span>
          <div class="skip-track">
            <button type="button" id="prev" aria-label="{tr('Previous sound|上一段')}">{icon('next','left')}</button>
            <span class="index"><b id="number">01</b> / 03</span>
            <button type="button" id="next" aria-label="{tr('Next sound|下一段')}">{icon('next')}</button>
          </div>
        </div>
      </div>
      <audio preload="none" src="{tracks[0]['src']}"></audio>
      <div class="places" hidden>{tabs}</div>
      <div class="fallback"><p>{tr('Synthesized soundscapes|合成声景')}</p><ul>{fallback}</ul></div>
      <script type="application/json" id="tracks">{json.dumps(tracks,ensure_ascii=False,separators=(',',':'))}</script>
    </section>"""

def research_note(slug, tr):
    if slug=='sustech':
        title='Consequential Dynamic Markdown Pricing for Perishable Food Waste'
        role=tr('Co-first author · IEEE SusTech · Minor revisions requested|共同第一作者 · IEEE SusTech · 收到小修意见')
    elif slug=='airflow':
        title='Calibration and decision sensitivity in two-stage simulation screening'
        role=tr('Lead researcher and first author · Manuscript in preparation|研究负责人、第一作者 · 论文撰写中')
    else:
        return ''
    return f'<section><h2>{tr("Manuscript|论文")}</h2><div><p lang="en">{title}</p><div class="tech">{role}</div></div></section>'


def project_header(edition, p):
    tr=edition.trans
    if p['slug']=='cobbl':
        return f"""<div class="cobbl-head">
          <h1>Cobbl</h1>
          <p class="intro">{tr('Pick a place to hear one of three synthesized Shanghai soundscapes. You can add your own recording on the map.|选一个地点，听听三段合成的上海声景。你也可以打开地图，留下自己在上海录下的声音。')}</p>
        </div>"""
    return f"""<div class="project-head">
        <div>
          <p class="kicker">{p['category']} · {p['status']}</p>
          <h1>{p['title']}</h1>
          <p class="intro">{p['short']}</p>
          <div class="tech">{p['stack']}</div>
        </div>
        <figure>{art(p,True)}<figcaption>{tr('Project illustration|项目示意图')}</figcaption></figure>
      </div>"""


def detail(edition, p):
    tr, base, projects = edition.trans, edition.base, edition.featured
    slug=p['slug']
    next_item=projects[(FEATURED.index(slug)+1)%len(projects)] if slug in FEATURED else projects[0]
    sections=''.join(f'<section><h2>{tr(t)}</h2><p>{p[k]}</p></section>' +
                     (exhibit(slug, tr) if k=='method' else '') for k,t in
                     [('question','The question|问题'),('method','Approach|做法'),('limits','Findings & limits|结果与局限')])
    extra=''
    if slug=='cobbl':
        lang='zh' if edition.zh else 'en'
        website=f'https://cobbl.org/?lang={lang}'
        extra=player(tr)
        sections=f"""
        <section><h2>{tr('Explore Cobbl|继续探索')}</h2><div class="destinations">
          <a class="inline" href="{website}">{tr('Open the Shanghai sound map|打开上海声音地图')} {icon('out')}</a>
          <a class="inline" href="https://cobbl.org/lab/?lang={lang}">{tr('Compare two loops of the same tide|听辨实验 · 八秒潮声')} {icon('out')}</a>
          <a class="inline" href="{website}#upload">{tr('Add a recording of up to 30 seconds|上传一段 30 秒以内的录音')} {icon('out')}</a>
        </div></section>
        <section><h2>{tr('How it started|项目起点')}</h2><div>
          <p>{tr('I co-founded Cobbl at Tencent MTX and developed sound-mixing algorithms for our first Flutter prototype. Our team won Best Team in the Music Therapy track.|我和队友在腾讯 MTX 一起创立了 Cobbl。我负责第一版 Flutter 原型中的混音算法，团队获得了音乐疗愈赛道最佳团队奖。')}</p>
          <p>{p['method']}</p>
          <a class="inline" href="/cobbl-shanghai/">{tr('Find local recordings on the original map|去旧版地图找本机录音')} {icon('arrow')}</a>
        </div></section>"""
    body=f"""
    <a class="inline back" href="{base}/#{'project-'+slug if slug in FEATURED else 'work'}">{icon('arrow','left')}{tr('All work|全部项目')}</a>
    <article>
      {project_header(edition, p)}
      {extra}
      <div class="story">{sections}{research_note(slug,tr)}</div>
    </article>
    <a class="next" href="{next_item['href']}">
      <span>{tr('Next project|下一个项目')}</span>
      <strong>{next_item['title']} {icon('arrow')}</strong>
    </a>"""
    page(edition, '/work/'+p['slug']+'/',p['title'],p['short'],body,'detail')

def about(edition):
    trans, base, items = edition.trans, edition.base, edition.items
    sections=[
        ('Modeling|数学建模','I’ve been a math modeling team captain seven times. My favorite part is deciding what to measure. At LinkScape we asked how much carbon a supermarket saves by discounting food. To answer that, we had to ask what the shopper would have bought at full price.|我当过七次数学建模队长。做建模时，我最喜欢琢磨的是该量什么。比如在 LinkScape，我们想算超市把临期食品打折卖掉能减多少碳。算着算着，还得追问一句，如果没有折扣，顾客原本会买什么？',['sustech','airflow']),
        ('Music|音乐','I play keyboards and rhythm guitar. I co-founded TeensCreate so student musicians could trade demos and organize shows. With Neon Paradise, I helped put on benefit concerts at school. I also write software for the moment before there’s even a demo, when all I have is a tune I can hum.|我在乐队里弹键盘和节奏吉他。我和朋友一起创办了 TeensCreate，和其他学生音乐人交流小样、组织演出，也参与了 Neon Paradise 的校内公益演出。写 Humloom 则是为了更早的那一步，刚有一段旋律，手边没乐器，只能先哼下来。',['cobbl','humloom']),
        ('At school|在学校','I founded a physics debate club and mentor younger modeling teams. In a physics debate, you have to design an experiment, explain the results and defend your assumptions when another team questions them.|我在学校创办了物理辩论社，也指导低年级同学参加建模比赛。物理辩论有趣的地方在于，做完实验、解释完结果，对手还会追问，你凭什么这么假设？',[])]
    def links(slugs):
        return ''.join(f'<a class="inline" href="{items[k]["href"]}">{items[k]["title"]} {icon("out")}</a>' for k in slugs)
    rows=''.join(f'<section><h2>{trans(title)}</h2><div><p>{trans(copy)}</p><div class="related">{links(slugs)}</div></div></section>' for title,copy,slugs in sections)
    intro=trans('I’m Dengshuo Liu, a high school student in Shanghai. You can call me Elton.|我是 Dengshuo Liu，在上海读高中。叫我 Elton 就好。')
    page(edition, '/about/',trans('About|关于我'),intro,f"""
    <div class="about-head">
      <p class="kicker">{trans('About me|关于我')}</p>
      <h1>{intro}</h1>
      <a class="solid" href="{base}/cv.html">{trans('Curriculum vitae|个人简历')}{icon('out')}</a>
    </div>
    <div class="story">{rows}</div>""",'about')

def cv(edition):
    tr,items,base=edition.trans,edition.items,edition.base
    intro=tr('Shanghai · Mathematical modeling and music technology|上海高中生 · 数学建模与音乐技术')
    entries=[
        ('sustech','Consequential Dynamic Markdown Pricing for Perishable Food Waste','Co-first author · LinkScape · IEEE SusTech · Minor revisions requested|共同第一作者 · LinkScape · IEEE SusTech · 收到小修意见','Modeled how near-expiry discounts affect fresh purchases, profit and emissions using 2.44 million store–product–day observations from one retail chain.|利用一家连锁零售商的 244 万条零售记录，研究临期折扣对原价购买、利润和碳排放的影响。'),
        ('airflow','Outdoor cooling and CFD verification|户外降温与 CFD 验证','Lead researcher and first author · Manuscript in preparation|研究负责人、第一作者 · 论文撰写中','Screened 125,091 fan layouts for an 18-seat patio. Compared a fast zonal airflow model with OpenFOAM simulations under two wind directions.|为 18 座露台筛选 125,091 种风扇布局，在两种风向下对比分区气流模型与 OpenFOAM 仿真结果。'),
        ('cobbl','Cobbl','Co-founder and algorithm developer · Tencent MTX|联合创始人、算法开发 · 腾讯 MTX','Developed sound-mixing algorithms for the Flutter prototype. Our team won Best Team in the Music Therapy track. Cobbl now includes an interactive sound map of Shanghai.|负责 Flutter 原型中的混音算法，获音乐疗愈赛道最佳团队奖。Cobbl 现已推出上海互动声音地图。'),
        ('humloom','Humloom','Developer · C++ and JUCE|开发者 · C++ 与 JUCE','Built a Windows application and VST3 plug-in that turns humming and vocal percussion into editable MIDI.|开发 Windows 应用与 VST3 插件，把哼唱和口技转换为可编辑的 MIDI。')]
    rows=[f'<article><h3><a href="{items[s]["href"]}">{tr(label) if "|" in label else label} {icon("out")}</a></h3><small>{tr(role)}</small><p>{tr(text)}</p></article>' for s,label,role,text in entries]
    page(edition, '/cv.html',tr('Curriculum vitae|个人简历'),intro,f"""
    <div class="cvtop"><span class="kicker">{tr('Curriculum vitae|个人简历')}</span><button class="solid" id="print" hidden>{tr('Print / Save PDF|打印或保存 PDF')}</button></div>
    <h1>Dengshuo Liu</h1><p class="role">Elton · {intro}</p>
    <div class="emails"><a href="mailto:elton@linkscape.app">elton@linkscape.app</a><a href="{ORIGIN}{base}/">evret12.github.io</a><a href="https://github.com/evret12">github.com/evret12</a></div>
    <section><h2>{tr('Research|研究')}</h2>{''.join(rows[:2])}</section>
    <section><h2>{tr('Music & software|音乐与软件')}</h2>{''.join(rows[2:])}</section>
    <section><h2>{tr('Leadership & performance|团队与演出')}</h2>
    <p>{tr('Served seven times as a math modeling team captain and founded a physics debate club. Co-founded TeensCreate and Neon Paradise. I play keyboards, piano and rhythm guitar.|七次担任数学建模队长，创办校内物理辩论社。共同创办 TeensCreate 和 Neon Paradise，参与乐队键盘、钢琴和节奏吉他演奏。')}</p></section>""",'cv')

def build():
    catalog = read_catalog(ROOT)
    urls = []
    for zh in (False, True):
        edition = Edition(catalog, zh)
        home(edition)
        about(edition)
        cv(edition)
        for project in edition.projects:
            detail(edition, project)
        trans, base = edition.trans, edition.base
        page(edition, '/404.html', trans('Page not found|未找到页面'), '404',
             f'<section class="about-head"><p class="kicker">404</p><h1>{trans("Page not found|未找到页面")}</h1><a class="solid" href="{base}/">{trans("Back home|返回首页")}</a></section>', 'error')
        routes = [base + path for path in ('/', '/about/', '/cv.html')]
        routes.extend(p['href'] for p in edition.featured)
        urls.extend(f'  <url><loc>{ORIGIN}{route}</loc></url>' for route in routes)

    sitemap = '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/1.0">\n' + '\n'.join(urls) + '\n</urlset>\n'
    write_if_changed(ROOT / 'sitemap.xml', sitemap)


if __name__ == '__main__':
    build()
