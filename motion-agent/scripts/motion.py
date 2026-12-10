import argparse, json, re, subprocess, shutil, hashlib, html
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def write(p,d): p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def run(args,**kw): return subprocess.run([str(x) for x in args],check=True,**kw)
def probe(p): return json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p],capture_output=True,text=True).stdout)
def sec(s):
 h,m,ss=s.replace(',','.').split(':');return int(h)*3600+int(m)*60+float(ss)
def parse_srt(p):
 result=[]
 for block in re.split(r'\n\s*\n',p.read_text(encoding='utf-8-sig').strip()):
  lines=block.splitlines(); i=next((i for i,l in enumerate(lines) if '-->' in l),None)
  if i is None: continue
  a,b=lines[i].split('-->');result.append({'start':sec(a.strip()),'end':sec(b.strip().split()[0]),'text':' '.join(lines[i+1:])})
 return result
def fingerprint(s): return hashlib.sha256(json.dumps({k:s.get(k) for k in ('id','start','end','version','mode','props')},sort_keys=True).encode()).hexdigest()
def asset(p,s): return p/'previews'/f"{s['id']}-v{s['version']}.{'webm' if s['mode']=='overlay' else 'mp4'}"
def validate(plan,meta):
 ids=set(); last=0
 for s in sorted(plan['scenes'],key=lambda s:s['start']):
  if not re.fullmatch(r'[A-Za-z0-9_-]+',s['id']) or s['id'] in ids: raise ValueError('ID inválido ou duplicado')
  ids.add(s['id']);a,b=s['start'],s['end']
  if not 0<=a<b<=meta['duration']+.001 or a<last or b-a<.2: raise ValueError(f"Intervalo inválido: {s['id']}")
  last=b
  if s['mode'] not in ('fullscreen','overlay') or s['status'] not in ('pending','approved','rejected','adjust') or not isinstance(s['version'],int) or s['version']<1: raise ValueError('Cena inválida')
def review_page(p,plan):
 data=json.dumps(plan['scenes'],ensure_ascii=False).replace('<','\\u003c')
 template=(ROOT/'scripts/review.html').read_text(encoding='utf-8'); (p/'review.html').write_text(template.replace('/*SCENES*/[]',data),encoding='utf-8')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('action',choices=['init','render','apply','export']);ap.add_argument('--project',required=True);ap.add_argument('--video');ap.add_argument('--srt');ap.add_argument('--id');ap.add_argument('--review');args=ap.parse_args()
 if not re.fullmatch(r'[A-Za-z0-9_-]+',args.project): raise ValueError('Nome de projeto inválido')
 p=ROOT/'projects'/args.project; p.mkdir(parents=True,exist_ok=True);(p/'previews').mkdir(exist_ok=True)
 if args.action=='init':
  if (p/'meta.json').exists(): raise ValueError('Projeto existente; escolha outro nome')
  v=Path(args.video).resolve(); info=probe(v); stream=next(s for s in info['streams'] if s['codec_type']=='video'); w,h=stream['width'],stream['height']; rotation=next((x.get('rotation',0) for x in stream.get('side_data_list',[]) if 'rotation' in x),0)
  if abs(rotation)%180==90:w,h=h,w
  if w%2 or h%2: raise ValueError('Dimensões ímpares: normalize antes')
  write(p/'meta.json',{'video':str(v),'width':w,'height':h,'duration':float(info['format']['duration']),'fps':30});write(p/'transcript.json',parse_srt(Path(args.srt)));write(p/'plan.json',{'scenes':[]});return
 meta=read(p/'meta.json');plan=read(p/'plan.json');validate(plan,meta)
 if args.action=='render':
  for s in plan['scenes']:
   if s['status'] in ('approved','rejected') or (args.id and s['id']!=args.id): continue
   props={**s['props'],'width':meta['width'],'height':meta['height'],'fps':30,'durationInFrames':round((s['end']-s['start'])*30),'mode':s['mode']}; propfile=p/'previews'/f"{s['id']}.json";write(propfile,props)
   target=asset(p,s);cmd=['npx.cmd' if __import__('os').name=='nt' else 'npx','remotion','render','src/index.tsx','MotionScene',str(target),'--props='+str(propfile),'--overwrite']
   if s['mode']=='overlay':cmd+=['--codec=vp9','--image-format=png','--pixel-format=yuva420p']
   run(cmd,cwd=ROOT/'engine');s['renderFingerprint']=fingerprint(s);s['qa']='pending';write(p/'plan.json',plan)
   for name,t in [('start',0),('middle',(s['end']-s['start'])/2),('end',max(0,s['end']-s['start']-.1))]:run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',target,'-frames:v','1',p/'previews'/f"{s['id']}-{name}.png"])
  review_page(p,plan)
 elif args.action=='apply':
  decisions=read(Path(args.review));byid={s['id']:s for s in plan['scenes']}
  for d in decisions:
   s=byid[d['id']]; status=d['status']
   if d['version']!=s['version'] or d.get('renderFingerprint')!=s.get('renderFingerprint'): raise ValueError('Revisão desatualizada')
   if status not in ('pending','approved','rejected','adjust'):raise ValueError('Status inválido')
   if status=='approved' and (not asset(p,s).exists() or s.get('renderFingerprint')!=fingerprint(s)):raise ValueError('Preview ausente ou desatualizado')
   s.setdefault('feedback',[]).append({'version':s['version'],'status':status,'text':d.get('feedback','')});s['status']=status
  write(p/'plan.json',plan);review_page(p,plan)
 elif args.action=='export':
  if any(s['status'] not in ('approved','rejected') for s in plan['scenes']):raise ValueError('Existem cenas pendentes')
  approved=[s for s in plan['scenes'] if s['status']=='approved'];cmd=['ffmpeg','-v','error','-y','-i',meta['video']];filters=['[0:v]setpts=PTS-STARTPTS[base0]']
  for i,s in enumerate(approved,1):
   if s.get('qa')!='passed' or s.get('renderFingerprint')!=fingerprint(s) or not asset(p,s).exists():raise ValueError('QA ou render inválido: '+s['id'])
   if s['mode']=='overlay':cmd+=['-c:v','libvpx-vp9']
   cmd+=['-i',asset(p,s)];filters.append(f'[{i}:v]setpts=PTS-STARTPTS+{s["start"]}/TB[scene{i}]');filters.append(f"[base{i-1}][scene{i}]overlay=eof_action=pass:repeatlast=0:enable='gte(t,{s['start']})*lt(t,{s['end']})'[base{i}]")
  cmd+=['-filter_complex',';'.join(filters),'-map',f'[base{len(approved)}]','-map','0:a?','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',p/'final.mp4'];run(cmd)
if __name__=='__main__':main()
