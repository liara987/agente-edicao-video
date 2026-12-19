import argparse
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))

import motion
from storyboard import compile_board
from visual_qa import WEIGHTS, media_issues, retry_allowed, score


class ScoreTest(unittest.TestCase):
    technical = {'evidence':'a','blockers':[]}
    policy = {'minimum':85}

    def assessment(self):
        return {'reviewer':'reviewer','evidence':'a','recommendation':'Hold the result.',
                'blockers':[],'criteria':{k:{'points':v,'why':'Visible.'} for k,v in WEIGHTS.items()}}

    def test_pending_without_sight_and_absolute_blocker(self):
        self.assertIsNone(score(self.technical,None,self.policy)['score'])
        data=self.assessment()
        data['blockers']=['clipping']
        self.assertEqual(score(self.technical,data,self.policy)['status'],'failed')
        self.assertEqual(score(self.technical,data,self.policy)['score'],100)

    def test_reject_stale_evidence_and_below_threshold(self):
        data=self.assessment()
        data['evidence']='b'
        with self.assertRaises(ValueError):
            score(self.technical,data,self.policy)
        data['evidence']='a'
        data['criteria']['relevance']['points']=9
        self.assertEqual(score(self.technical,data,self.policy)['status'],'failed')

    def test_refinement_counts_distinct_failures_only(self):
        history=[{'key':'a','status':'failed'}]*2
        self.assertTrue(retry_allowed(history,2))
        self.assertFalse(retry_allowed(history+[{'key':'b','status':'failed'}],2))

    def test_overlay_rejects_missing_alpha_tag_and_wrong_fps(self):
        checks=media_issues({'streams':[{'codec_type':'video','width':360,'height':640,
                                        'codec_name':'vp9','avg_frame_rate':'25/1'}],
                             'format':{'duration':'2'}},{'size':[360,640],'fps':30,'frames':60},True)
        self.assertEqual(set(checks),{'render_error','duration'})


class StoryboardTest(unittest.TestCase):
    transcript=[{'start':1,'end':2,'text':'A busca falha.'}]
    meta={'duration':3}
    catalog={'ui-motion': []}

    def author(self):
        shot = dict.fromkeys(('concept','intent','tone','audience','complexity','benefit',
                              'initial','final','layout','camera','transition'),'Test')
        shot.update(id='search',start=1,end=2,style='ui-motion',ideas=['UI','Keep camera'],
                    choice=0,mode='fullscreen',props={'kind':'sample','title':'Busca'},
                    events=[{'at':1.4,'cue':'falha','action':'Show empty results'}])
        direction = dict.fromkeys(('palette','typography','composition','lighting','depth',
                                   'perspective','framing','rhythm','camera','transitions'),'Test')
        direction['references']=['https://example.org/a','https://example.org/b']
        return {'direction':direction,'shots':[shot]}

    def test_compiles_pending_with_literal_quote(self):
        scene=compile_board(self.author(),self.transcript,self.meta,self.catalog)['scenes'][0]
        self.assertEqual((scene['status'],scene['quote']),('pending','A busca falha.'))

    def test_bad_cue_and_overlapping_shots(self):
        b=self.author()
        b['shots'][0]['events'][0]['cue']='benches'
        with self.assertRaises(ValueError):
            compile_board(b,self.transcript,self.meta,self.catalog)
        b=self.author()
        b['shots'].append({**b['shots'][0],'id':'same-time'})
        with self.assertRaises(ValueError):
            compile_board(b,self.transcript,self.meta,self.catalog)

    def test_rejects_pip_outside_canvas(self):
        b=self.author()
        b['shots'][0].update(mode='pip',placement={'x':.8,'y':.1,'width':.4,'height':.2})
        with self.assertRaises(ValueError):
            compile_board(b,self.transcript,self.meta,self.catalog)


