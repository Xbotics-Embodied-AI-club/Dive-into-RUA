"""Turn bilingual lesson markdown into docs/course.js."""
import json, re
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def inline(text):
    text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', text)
    return text


def md_to_html(md):
    lines = md.replace('\r\n', '\n').split('\n')
    html, i = [], 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith('```'):
            buf = []
            i += 1
            while i < len(lines) and not lines[i].startswith('```'):
                buf.append(lines[i].replace('&', '&amp;').replace('<', '&lt;'))
                i += 1
            i += 1
            html.append('<pre><code>' + '\n'.join(buf) + '</code></pre>')
            continue
        if line.startswith('### '):
            html.append(f'<h3>{inline(line[4:])}</h3>')
            i += 1
            continue
        if line.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                rows.append([c.strip() for c in lines[i].strip().strip('|').split('|')])
                i += 1
            body = []
            for ri, row in enumerate(rows):
                plain = [re.sub(r'<[^>]+>', '', c) for c in row]
                if ri == 1 and all(re.fullmatch(r':?-{3,}:?', c) for c in plain):
                    continue
                tag = 'th' if ri == 0 else 'td'
                body.append('<tr>' + ''.join(f'<{tag}>{inline(c)}</{tag}>' for c in row) + '</tr>')
            html.append('<table>' + ''.join(body) + '</table>')
            continue
        if line.startswith('- '):
            items = []
            while i < len(lines) and lines[i].startswith('- '):
                items.append('<li>' + inline(lines[i][2:]) + '</li>')
                i += 1
            html.append('<ul>' + ''.join(items) + '</ul>')
            continue
        para = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].startswith(('### ', '- ', '|', '```')):
            para.append(lines[i].strip())
            i += 1
        html.append('<p>' + inline(' '.join(para)) + '</p>')
    return '\n'.join(html)


def section(text, name):
    match = re.search(rf'^## {name}\n(.*?)(?=^## |\Z)', text, re.M | re.S)
    if not match:
        raise SystemExit(f'missing section {name}')
    return match.group(1).strip()


def fence(text, lang):
    match = re.search(rf'```{lang}\n(.*?)```', text, re.S)
    return match.group(1).strip('\n') if match else ''


lessons = []
for path in sorted((root / 'lessons').glob('[0-9][0-9]-*.md')):
    text = path.read_text(encoding='utf-8')
    meta = dict(re.findall(r'<!--\s*(\w+):\s*(.*?)\s*-->', text))
    title = re.match(r'#\s+\d+\s+·\s+(.+)', text).group(1).strip()
    code_block = section(text, '代码')
    lessons.append({
        'id': path.name[:2],
        'slug': path.stem,
        'title': {'zh': title, 'en': meta['title_en']},
        'stage': {'zh': meta['stage_zh'], 'en': meta['stage_en']},
        'demo': meta['demo'],
        'scenario': meta.get('scenario', 'normal'),
        'mode': meta.get('mode', 'react'),
        'html': {'zh': md_to_html(section(text, '中文')), 'en': md_to_html(section(text, 'English'))},
        'code': fence(code_block, 'python') or fence(code_block, 'json'),
        'lang': 'json' if '```json' in code_block else 'python',
        'bash': fence(code_block, 'bash'),
    })

training = json.loads((root / 'examples' / 'training.json').read_text(encoding='utf-8'))
payload = {'lessons': lessons, 'training': {
    'base': training['base']['success_rate'],
    'bc': training['bc']['success_rate'],
    'rl': training['rl']['success_rate'],
    'greedy': training['greedy']['success_rate'],
    'history': [{'group': h['group'], 'success_rate': h['success_rate']} for h in training['history']],
}}
out = root / 'docs' / 'course.js'
out.write_text('window.COURSE=' + json.dumps(payload, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
print(f'Wrote {len(lessons)} lessons to {out.name}')
