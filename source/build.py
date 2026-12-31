"""Build both static editions with Python 3.10+. No network, dependencies or private inputs."""
from pathlib import Path
from html import escape

from catalog import CATEGORIES, read_catalog

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://evret12.github.io'
EXHIBITS = {
    'humloom': ('Quantization|量化强度','Move each onset toward its nearest grid line. The hollow marks keep the original timing.|拖动滑块，让每个起音逐渐靠近网格线。空心标记保留原始时刻。', 100, 40),
    'splats': ('Viewing angle|观察角度','Rotate a synthetic bowl of points. Watch which parts of the rim move in front of the food.|旋转点云构成的碗，观察碗沿如何遮挡碗内的物体。', 360, 20),
    'airflow': ('Wind direction|风向','Compare two example winds. Filled seats meet the cooling target. Both winds need at least 15 qualifying seats out of 18.|切换两个示例风向。实心座位表示达标。两个风向各自都需要至少 15 个座位达标。', 1, 0),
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
}
def icon(name, cls=''):
    return f'<svg class="icon {cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'

class Edition:
    """Keep language and project lookup local to a single rendering pass."""

    def __init__(self, catalog, zh):
        self.zh = zh
        self.base = '/zh' if zh else ''
        self.projects = [project.localized(zh) for project in catalog]
        self.items = {p['slug']: p for p in self.projects}

    def trans(self, pair):
        return escape(pair.split('|')[self.zh])


def contact_links(trans):
    return f"""<div class="actions">
      <a class="solid" href="mailto:eltonlds@163.com">{icon('mail')}{trans('Email me|发邮件')}</a>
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
    head=title+' — Elton Liu' if kind!='home' else title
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
  <link rel="canonical" href="{ORIGIN}{base}{path}">
  <link rel="alternate" hreflang="{altlang}" href="{ORIGIN}{altpath}">
  <link rel="icon" href="/assets/mark.svg">
  <link rel="preload" href="/assets/fonts/dm-sans.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/site.css">
  <script defer src="/assets/site.js"></script>
  {'<script defer src="/assets/sculpture.js"></script>' if kind=='home' else ''}
  {'<script defer src="/assets/exhibit.js"></script>' if path.split('/')[-2] in EXHIBITS else ''}
</head>
<body class="{kind}" id="top">
  <a class="skip" href="#main">{trans('Skip to content|跳到正文')}</a>
  <header class="shell">
    <a class="brand" href="{base}/" aria-label="{trans('evret12 · Elton Liu, home|evret12 · Elton Liu 首页')}"><img src="/assets/mark.svg" width="34" height="32" alt="">evret12</a>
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
        <a href="mailto:eltonlds@163.com">eltonlds@163.com</a>
        <a href="mailto:eltonliu0616@gmail.com">eltonliu0616@gmail.com</a>
      </div>
      <div class="social">
        <a href="https://github.com/evret12">GitHub {icon('out')}</a>
        <a href="https://www.instagram.com/evret12/">Instagram {icon('out')}</a>
        <span>Discord · evret12</span>
      </div>
    </div>
    <div class="end"><span>© 2026 Elton Liu</span><a href="#top">{trans('Back to top|回到顶部')}{icon('arrow','up')}</a></div>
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
        <span class="tools" hidden>{p['stack']}</span>
      </div>
      <span class="status">{p['status']}</span>
    </a>"""

def home(edition):
    trans, base, projects = edition.trans, edition.base, edition.projects
    desc=trans('I build tools for sound and 3D graphics, and study how models learn and make decisions.|我开发声音与三维图形工具，研究模型如何学习和做决策。')
    filters=''.join(f'<button type="button" aria-pressed="{str(k=="all").lower()}" data-filter="{k}">{trans(t)}</button>' for k,t in {'all':'All|全部',**CATEGORIES}.items())
    cards='\n'.join(card(p,i) for i,p in enumerate(projects))
    body=f"""
    <section class="hero" aria-labelledby="name">
      <div class="bio">
        <p class="kicker">{trans('Student researcher & developer|学生研究者与开发者')}</p>
        <h1 id="name">Elton Liu<span>.</span></h1>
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
      <p>{trans('I’m a high school student who plays keys and guitar. A lot of my projects start with something I notice while listening, playing or building a simulation.|我是一名高中生，弹键盘和吉他。我的许多项目都源于听音乐、排练或做仿真时留意到的一个小问题。')}</p>
      <a class="inline" href="{base}/about/">{trans('Read more|更多经历')} {icon('arrow')}</a>
    </section>"""
    page(edition, '/',trans('Elton Liu — Research & Projects|Elton Liu — 研究与作品'),desc,body,'home')

