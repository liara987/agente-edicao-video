import React, {useId} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {camera, light, mix, safe, surfaces, themes, transition, type} from '../design-system/tokens';
import type {Theme, ThemeName} from '../design-system/tokens';

export type Pt = [number, number];
export const useTime = () => {
  const f = useCurrentFrame();
  const {fps,durationInFrames,width,height}=useVideoConfig();
  return {t:f/fps, length:durationInFrames/fps, portrait:height>width};
};

export function Stage({theme, children, overlay=false, square=false, texture=false, register}:{
  theme:ThemeName; children:React.ReactNode; overlay?:boolean; square?:boolean; texture?:boolean;
  register?:{index:string; label:string};
}) {
  const {width,height}=useVideoConfig();
  const c=themes[theme], m=height>width?safe.portrait:safe.landscape;
  const id=useId();
  return <AbsoluteFill style={{background:overlay?'transparent':c.bg,color:c.ink,fontFamily:type.sans}}>
    {!overlay && <svg width={width} height={height} style={{position:'absolute'}}>
      <defs>
        <radialGradient id={`${id}-key`} cx={light.key.x} cy={light.key.y} r=".8">
          <stop stopColor={c.plate}/><stop offset="1" stopColor={c.bg}/>
        </radialGradient>
        <pattern id={`${id}-dots`} width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="1" fill={c.line}/>
        </pattern>
      </defs>
      <rect width="100%" height="100%" fill={`url(#${id}-key)`}/>
      {texture && <rect width="100%" height="100%" fill={`url(#${id}-dots)`} opacity=".44"/>}
    </svg>}
    {!overlay && register && <div style={{
      position:'absolute',left:width*m.left,right:width*m.right,top:height*m.top,
      display:'flex',alignItems:'center',gap:width*.024,
      fontSize:Math.max(12,Math.min(width,height)*.027),letterSpacing:'.13em',
      color:c.quiet,fontFamily:type.mono,fontWeight:650,
    }}>
      <span style={{color:c.active}}>{register.index}</span>
      <span>{register.label}</span>
      <span style={{height:1,background:c.line,flex:1}}/>
    </div>}
    <svg x={0} y={0} viewBox={square || height>width?'0 0 640 640':'0 0 960 540'}
      style={{position:'absolute',left:width*m.left,top:height*(m.top+(register&&!overlay?.047:0)),
        width:width*(1-m.left-m.right),height:height*(1-m.top-m.bottom-(register&&!overlay?.047:0)),overflow:'visible'}}>
      {children}
    </svg>
  </AbsoluteFill>;
}

export function CameraRig({focus=[320,320], p=0, preset='inspect', children}:{
  focus?:Pt;p?:number;preset?:keyof typeof camera;children:React.ReactNode;
}) {
  return <g transform={`translate(${focus.join(' ')}) scale(${mix(1,camera[preset],p)}) translate(${-focus[0]} ${-focus[1]})`}>{children}</g>;
}

export function Text({x,y,children,size=type.label,fill,align='start',mono=false,weight=600}:{
  x:number;y:number;children:React.ReactNode;size?:number;fill?:string;align?:'start'|'middle'|'end';mono?:boolean;weight?:number;
}) {
  return <text x={x} y={y} fill={fill??'currentColor'} textAnchor={align} fontSize={size} fontWeight={weight} xmlSpace="preserve"
    fontFamily={mono?type.mono:undefined}>{children}</text>;
}

export function DataStream({from,to,p,color,active=p>0&&p<1,bend=0,dash=false}:{
  from:Pt;to:Pt;p:number;color:string;active?:boolean;bend?:number;dash?:boolean;
}) {
  const [x,y]=from, [u,v]=to;
  const cx=(x+u)/2, cy=(y+v)/2+bend, q=1-p;
  const start=[q*q*x+2*q*p*cx+p*p*u,q*q*y+2*q*p*cy+p*p*v];
  const a=Math.atan2(v-cy,u-cx)*180/Math.PI;
  return <g>
    <path d={`M${x} ${y} Q${cx} ${cy} ${u} ${v}`} fill="none" stroke={color} strokeWidth="3" opacity={active?.85:.36} strokeDasharray={dash?'8 9':undefined}/>
    <path d="m-12 -8 12 8 -12 8" transform={`translate(${u} ${v}) rotate(${a})`} fill="none" stroke={color} strokeWidth="3"/>
    {active && <g transform={`translate(${start.join(' ')})`}><circle r="16" fill={color} opacity=".18"/><circle r="8" fill={color}/></g>}
  </g>;
}

export function Node({x,y,label,sub,c,on=false,w=186}:{x:number;y:number;label:string;sub?:string;c:Theme;on?:boolean;w?:number}) {
  return <g transform={`translate(${x} ${y})`}>
    <rect x={-w/2} y={-43} width={w} height="86" rx={surfaces.radius} fill={c.plate} stroke={on?c.active:c.line} strokeWidth={on?3:2}/>
    <Text x={0} y={sub?-3:10} fill={on?c.active:c.ink} align="middle">{label}</Text>
    {sub && <Text x={0} y={25} fill={c.quiet} align="middle" size={type.detail}>{sub}</Text>}
  </g>;
}

export function CodeDiff({x,y,w,c,file,rows,focus=-1,focusProgress=1}:{
  x:number;y:number;w:number;c:Theme;file:string;
  rows:{text:string;kind?:'remove'|'add'|'context'}[];focus?:number;focusProgress?:number;
}) {
  return <g transform={`translate(${x} ${y})`} style={{filter:surfaces.shadow}}>
    <rect width={w} height={80+rows.length*49} rx="18" fill={c.plate} stroke={c.line} strokeWidth="2"/>
    <Text x={22} y={37} fill={c.quiet} size={25} mono>{file}</Text>
    <path d={`M0 56H${w}`} stroke={c.line} strokeWidth="2"/>
    {rows.map(({text,kind},i)=>{
      const color=kind==='add'?c.active:kind==='remove'?c.alert:c.ink;
      return <g key={i} transform={`translate(0 ${80+i*49})`}>
        {i===focus && <rect x="12" y="-16" width={(w-24)*focusProgress} height="43" rx="6" fill={c.accent} opacity=".24"/>}
        <Text x={22} y={14} fill={color} size={29} mono>{text}</Text>
      </g>;
    })}
  </g>;
}

export function IsoLayer({at, w,h, z=0,c,active=false,children}:{
  at:Pt;w:number;h:number;z?:number;c:Theme;active?:boolean;children?:React.ReactNode;
}) {
  const [x,y]=at;
  return <g transform={`translate(${x} ${y-z})`} stroke={active?c.active:c.line} strokeWidth="2" strokeLinejoin="round">
    <path d={`M${-w/2} 0 0 ${h/2} ${w/2} 0 V18 L0 ${h/2+18} ${-w/2} 18Z`} fill={c.bg}/>
    <path d={`M${-w/2} 0 0 ${-h/2} ${w/2} 0 0 ${h/2}Z`} fill={c.plate}/>
    {children}
  </g>;
}

export function Trace({d,p,color,w=4}:{d:string;p:number;color:string;w?:number}) {
  return <path d={d} pathLength="1" strokeDasharray="1" strokeDashoffset={1-p} fill="none" stroke={color} strokeWidth={w} strokeLinecap="round"/>;
}

export const pace = (t:number, length:number) => (from:number,to:number,curve?:Parameters<typeof transition>[3]) =>
  transition(t/length,from,to,curve);
