"""Read and validate both translations before writing any portfolio pages."""
from dataclasses import dataclass
from html import escape
import re

CATEGORIES = dict(research='Research|研究', tools='Tools|工具', sound='Sound|声音', graphics='Graphics|图形', learning='ML|机器学习',
                  simulation='Simulation|仿真', studies='Other|其他')

FIELDS = ('title', 'short', 'question', 'method', 'limits')


@dataclass(frozen=True)
class Project:
    slug: str
    category: str
    status: tuple[str, str]
    stack: str
    text: dict[str, tuple[str, str]]

    @property
    def cover(self):
        return '/assets/cobbl.png' if self.slug == 'cobbl' else f'/assets/covers/{self.slug}.webp'

    def localized(self, zh):
        base = '/zh' if zh else ''
        alternate = [self.text[key][not zh] for key in ('title', 'short')]
        alternate.append(self.status[not zh])
        return dict(
            slug=self.slug, cat=self.category, cover=self.cover,
            category=escape(CATEGORIES[self.category].split('|')[zh]),
            status=escape(self.status[zh]), stack=escape(self.stack),
            alternate=escape(' '.join(alternate)), href=f'{base}/work/{self.slug}/',
            **{name: escape(pair[zh]) for name, pair in self.text.items()},
        )


def parse_project(block):
    header, *lines = block.splitlines()
    parts = [field.strip() for field in header.split(' / ')]
    if len(parts) != 5 or not all(parts):
        raise ValueError('expected five nonempty header fields separated by " / "')
    slug, category, en, zh, stack = parts
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug):
        raise ValueError(f'invalid project slug {slug!r}')
    if category not in CATEGORIES:
        raise ValueError(f'{slug} uses unknown category {category!r}')
    if len(lines) != len(FIELDS):
        raise ValueError(f'{slug} needs {len(FIELDS)} bilingual lines, found {len(lines)}')
    text = {}
    for name, line in zip(FIELDS, lines):
        pair = line.split('|')
        if len(pair) != 2 or not all(part.strip() for part in pair):
            raise ValueError(f'{slug} needs English and Chinese {name} separated by "|"')
        text[name] = tuple(pair)
    return Project(slug, category, (en, zh), stack, text)


def read_catalog(root):
    projects = {}
    for filename in ('projects.txt', 'studies.txt'):
        raw = (root / 'source' / filename).read_text(encoding='utf-8-sig')
        for number, block in enumerate(re.split(r'\n[ \t]*\n+', raw.strip()), 1):
            try:
                project = parse_project(block)
                if project.slug in projects:
                    raise ValueError(f'duplicate project {project.slug!r}')
                if not (root / project.cover.lstrip('/')).is_file():
                    raise ValueError(f'missing cover {project.cover}')
            except ValueError as exc:
                raise ValueError(f'{filename}, entry {number} — {exc}') from exc
            projects[project.slug] = project
    return list(projects.values())