def exhibit(slug, trans):
    if slug not in EXHIBITS:
        return ''
    label, help_text, maximum, start = EXHIBITS[slug]
    return f"""<section id="demo" hidden data-kind="{slug}">
        <h2>{trans('Try it|动手试试')}</h2>
        <div>
          <p>{trans(help_text)}</p>
          <div class="instrument">
            <canvas width="1440" height="520" aria-hidden="true"></canvas>
            <label for="parameter">{trans(label)} <output for="parameter"></output></label>
            <input id="parameter" type="range" min="0" max="{maximum}" value="{start}">
          </div>
          <small>{trans('Illustration with synthetic data|使用合成数据的交互示意')}</small>
        </div>
      </section>"""

def detail(edition, p, i):
    tr, base, projects = edition.trans, edition.base, edition.projects
    next_item=projects[(i+1)%len(projects)]
    link=''
    if p['slug']=='cobbl':
        link=f'<a class="solid" href="/cobbl-shanghai/">{tr("Explore the map|打开声音地图")}{icon("out")}</a>'
    sections=''.join(f'<section><h2>{tr(t)}</h2><p>{p[k]}</p></section>' +
                     (exhibit(p['slug'], tr) if k=='method' else '') for k,t in
                     [('question','The question|研究问题'),('method','Approach|做法'),('limits','What I learned|观察与局限')])
    visual_label=tr('Project illustration|项目示意图') if not link else tr('Map preview|地图预览')
    body=f"""
    <a class="inline back" href="{base}/#work">{icon('arrow','left')}{tr('All work|全部项目')}</a>
    <article>
      <div class="project-head">
        <div>
          <p class="kicker">{p['category']} · {p['status']}</p>
          <h1>{p['title']}</h1>
          <p class="intro">{p['short']}</p>
          <div class="tech">{p['stack']}</div>{link}
        </div>
        <figure>{art(p,True)}<figcaption>{visual_label}</figcaption></figure>
      </div>
      <div class="story">{sections}</div>
    </article>
    <a class="next" href="{next_item['href']}">
      <span>{tr('Next project|下一个项目')}</span>
      <strong>{next_item['title']} {icon('arrow')}</strong>
    </a>"""
    page(edition, '/work/'+p['slug']+'/',p['title'],p['short'],body,'detail')

