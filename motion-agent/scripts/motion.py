"""CLI local do Motion Agent: init/render/apply/export por projeto.

O agente de IA orquestra; este script executa FFprobe, FFmpeg e
Remotion de forma determinística. Veja motion-agent/AGENTS.md.
"""
import argparse
import os
import json
import re
import subprocess
import time
import hashlib
from pathlib import Path

from scene_plan import asset, fingerprint, parse_srt, validate
from storyboard import compile_board
from visual_qa import digest, media_issues, retry_allowed, score

ROOT = Path(__file__).resolve().parents[1]


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def write(p, d):
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')


def run(args, **kw):
    return subprocess.run([str(x) for x in args], check=True, **kw)


def montage_key(plan):
    return [fingerprint(s) for s in plan['scenes'] if s['status']!='rejected']


def probe(p):
    return json.loads(run(
        ['ffprobe', '-v', 'error', '-show_streams', '-show_format',
         '-of', 'json', p],
        capture_output=True, text=True).stdout)


def review_page(p, plan):
    data = json.dumps(plan['scenes'], ensure_ascii=False).replace('<', '\\u003c')
    template = (ROOT / 'templates' / 'review.html').read_text(encoding='utf-8')
    manifest=p/'preview.json'
    has_preview=(p/'preview.mp4').is_file() and manifest.is_file() and read(manifest)==montage_key(plan)
    (p / 'review.html').write_text(
        template.replace('/*SCENES*/[]', data).replace(
            '/*HAS_PREVIEW*/false', 'true' if has_preview else 'false'),
        encoding='utf-8')


def init_project(p, args):
    if (p / 'meta.json').exists():
        raise ValueError('Projeto existente; escolha outro nome')
    v = Path(args.video).resolve()
    info = probe(v)
    stream = next(s for s in info['streams'] if s['codec_type'] == 'video')
    w, h = stream['width'], stream['height']
    rotation = next(
        (x.get('rotation', 0)
         for x in stream.get('side_data_list', []) if 'rotation' in x), 0)
    if abs(rotation) % 180 == 90:
        w, h = h, w
    if w % 2 or h % 2:
        raise ValueError('Dimensões ímpares: normalize antes')
    transcript = read(Path(args.transcript)) if args.transcript else parse_srt(Path(args.srt))
    if not isinstance(transcript,list) or any(
            not 0 <= row['start'] < row['end'] <= float(info['format']['duration'])+.25
            or not isinstance(row['text'],str) for row in transcript):
        raise ValueError('Transcrição inválida ou fora da timeline do corte')
    write(p / 'meta.json', {
        'video': str(v),
        'width': w,
        'height': h,
        'duration': float(info['format']['duration']),
        'fps': 30,
    })
    write(p / 'transcript.json', transcript)
    write(p / 'plan.json', {'scenes': []})


def from_storyboard(p, args, meta, plan):
    if plan['scenes']:
        raise ValueError('Plano existente: refine o plano em vez de sobrescrever versões ou decisões')
    board = read(Path(args.storyboard))
    catalog = read(ROOT / 'references' / 'styles.json')
    result = compile_board(board, read(p / 'transcript.json'), meta, catalog)
    write(p / 'storyboard.json', board)
    write(p / 'plan.json', result)
    review_page(p, result)


def size_for(meta, short_edge):
    w,h = meta['width'],meta['height']
    scale = min(1, short_edge/min(w,h)) if short_edge else 1
    return [max(2,round(n*scale/2)*2) for n in (w,h)]


def engine_hash():
    base = ROOT / 'engine'
    paths = [base / 'package-lock.json']
    for folder in ('src', 'public'):
        paths.extend(p for p in (base / folder).rglob('*') if p.is_file()
                     and not (folder=='src' and p.suffix.lower()=='.md'))
    return hashlib.sha256(json.dumps([(p.relative_to(base).as_posix(),digest(p))
                                     for p in sorted(paths)]).encode()).hexdigest()


def key_for(s, source_hash, size, fps):
    return hashlib.sha256(json.dumps([fingerprint(s),source_hash,size,fps]).encode()).hexdigest()


def render_one(p, args, meta, s, target, size, entry):
    fps = meta['fps']
    start = time.monotonic()
    props = {**s['props'], 'width':size[0], 'height':size[1], 'fps':fps,
             'durationInFrames':round(s['end']*fps)-round(s['start']*fps),
             'mode':'fullscreen' if s['mode']=='fullscreen' else 'overlay'}
    if 'storyboard' in s:
        props['cues'] = [{**e, 'frame':round(e['at']*fps)-round(s['start']*fps)}
                         for e in s['storyboard']['events']]
    propfile = target.with_suffix('.json')
    write(propfile, props)
    cmd = [npx(), 'remotion','render',entry,'MotionScene',target,
           '--props='+str(propfile),'--overwrite','--log=error',
           '--concurrency='+str(args.concurrency)]
    if args.browser_executable:
        cmd += ['--browser-executable='+args.browser_executable]
    if s['mode'] != 'fullscreen':
        cmd += ['--codec=vp9','--image-format=png','--pixel-format=yuva420p']
    run(cmd, cwd=ROOT / 'engine', timeout=args.timeout)
    return {'size':size,'fps':fps,'frames':props['durationInFrames'],
            'seconds':round(time.monotonic()-start,2),'sha256':digest(target)}


