import React from 'react';
import {AbsoluteFill,useCurrentFrame,useVideoConfig,interpolate,spring} from 'remotion';
import {generated} from './generated';
import {Editorial,editorialScenes} from './examples/editorial';
export type SceneProps={width:number;height:number;fps:number;durationInFrames:number;kind:string;title:string;labels?:string[];values?:number[];unit?:string;mode:'fullscreen'|'overlay';[key:string]:unknown};
const clamp={extrapolateLeft:'clamp',extrapolateRight:'clamp'} as const;
export const Motion:React.FC<SceneProps>=(p)=>{
 const f=useCurrentFrame(),{fps,durationInFrames,width,height}=useVideoConfig();
 const enter=spring({frame:f,fps,config:{damping:18,stiffness:95}});const fade=Math.min(interpolate(f,[0,10],[0,1],clamp),interpolate(f,[Math.max(0,durationInFrames-10),durationInFrames-1],[1,0],clamp));
 const Custom=generated[p.kind]; if(Custom)return <Custom {...p}/>;
 if(Object.hasOwn(editorialScenes,p.kind))return <Editorial {...p}/>;
 const portrait=height>width, w=portrait?820:1500, h=portrait?1050:760;
 const labels=p.labels??[]; const values=p.values??[];const max=Math.max(1,...values.map(Math.abs));
 const progress=interpolate(f,[10,Math.max(11,durationInFrames*.68)],[0,1],clamp);
 const scale=Math.min(width/(portrait?1080:1920),height/(portrait?1920:1080));
 return <AbsoluteFill style={{background:p.mode==='overlay'?'transparent':'#101827',color:'#F8FAFC',fontFamily:'Arial, sans-serif',alignItems:'center',justifyContent:p.mode==='overlay'?'flex-start':'center',paddingTop:p.mode==='overlay'?height*.12:0}}>
 <div style={{width:w*scale, height:(p.mode==='overlay'?h*.62:h)*scale, position:'relative',opacity:p.mode==='overlay'?fade:1}}>
 <div style={{width:w,height:h,transformOrigin:'top left',transform:`scale(${scale*(p.mode==='overlay'?.62:1)})`,position:'absolute',background:p.mode==='overlay'?'#101827':'transparent',borderRadius:36,padding:44,boxSizing:'border-box',display:'flex',flexDirection:'column',justifyContent:'center',gap:48}}>
 <div style={{fontSize:portrait?64:80,fontWeight:800,lineHeight:1.1,transform:`translateY(${(1-enter)*30}px)`,opacity:enter,color:'#FF933B',overflowWrap:'anywhere'}}>{p.title}</div>
 {p.kind==='websocket'?<svg viewBox="0 0 720 360" width="100%"><rect x="12" y="110" width="180" height="140" rx="20" fill="#22334a" stroke="#57D6ED" strokeWidth="3"/><rect x="528" y="110" width="180" height="140" rx="20" fill="#22334a" stroke="#FF933B" strokeWidth="3"/><text x="102" y="185" fill="white" textAnchor="middle" fontSize="28">{labels[0]??'Cliente'}</text><text x="618" y="185" fill="white" textAnchor="middle" fontSize="28">{labels[1]??'Servidor'}</text><path d="M192 160H528 M192 200H528" stroke="#57D6ED" strokeWidth="5" opacity={progress}/><text x="360" y="125" fill="#57D6ED" textAnchor="middle" fontSize="25">Conexão aberta</text>{[0,1,2].map(i=><g key={i} opacity={progress}><circle cx={200+((f*5+i*110)%320)} cy="160" r="10" fill="#57D6ED"/><circle cx={520-((f*5+i*110)%320)} cy="200" r="10" fill="#FF933B"/></g>)}<text x="360" y="295" textAnchor="middle" fill="white" fontSize="25">Mensagens nos dois sentidos</text></svg>:p.kind==='comparison'?<div style={{display:'flex',flexDirection:'column',gap:34}}>{values.map((v,i)=><div key={i}><div style={{fontSize:38,display:'flex',justifyContent:'space-between'}}><span>{labels[i]??`Item ${i+1}`}</span><b>{v}{p.unit??''}</b></div><div style={{height:38,borderRadius:10,background:'#26364a',marginTop:12}}><div style={{height:'100%',width:`${Math.abs(v)/max*progress*100}%`,borderRadius:10,background:i===0?'#FF933B':'#57D6ED'}}/></div></div>)}</div>:<div style={{display:'flex',flexDirection:'column',gap:20}}>{labels.map((l,i)=><div key={i} style={{fontSize:portrait?48:56,opacity:interpolate(f,[i*10,i*10+12],[0,1],clamp),borderLeft:'7px solid #57D6ED',paddingLeft:24}}>{l}</div>)}</div>}
 </div></div></AbsoluteFill>;
};