def about(edition):
    trans, base, items = edition.trans, edition.base, edition.items
    sections=[
        ('Sound|声音','When I play with a band, a phrase can disappear while I’m trying to enter it into a piano roll. That’s how Humloom started. In Cobbl I’m interested in another kind of memory, the way a familiar sound can bring back a street.|排练时，等我把旋律输入钢琴卷帘，有时已经忘了后半句。这就是我开始做 Humloom 的原因。在 Cobbl 里，我关心的是另一种记忆，熟悉的声音如何让人想起一条街。',['humloom','cobbl','listeners']),
        ('Models|模型','I like tests where one small change makes a familiar problem harder. Move the camera, change the scoring frame or keep one combination of inputs out of training. Each test tells me something different about what the model has learned.|我喜欢只改一个条件就能让熟悉的问题变难的测试。挪动相机，改变评分的帧，或者把某种输入组合留到测试时才出现。不同的变化让我从不同角度理解模型学到了什么。',['splats','scoring','basis']),
        ('Experiments|实验','I start with a physical assumption, put it into a small simulation and compare it with a simple baseline. I care about when a difference actually changes a decision, like which patio layout deserves a full flow simulation.|我会先提出一个物理假设，写进小型仿真，再和简单基线比较。我尤其关注一个差异在什么时候真正改变决策，比如该把哪个露台布局送去做完整流场仿真。',['airflow','flight','pendulum'])]
    def links(slugs):
        return ''.join(f'<a class="inline" href="{items[k]["href"]}">{items[k]["title"]} {icon("out")}</a>' for k in slugs)
    rows=''.join(f'<section><h2>{trans(title)}</h2><div><p>{trans(copy)}</p><div class="related">{links(slugs)}</div></div></section>' for title,copy,slugs in sections)
    intro=trans('I’m Elton Liu, a high school student, researcher and musician. I work with audio, computer graphics and simulation.|我是 Elton Liu，一名喜欢做研究和玩音乐的高中生。我的项目涉及声音、计算机图形和仿真。')
    page(edition, '/about/',trans('About|关于我'),intro,f"""
    <div class="about-head">
      <p class="kicker">{trans('About me|关于我')}</p>
      <h1>{intro}</h1>
      <a class="solid" href="{base}/cv.html">{trans('Curriculum vitae|个人简历')}{icon('out')}</a>
    </div>
    <div class="story">{rows}</div>""",'about')

def cv(edition):
    trans, items = edition.trans, edition.items
    intro=trans('High school student researcher and developer|高中生研究者与开发者')
    rows=''
    for slug in ['humloom','cobbl','splats','scoring','airflow','reuse']:
        p=items[slug]
        rows+=f'<article><h3><a href="{p["href"]}">{p["title"]} {icon("out")}</a> <small>{p["status"]}</small></h3><p>{p["method"]}</p></article>'
    page(edition, '/cv.html',trans('Curriculum vitae|个人简历'),intro,f"""
    <div class="cvtop"><p class="kicker">{trans('Curriculum vitae|个人简历')}</p>
    <button class="solid" id="print" hidden>{trans('Print / Save PDF|打印或保存 PDF')}</button></div>
    <h1>Elton Liu</h1><p class="role">{intro}</p>
    <div class="emails"><a href="mailto:eltonlds@163.com">eltonlds@163.com</a>
      <a href="mailto:eltonliu0616@gmail.com">eltonliu0616@gmail.com</a>
      <a href="https://github.com/evret12">github.com/evret12</a></div>
    <section><h2>{trans('Selected work|代表项目')} <small>2026</small></h2>{rows}</section>
    <section><h2>{trans('Tools & methods|工具与方法')}</h2>
    <p>{trans('Python, C++, JUCE, CUDA, 3D Gaussian Splatting, physical simulation, experimental design, baseline comparisons and sensitivity analysis.|Python、C++、JUCE、CUDA、三维高斯泼溅、物理仿真、实验设计、基线比较与敏感性分析。')}</p></section>
    <div class="cvnote">evret12.github.io · {trans('December 2026 · Research in progress|2026 年 12 月 · 研究进行中')}</div>""",'cv')

def build():
    catalog = read_catalog(ROOT)
    urls = []
    for zh in (False, True):
        edition = Edition(catalog, zh)
        home(edition)
        about(edition)
        cv(edition)
        for i, project in enumerate(edition.projects):
            detail(edition, project, i)
        trans, base = edition.trans, edition.base
        page(edition, '/404.html', trans('Page not found|未找到页面'), '404',
             f'<section class="about-head"><p class="kicker">404</p><h1>{trans("Page not found|未找到页面")}</h1><a class="solid" href="{base}/">{trans("Back home|返回首页")}</a></section>', 'error')
        routes = [base + path for path in ('/', '/about/', '/cv.html')]
        routes.extend(p['href'] for p in edition.projects)
        urls.extend(f'  <url><loc>{ORIGIN}{route}</loc></url>' for route in routes)

    sitemap = '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/1.0">\n' + '\n'.join(urls) + '\n</urlset>\n'
    write_if_changed(ROOT / 'sitemap.xml', sitemap)


if __name__ == '__main__':
    build()