def npx():
    return 'npx.cmd' if os.name == 'nt' else 'npx'


def bundle(source_hash, timeout):
    target = ROOT / 'projects' / '.cache' / source_hash
    if not (target / '.ready').exists():
        target.mkdir(parents=True,exist_ok=True)
        run([npx(),'remotion','bundle','src/index.tsx','--out-dir='+str(target),'--log=error'],
            cwd=ROOT/'engine',timeout=timeout)
        (target/'.ready').touch()
    return target


def selected(plan, args):
    if args.id and not any(s['id']==args.id for s in plan['scenes']):
        raise ValueError('Cena não encontrada: '+args.id)
    return [s for s in plan['scenes'] if not args.id or s['id']==args.id]


def render_scenes(p, args, meta, plan):
    modern = plan.get('workflow')==2
    source = engine_hash()
    size = size_for(meta,args.preview_edge if modern else 0)
    entry = None
    policy = plan.get('evaluation',{})
    for s in plan['scenes']:
        if s['status'] in ('approved', 'rejected') or (args.id and s['id'] != args.id):
            continue
        target = asset(p, s)
        key = key_for(s,source,size,meta['fps'])
        old = s.get('render',{})
        if modern and old.get('key')==key and target.exists() and digest(target)==old.get('sha256'):
            print(f"{s['id']}: cache ({s.get('qa','pending')})")
            continue
        if modern and old.get('version')==s['version']:
            raise ValueError(f"{s['id']}: incremente a versão antes de substituir o render")
        if modern and not retry_allowed(s.get('evaluations',[]),policy['max_attempts']):
            print(f"{s['id']}: limite de refinamento atingido; retire a cena ou replaneje com a pessoa")
            continue
        if entry is None:
            entry = bundle(source,args.timeout)
        s['status'] = 'pending'
        s['qa'] = 'pending'
        s.pop('evaluation',None)
        s.pop('renderFingerprint',None)
        write(p/'plan.json',plan)
        try:
            s['render'] = {**render_one(p,args,meta,s,target,size,entry),
                           'key':key,'engine':source,'version':s['version']}
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            s['qa'] = 'failed'
            s.setdefault('evaluations',[]).append({'key':key,'status':'failed','blockers':['render_error']})
            write(p/'plan.json',plan)
            raise
        s['renderFingerprint'] = fingerprint(s)
        print(f"{s['id']}: {s['render']['seconds']} s")
        write(p / 'plan.json', plan)
        dur = s['end'] - s['start']
        for name, t in [('start', 0), ('middle', dur / 2), ('end', max(0, dur - .1))]:
            run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', target,
                 '-frames:v', '1', p / 'previews' / f"{s['id']}-{name}.png"])
    review_page(p, plan)


