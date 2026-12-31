"""Regression tests using only the standard library."""
from html.parser import HTMLParser
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from build import FEATURED, Edition, ORIGIN, ROOT
from catalog import parse_project, read_catalog


class Links(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.targets = []
        self.cards = []
        self.feed(path.read_text(encoding='utf-8'))

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if fields.get('class') == 'card':
            self.cards.append(fields['href'])
        for key in ('href', 'src'):
            url = fields.get(key, '')
            if url.startswith('/'):
                self.targets.append(url.split('#')[0])


class CatalogTests(unittest.TestCase):
    def test_invalid_entry(self):
        entry = 'sample / sound / Draft / 草稿 / Python' + '\nexample|示例' * 5
        self.assertEqual(parse_project(entry).slug, 'sample')
        for bad in ('../sample', 'wrong_category', 'missing_translation'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                if bad == '../sample':
                    parse_project(entry.replace('sample', bad))
                elif bad == 'wrong_category':
                    parse_project(entry.replace('sound', bad))
                else:
                    parse_project(entry.replace('示例', ''))

    def test_published_pages(self):
        catalog = read_catalog(ROOT)
        published = {node.text for node in ET.parse(ROOT / 'sitemap.xml').iterfind('.//{*}loc')}
        expected = set()
        for zh in (False, True):
            edition = Edition(catalog, zh)
            home = edition.base + '/'
            routes = [home, home + 'about/', home + 'cv.html']
            projects = [p['href'] for p in edition.projects]
            selected = [p['href'] for p in edition.featured]
            self.assertEqual(len(set(selected)), len(FEATURED))
            expected.update(ORIGIN + path for path in routes + selected)
            for route in routes + projects + [home + '404.html']:
                with self.subTest(route=route):
                    links = Links(local_path(route))
                    if route == home:
                        self.assertEqual(links.cards, selected)
                    if route in projects:
                        html = local_path(route).read_text(encoding="utf-8")
                        self.assertEqual('content="noindex"' in html, route not in selected)
                        self.assertTrue(any(f'class="next" href="{url}"' in html for url in selected))
                    for target in links.targets:
                        self.assertTrue(local_path(target).is_file(), target)
        self.assertEqual(published, expected)


def local_path(route):
    return ROOT / (route.lstrip('/') + ('index.html' if route.endswith('/') else ''))