class ApprovalTest(unittest.TestCase):
    def test_export_requires_confirmation_and_resolution(self):
        plan={'workflow':2,'scenes':[{'status':'pending'}]}
        with self.assertRaisesRegex(ValueError,'confirm'):
            motion.export_video(Path('.'),argparse.Namespace(confirm=False),{},plan)
        with self.assertRaisesRegex(ValueError,'pendentes'):
            motion.export_video(Path('.'),argparse.Namespace(confirm=True),{},plan)

    def test_modern_approval_cannot_reuse_an_old_assessment(self):
        s={'qa':'passed','render':{'sha256':'new'},
           'evaluation':{'status':'passed','evidence':'old'}}
        self.assertFalse(motion.passed(s,True))
        s['evaluation']['evidence']='new'
        self.assertTrue(motion.passed(s,True))

    def test_asset_change_blocks_review_of_same_scene_version(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)
            (p/'previews').mkdir()
            scene={'id':'review','version':1,'mode':'fullscreen','props':{'kind':'review'}}
            target=motion.asset(p,scene)
            target.write_bytes(b'asset')
            scene['renderFingerprint']=motion.fingerprint(scene)
            scene['render']={'engine':'before','sha256':motion.digest(target)}
            self.assertEqual(motion.verified(p,scene,'before'),target)
            with self.assertRaisesRegex(ValueError,'mudou'):
                motion.verified(p,scene,'after')
            target.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError,'mudou'):
                motion.verified(p,scene,'before')

    def test_feedback_report_excludes_private_comments(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            p=root/'projects'/'sample'
            p.mkdir(parents=True)
            scene={'id':'review','status':'pending','version':1,'renderFingerprint':'fingerprint'}
            plan={'scenes':[scene]}
            base={'id':'review','version':1,'renderFingerprint':'fingerprint','status':'adjust'}
            decisions=p/'review.json'
            motion.write(decisions,[{**base,'feedback':'Private note'},
                                    {**base,'feedback':'Prefer a hold','remember':True}])
            with patch.object(motion,'ROOT',root), patch.object(motion,'review_page'):
                motion.apply_review(p,argparse.Namespace(review=decisions),{},plan)
                motion.feedback_report(p,None,{},plan)
            self.assertEqual([f['text'] for f in motion.read(p/'preferences-review.json')],['Prefer a hold'])


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'),'FFmpeg required')
class CompositorTest(unittest.TestCase):
    def test_fullscreen_bounds_and_alpha_pip_preserve_audio(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)
            base,full,alpha,out = [p/n for n in ('base.mp4','full.mp4','alpha.webm','preview.mp4')]
            ff=['ffmpeg','-nostdin','-v','error']
            motion.run([*ff,'-f','lavfi','-i','color=blue:s=160x90:r=30:d=2','-f','lavfi',
                        '-i','sine=frequency=720:sample_rate=48000:duration=2','-c:v','libx264','-c:a','aac',base])
            motion.run([*ff,'-f','lavfi','-i','color=red:s=160x90:r=30:d=0.6','-c:v','libx264',full])
            motion.run([*ff,'-f','lavfi','-i',
                        'color=red:s=160x90:r=30:d=0.5,format=yuva420p,geq=lum=81:cb=90:cr=240:a=if(gt(X\\,80)\\,255\\,0)',
                        '-c:v','libvpx-vp9','-pix_fmt','yuva420p',alpha])
            meta={'video':str(base),'width':160,'height':90,'fps':30}
            entries=[(dict(mode='fullscreen',start=.2,end=.8),full),
                     (dict(mode='pip',start=1.,end=1.5,placement=dict(x=.25,y=.2,width=.5,height=.5)),alpha)]
            motion.compose(out,meta,entries,[160,90],True,argparse.Namespace(timeout=30))

            def rgb(t,x=80,y=45):
                return motion.run([*ff,'-ss',str(t),'-i',out,'-vf',f'crop=2:2:{x}:{y},format=rgb24',
                                   '-frames:v','1','-f','rawvideo','-'],capture_output=True).stdout[:3]

            for frame,red in [(5,False),(6,True),(23,True),(24,False)]:
                r,_,b=rgb(frame/30)
                self.assertEqual(r>b,red,f'frame {frame}')
            r,_,b=rgb(1.2,52,39)
            self.assertLess(r,b,'alpha should reveal the source behind PiP')
            r,_,b=rgb(1.2,108,39)
            self.assertGreater(r,b,'opaque pixels must be visible inside the PiP rectangle')

            def audio_hash(path):
                return motion.run([*ff,'-i',path,'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-'],
                                  capture_output=True).stdout

            self.assertEqual(audio_hash(base),audio_hash(out))


if __name__=='__main__':
    unittest.main()