def inspect(p, args, meta, plan):
    checks = {}
    assessments = read(Path(args.assessment)) if args.assessment else {}
    source = engine_hash()
    scenes = selected(plan,args)
    if not set(assessments) <= {s['id'] for s in scenes}:
        raise ValueError('Avaliação inclui ID não selecionado')
    for s in scenes:
        verified(p,s,source)
        if not s.get('render'):
            raise ValueError('Render legado sem evidências: renderize novamente antes de evaluate')
        target = asset(p,s)
        render = s['render']
        expected_b = render['frames']
        last = expected_b-1
        sample = {0, last//4, last//2, 3*last//4, last}
        sample.update(max(0,min(last,round(e['at']*render['fps'])-round(s['start']*render['fps'])))
                      for e in s.get('storyboard',{}).get('events',[]))
        frames = sorted(sample)
        blockers = []
        montage = p/'previews'/f"{s['id']}-v{s['version']}-qa.jpg"
        try:
            blockers = media_issues(probe(target),render,s['mode']!='fullscreen')
            selection = '+'.join(f'eq(n,{n})' for n in frames)
            decode = ['ffmpeg','-nostdin','-v','error','-xerror','-y','-i',target]
            run([*decode,'-map','0:v','-f','null','-'],timeout=args.timeout)
            run([*decode,'-vf',f"select='{selection}',scale=240:-2,tile={min(4,len(frames))}x{(len(frames)+3)//4}",
                 '-frames:v','1','-q:v','2',montage],timeout=args.timeout)
        except (subprocess.CalledProcessError,subprocess.TimeoutExpired,KeyError,ValueError):
            blockers = sorted(set(blockers)|{'render_error'})
        technical = {'evidence':render['sha256'],'version':s['version'],'blockers':blockers,
                     'frames':frames,'image':montage.name if montage.exists() and not blockers else None,
                     'render_seconds':render['seconds']}
        # Keep an existing assessment when merely regenerating its technical evidence.
        prior = s.get('evaluation',{})
        assessment = assessments.get(s['id'])
        if assessment is None and prior.get('evidence')==technical['evidence'] and 'criteria' in prior:
            assessment = prior
        result = score(technical,assessment,plan.get('evaluation',{'minimum':85}))
        checks[s['id']] = result
        s['evaluation'] = result
        s['qa'] = result['status']
        if s['qa']!='passed' and s['status']=='approved':
            s['status']='pending'
        if s['qa'] == 'failed':
            key = render['key']
            history = s.setdefault('evaluations',[])
            if not any(e['key']==key for e in history):
                history.append({'key':key,'status':'failed','blockers':result['blockers'],
                                'score':result['score'],'version':s['version'],
                                'recommendation':result.get('recommendation')})
            if not retry_allowed(history,plan.get('evaluation',{}).get('max_attempts',3)):
                result['attempt_limit_reached'] = True
    write(p/'plan.json',plan)
    report = p/'evaluation.json'
    write(report,{**(read(report) if report.exists() else {}),**checks})
    review_page(p,plan)


def verified(p,s,source):
    target = asset(p,s)
    if not target.is_file() or s.get('renderFingerprint')!=fingerprint(s):
        raise ValueError('Prévia ausente ou desatualizada: '+s['id'])
    if s.get('render') and (s['render']['engine']!=source or s['render']['sha256']!=digest(target)):
        raise ValueError('Código ou render mudou: '+s['id'])
    return target


def passed(s, modern):
    if s.get('qa') != 'passed':
        return False
    if not modern:
        return True
    evidence = s.get('render',{}).get('sha256')
    report = s.get('evaluation',{})
    return bool(evidence and report.get('status')=='passed' and report.get('evidence')==evidence)


def apply_review(p, args, meta, plan):
    decisions = read(Path(args.review))
    byid = {s['id']: s for s in plan['scenes']}
    source = engine_hash() if any(d['status']=='approved' for d in decisions) else None
    for d in decisions:
        s = byid[d['id']]
        status = d['status']
        if d['version'] != s['version'] or d.get('renderFingerprint') != s.get('renderFingerprint'):
            raise ValueError('Revisão desatualizada')
        if status not in ('pending', 'approved', 'rejected', 'adjust'):
            raise ValueError('Status inválido')
        if status == 'approved':
            verified(p,s,source)
            if plan.get('workflow')==2 and not passed(s,True):
                raise ValueError('Cena ainda não passou na avaliação: '+s['id'])
        if status==s['status'] and not d.get('feedback'):
            continue
        s.setdefault('feedback', []).append({
            'version': s['version'],
            'status': status,
            'text': d.get('feedback', ''),
            'renderFingerprint':s.get('renderFingerprint'),
            'style':s.get('storyboard',{}).get('style'),
            'remember':d.get('remember') is True and bool(d.get('feedback','').strip()),
        })
        s['status'] = status
    write(p / 'plan.json', plan)
    review_page(p, plan)


def compose(output, meta, scenes, size, preview, args):
    w,h = size
    fps = meta['fps']
    cmd = ['ffmpeg','-nostdin','-v','error','-y' if preview else '-n','-i',meta['video']]
    filters = [f'[0:v]setpts=PTS-STARTPTS,fps={fps},scale={w}:{h},setsar=1[base0]']
    for i,(s,target) in enumerate(scenes,1):
        alpha = s['mode']!='fullscreen'
        if alpha:
            cmd += ['-c:v', 'libvpx-vp9']
        cmd += ['-i',target]
        x=y=0
        sw,sh=w,h
        if s['mode']=='pip':
            r=s['placement']
            sw,sh=(max(2,int(d*r[k])//2*2) for d,k in ((w,'width'),(h,'height')))
            ratio=min(sw/w,sh/h)
            sw,sh=max(2,int(w*ratio)//2*2), max(2,int(h*ratio)//2*2)
            x,y=int(w*r['x']),int(h*r['y'])
        start = round(s['start']*fps)/fps
        filters.append(f'[{i}:v]scale={sw}:{sh},format={"yuva420p" if alpha else "yuv420p"},'
                       f'setsar=1,setpts=PTS-STARTPTS+{start}/TB[scene{i}]')
        filters.append(
            f"[base{i-1}][scene{i}]overlay=x={x}:y={y}:eof_action=pass:repeatlast=0:"
            f"enable='gte(round(t*{fps}),{round(s['start']*fps)})*lt(round(t*{fps}),{round(s['end']*fps)})'[base{i}]")
    run([*cmd,'-filter_complex_threads','2','-filter_complex',';'.join(filters),
         '-map',f'[base{len(scenes)}]','-map','0:a?','-c:v','libx264','-crf',
         '22' if preview else '18','-preset','veryfast' if preview else 'medium',
         '-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',output],timeout=args.timeout)


def preview_video(p,args,meta,plan):
    source=engine_hash()
    scenes=[(s,verified(p,s,source)) for s in plan['scenes'] if s['status']!='rejected']
    compose(p/'preview.mp4',meta,scenes,size_for(meta,args.preview_edge),True,args)
    write(p/'preview.json',montage_key(plan))
    review_page(p,plan)


def export_video(p, args, meta, plan):
    modern=plan.get('workflow')==2
    if modern and not args.confirm:
        raise ValueError('Use --confirm somente após aprovação explícita da edição')
    if any(s['status'] not in ('approved','rejected') for s in plan['scenes']):
        raise ValueError('Existem cenas pendentes')
    output=Path(args.output).resolve() if args.output else p/'final.mp4'
    if output.exists():
        raise FileExistsError(output)
    source=engine_hash()
    size=size_for(meta,0)
    approved=[]
    for s in plan['scenes']:
        if s['status']!='approved':
            continue
        if not passed(s,modern):
            raise ValueError('QA reprovado ou ausente: '+s['id'])
        approved.append((s,verified(p,s,source)))
    native=[]
    for s,target in approved:
        if s.get('render',{}).get('size',size)!=size:
            target = asset(p,s,'native')
            target.parent.mkdir(exist_ok=True)
            render = render_one(p,args,meta,s,target,size,bundle(source,args.timeout))
            issues = media_issues(probe(target),render,s['mode']!='fullscreen')
            if issues:
                raise ValueError(f"{s['id']}: falha no render nativo: {issues}")
        native.append((s,target))
    compose(output,meta,native,size,False,args)
    run(['ffmpeg','-nostdin','-v','error','-xerror','-i',output,'-f','null','-'],timeout=args.timeout)


def feedback_report(p,args,meta,plan):
    rows=[]
    for path in sorted((ROOT/'projects').glob('*/plan.json')):
        for s in read(path)['scenes']:
            for f in s.get('feedback',[]):
                if f.get('remember'):
                    rows.append({'project':path.parent.name,'scene':s['id'],**f})
    write(p/'preferences-review.json',rows)


ACTIONS = {
    'init': init_project,
    'storyboard': from_storyboard,
    'render': render_scenes,
    'evaluate': inspect,
    'preview': preview_video,
    'apply': apply_review,
    'export': export_video,
    'feedback': feedback_report,
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('action', choices=ACTIONS)
    ap.add_argument('--project', required=True)
    ap.add_argument('--video')
    ap.add_argument('--srt')
    ap.add_argument('--transcript',help='JSON [{start,end,text}] no tempo do corte; não cria legenda')
    ap.add_argument('--storyboard')
    ap.add_argument('--id')
    ap.add_argument('--review')
    ap.add_argument('--assessment')
    ap.add_argument('--preview-edge',type=int,default=360)
    ap.add_argument('--concurrency',type=int,default=3)
    ap.add_argument('--timeout',type=int,default=600)
    ap.add_argument('--browser-executable',default=os.environ.get('MOTION_BROWSER'))
    ap.add_argument('--confirm',action='store_true')
    ap.add_argument('--output')
    args = ap.parse_args()
    if not 1<=args.concurrency<=32 or not 64<=args.preview_edge<=2160 or args.timeout<10:
        ap.error('concurrency 1–32, preview-edge 64–2160, timeout >= 10')
    if not re.fullmatch(r'[A-Za-z0-9_-]+', args.project):
        raise ValueError('Nome de projeto inválido')
    p = ROOT / 'projects' / args.project
    if args.action == 'init':
        if not args.video or bool(args.srt)==bool(args.transcript):
            ap.error('init exige --video e exatamente um de --srt ou --transcript')
        p.mkdir(parents=True, exist_ok=True)
        (p / 'previews').mkdir(exist_ok=True)
        ACTIONS[args.action](p, args)
        return
    meta = read(p / 'meta.json')
    plan = read(p / 'plan.json')
    validate(plan, meta)
    selected(plan,args)
    ACTIONS[args.action](p, args, meta, plan)


if __name__ == '__main__':
    main()
