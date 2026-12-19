"""Utilidades de plano de cenas para o CLI motion.py.

Funções puras compartilhadas: parsing de SRT, fingerprint de cena,
caminho de asset de preview e validação do plano.
"""
import hashlib
import json
import math
import re


def sec(s):
    """'HH:MM:SS,mmm' ou 'HH:MM:SS.mmm' -> segundos (float)."""
    h, m, ss = s.replace(',', '.').split(':')
    return int(h) * 3600 + int(m) * 60 + float(ss)


def parse_srt(p):
    """Lê um .srt e retorna [{'start', 'end', 'text'}, ...]."""
    result = []
    for block in re.split(r'\n\s*\n', p.read_text(encoding='utf-8-sig').strip()):
        lines = block.splitlines()
        i = next((i for i, l in enumerate(lines) if '-->' in l), None)
        if i is None:
            continue
        a, b = lines[i].split('-->')
        result.append({
            'start': sec(a.strip()),
            'end': sec(b.strip().split()[0]),
            'text': ' '.join(lines[i + 1:]),
        })
    return result


def fingerprint(s):
    """Hash estável dos campos editoriais da cena (detecta renders obsoletos)."""
    data = {k: s.get(k) for k in ('id', 'start', 'end', 'version', 'mode', 'props')}
    for key in ('placement', 'storyboard'):
        if key in s:
            data[key] = s[key]
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def asset(p, s, folder='previews'):
    """Caminho do arquivo de preview renderizado da cena no projeto p."""
    ext = 'mp4' if s['mode'] == 'fullscreen' else 'webm'
    return p / folder / f"{s['id']}-v{s['version']}.{ext}"


def validate(plan, meta):
    """Valida IDs, intervalos e campos de cada cena contra meta.json."""
    ids = set()
    last = 0
    for s in sorted(plan['scenes'], key=lambda s: s['start']):
        if not re.fullmatch(r'[A-Za-z0-9_-]+', s['id']) or s['id'] in ids:
            raise ValueError('ID inválido ou duplicado')
        ids.add(s['id'])
        a, b = s['start'], s['end']
        if not all(math.isfinite(v) for v in (a,b)) or not 0 <= a < b <= meta['duration'] + .001 or a < last or b - a < .2:
            raise ValueError(f"Intervalo inválido: {s['id']}")
        last = b
        if (s['mode'] not in ('fullscreen', 'overlay', 'pip')
                or s['status'] not in ('pending', 'approved', 'rejected', 'adjust')
                or type(s['version']) is not int or s['version'] < 1):
            raise ValueError('Cena inválida')
        if s['mode'] == 'pip':
            x, y, w, h = (s['placement'][k] for k in ('x','y','width','height'))
            if not (0 <= x < 1 and 0 <= y < 1 and 0 < w <= 1-x and 0 < h <= 1-y):
                raise ValueError('PiP: retângulo normalizado inválido')
