"""Machine checks and evidence-bound editorial scoring (no model API required)."""
import hashlib
from fractions import Fraction


WEIGHTS = {'relevance': 25, 'aesthetics': 20, 'clarity': 20, 'fluidity': 15,
           'originality': 10, 'legibility': 5, 'sync': 5}
BLOCKERS = {'technical_error', 'render_error', 'clipping', 'illegible',
            'overlap', 'duration', 'severe_sync'}


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest() if hasattr(hashlib, 'file_digest') else _digest(stream)


def _digest(stream):
    checksum = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b''):
        checksum.update(chunk)
    return checksum.hexdigest()


def media_issues(info, expected, alpha=False):
    v = next((v for v in info['streams'] if v['codec_type'] == 'video'), None)
    if not v:
        return ['render_error']
    issues = []
    if [v['width'], v['height']] != expected['size']:
        issues.append('render_error')
    if alpha and not (v['codec_name'] == 'vp9' and v.get('tags',{}).get('alpha_mode') == '1'):
        issues.append('render_error')
    fps = expected['fps']
    duration = float(v.get('duration', info['format']['duration']))
    if abs(duration - expected['frames']/fps) > 1/fps+.002 or abs(float(Fraction(v['avg_frame_rate'])) - fps) > .001:
        issues.append('duration')
    return list(dict.fromkeys(issues))


def score(technical, assessment, policy):
    result = {**technical, 'status':'failed' if technical['blockers'] else 'pending', 'score':None}
    if assessment is None:
        return result
    if assessment.get('evidence') != technical['evidence']:
        raise ValueError('Avaliação pertence a outro render; confira o SHA-256 das evidências')
    if not isinstance(assessment.get('reviewer'),str) or not assessment['reviewer'].strip():
        raise ValueError('Identifique o avaliador')
    if set(assessment['criteria']) != WEIGHTS.keys():
        raise ValueError('Registre os sete critérios')
    for key, entry in assessment['criteria'].items():
        if (type(entry.get('points')) is not int or not 0 <= entry['points'] <= WEIGHTS[key]
                or not isinstance(entry.get('why'),str) or not entry['why'].strip()):
            raise ValueError(f'{key}: nota fora da faixa ou justificativa ausente')
    if (not isinstance(assessment.get('recommendation'),str) or not assessment['recommendation'].strip()
            or not isinstance(assessment.get('blockers'),list) or not set(assessment['blockers']) <= BLOCKERS):
        raise ValueError('Informe recomendação e use apenas bloqueios da rubrica')
    total = sum(entry['points'] for entry in assessment['criteria'].values())
    blockers = sorted(set(technical['blockers']) | set(assessment['blockers']))
    passed = not blockers and total >= policy['minimum']
    return {**result, 'status':'passed' if passed else 'failed', 'score':total,
            'blockers':blockers, 'reviewer':assessment['reviewer'], 'criteria':assessment['criteria'],
            'recommendation':assessment['recommendation']}


def retry_allowed(history, limit):
    distinct = {e['key'] for e in history if e['status'] == 'failed'}
    return len(distinct) < limit
