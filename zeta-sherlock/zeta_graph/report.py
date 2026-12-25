"""Local Sherlock-style report export for results already collected by ZETA GRAPH.

This module does not connect to Sherlock Report servers or query private databases.
"""
import json
import os
import html
from datetime import datetime, timezone


def _esc(value):
    return html.escape(str(value or ''), quote=True)


def _base_dir():
    try:
        from android.storage import app_storage_path
        return app_storage_path()
    except Exception:
        return os.path.expanduser('~')


def export_sherlock_style_report(target, findings):
    base = os.path.join(_base_dir(), 'ZETA_GRAPH_OSINT', 'reports')
    os.makedirs(base, exist_ok=True)
    stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_target = ''.join(c if c.isalnum() or c in '-_.' else '_' for c in str(target))[:48] or 'report'
    data = {
        'report': 'ZETA GRAPH — Sherlock-style OSINT report',
        'generated_at': datetime.now(timezone.utc).isoformat(),
        'target': str(target),
        'summary': {
            'findings_count': len(findings),
            'linked_profiles_count': sum(1 for x in findings if x.get('url')),
            'sources_count': len(findings),
        },
        'findings': [
            {'title': str(x.get('title', 'Источник')), 'text': str(x.get('text', '')), 'url': str(x.get('url', ''))}
            for x in findings
        ],
        'limitations': [
            'Совпадение идентификаторов само по себе не подтверждает личность.',
            'Отчёт отражает только результаты, полученные приложением на момент проверки.',
            'Закрытые базы и непубличные персональные досье не используются.',
            'Это локальный формат отчёта, а не интеграция с API Sherlock Report.'
        ]
    }
    json_path = os.path.join(base, f'zeta_sherlock_{safe_target}_{stamp}.json')
    html_path = os.path.join(base, f'zeta_sherlock_{safe_target}_{stamp}.html')
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    cards = []
    for item in data['findings']:
        url = item['url']
        link = f'<p><a href="{_esc(url)}">Открыть источник</a></p>' if url.startswith(('https://', 'http://')) else ''
        cards.append(
            '<section class="card"><h2>' + _esc(item['title']) + '</h2><pre>' +
            _esc(item['text']) + '</pre>' + link + '</section>'
        )
    profile_count = data['summary']['linked_profiles_count']
    page = '''<!doctype html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>ZETA GRAPH Report</title>
<style>
body{margin:0;background:#f3f5f9;color:#202938;font:15px Arial,sans-serif}.wrap{max-width:900px;margin:28px auto;padding:0 16px}
header,.card{background:#fff;border:1px solid #e4e8ef;border-radius:14px;padding:22px;margin:0 0 14px}
.brand{color:#1678bd;font-weight:bold;letter-spacing:.08em}h1{font-size:25px;margin:12px 0}h2{font-size:17px;margin:0 0 12px}
.meta{color:#667085}.stats{display:flex;gap:12px;flex-wrap:wrap}.stat{background:#f4f7fb;padding:12px 16px;border-radius:9px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.5 Arial,sans-serif;margin:0;color:#344054}a{color:#0877bd}
.note{font-size:13px;color:#667085;line-height:1.5}footer{padding:12px;color:#667085;font-size:12px}
</style></head><body><main class="wrap"><header><div class="brand">ZETA GRAPH OSINT X2</div>
<h1>Сводный отчёт по открытым источникам</h1><div class="meta">Объект проверки: TARGET</div><div class="meta">Сформирован: GENERATED</div>
<div class="stats"><div class="stat">Найдено блоков: COUNT</div><div class="stat">Ссылок на профили/источники: LINKS</div></div></header>
CONTENT
<section class="card"><h2>Ограничения и достоверность</h2><p class="note">Совпадение имени, никнейма или другого идентификатора не доказывает, что найденные записи относятся к одному человеку. Проверяйте первоисточники и дату публикации. Отчёт не содержит сведений из закрытых баз.</p></section>
<footer>Создано локально приложением ZETA GRAPH OSINT X2. Не является официальным отчётом сервиса Sherlock Report.</footer></main></body></html>'''
    page = page.replace('TARGET', _esc(target)).replace('GENERATED', _esc(data['generated_at']))
    page = page.replace('COUNT', str(len(findings))).replace('LINKS', str(profile_count)).replace('CONTENT', ''.join(cards))
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(page)
    return {'html': html_path, 'json': json_path}
