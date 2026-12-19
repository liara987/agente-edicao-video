"""Compile an authored storyboard against the edited video's transcript."""
import math

from scene_plan import validate


def text_at(transcript, start, end):
    return ' '.join(row['text'].strip() for row in transcript
                    if row['start'] < end and row['end'] > start).strip()


def compile_board(board, transcript, meta, catalog):
    policy = board.get('evaluation', {})
    minimum = policy.get('minimum', 85)
    attempts = policy.get('max_attempts', 3)
    if type(minimum) is not int or not 85 <= minimum <= 100:
        raise ValueError('minimum: use 85–100')
    if type(attempts) is not int or not 1 <= attempts <= 10:
        raise ValueError('max_attempts: use 1–10')
    direction = board['direction']
    for k in ('palette', 'typography', 'composition', 'lighting', 'depth', 'perspective',
              'framing', 'rhythm', 'camera', 'transitions'):
        if not isinstance(direction.get(k), str) or not direction[k].strip():
            raise ValueError(f'Direção de arte: falta {k}')
    refs = direction.get('references', [])
    if not isinstance(refs, list) or len(refs) < 2 or len(set(refs)) < 2:
        raise ValueError('Registre pelo menos duas referências estudadas')
    scenes = []
    for shot in board['shots']:
        a, b = shot['start'], shot['end']
        quote = text_at(transcript, a, b)
        if not quote or shot['style'] not in catalog:
            raise ValueError(f"{shot['id']}: intervalo sem fala ou estilo desconhecido")
        for k in ('concept', 'intent', 'tone', 'audience', 'complexity', 'benefit',
                  'initial', 'final', 'layout', 'camera', 'transition'):
            if not isinstance(shot.get(k), str) or not shot[k].strip():
                raise ValueError(f"{shot['id']}: falta {k}")
        ideas = shot['ideas']
        if (not isinstance(ideas, list) or len(ideas) < 2 or
                not all(isinstance(i, str) and i.strip() for i in ideas) or
                type(shot['choice']) is not int or not 0 <= shot['choice'] < len(ideas)):
            raise ValueError(f"{shot['id']}: compare duas ideias e escolha uma")
        last = a
        if not shot['events']:
            raise ValueError(f"{shot['id']}: falta ação sincronizada")
        for event in shot['events']:
            at = event['at']
            if not math.isfinite(at) or not last <= at < b or not event['cue'].strip() or not event['action'].strip():
                raise ValueError(f"{shot['id']}: evento fora da tomada ou sem fala/ação")
            # For a segment-level transcript, the exact word frame is still an editorial decision.
            if not any(row['start'] - .15 <= at <= row['end'] + .15
                       and event['cue'].casefold() in row['text'].casefold() for row in transcript):
                raise ValueError(f"{shot['id']}: âncora não encontrada perto de {at} s")
            last = at
        scene = {k: shot[k] for k in ('id','start','end','concept','mode','props')}
        scene.update(status='pending', qa='pending', version=1, feedback=[], quote=quote,
                     rationale=shot['benefit'], storyboard=shot)
        if scene['mode'] == 'pip':
            scene['placement'] = shot['placement']
        if not all(isinstance(scene['props'].get(k),str) and scene['props'][k] for k in ('kind','title')):
            raise ValueError(f"{shot['id']}: props precisa de kind e title")
        scenes.append(scene)
    plan = {'workflow': 2, 'direction': direction, 'evaluation': {'minimum':minimum,'max_attempts':attempts}, 'scenes': scenes}
    validate(plan, meta)
    return plan
