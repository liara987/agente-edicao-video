import React from 'react';
import type {SceneProps} from '../scenes';
import type {Theme, ThemeName} from '../design-system/tokens';
import {mix, themes} from '../design-system/tokens';
import {CameraRig, CodeDiff, DataStream, IsoLayer, Node, pace, Stage, Text, Trace, useTime} from '../components/motion';
import type {Pt} from '../components/motion';

type Beat = ReturnType<typeof pace>;
type Art = {p:Beat;c:Theme;wide:boolean};
const label = (str:string,x:number,y:number,c:Theme) => <Text x={x} y={y} align="middle" fill={c.quiet} size={25}>{str}</Text>;
const Caption = ({c,children}:{c:Theme;children:React.ReactNode}) =>
  <Text x={26} y={52} size={35} fill={c.ink} weight={770}>{children}</Text>;

function Doc({x,y,active,c}:{x:number;y:number;active?:boolean;c:Theme}) {
  return <g transform={`translate(${x} ${y})`} stroke={active?c.active:c.line} strokeWidth="3" strokeLinejoin="round">
    <path d="M-32-42H10L32-19V42H-32Z" fill={c.plate}/>
    <path d="M10-42v23h22M-18-5h36m-36 14h29m-29 14h36" fill="none"/>
  </g>;
}

function Rag({p,c}:Art) {
  const encode=p(.10,.29), lookup=p(.32,.54), extract=p(.55,.76), answer=p(.76,.90);
  return <>
    <Caption c={c}>Recuperar antes de responder</Caption>
    <path d="M74 163H566M74 319H566M74 475H566" stroke={c.line} strokeWidth="2" strokeDasharray="3 8"/>
    <g transform={`translate(${mix(102,258,encode)} 132)`}>
      <path d="M-40-32H39q16 0 16 15v25q0 16-16 16H-12l-18 15v-15h-10q-16 0-16-16V-17q0-15 16-15" fill={c.plate} stroke={c.accent} strokeWidth="3" opacity={1-encode}/>
      <Text x={0} y={6} size={28} fill={c.ink} align="middle">{encode<1?'?':''}</Text>
    </g>
    {Array.from({length:5},(_,i)=><rect key={i} x={mix(111,330+i*21,encode)} y={122+(i%3)*7} width="10" height={18+i*4} rx="4" fill={c.accent} opacity={encode}/>)}
    {label(encode<.8?'Pergunta':'Embedding',320,206,c)}
    <DataStream from={[320,226]} to={[320,277]} p={lookup} color={c.accent}/>
    {[180,320,460].map((x,i)=><Doc key={x} x={x} y={321} c={c} active={lookup===1&&i!==0}/>)}
    {label(lookup===1?'Trechos recuperados':'Índice de documentos',320,402,c)}
    {[320,460].map(x=><DataStream key={x} from={[x,416]} to={[320+(x===320?-22:22),465]} p={extract} color={c.active}/>)}
    <path d="M110 489H530L510 577H130Z" fill={c.plate} stroke={extract===1?c.active:c.line} strokeWidth="3"/>
    {answer>0 && <g opacity={answer}><Text x={320} y={536} align="middle" size={33}>Resposta com fontes</Text><path d={`M215 553h${210*answer}`} stroke={c.active} strokeWidth="4"/></g>}
  </>;
}

function Agents({p,c,wide}:Art) {
  const cx=wide?480:320, cy=wide?266:328, d=wide?300:190;
  const dispatch=p(.18,.42,'continuous'), work=p(.41,.62), receive=p(.62,.84,'continuous');
  const roles=[{x:cx-d,y:cy+36,name:'Pesquisar',result:'Fontes'},{x:cx+d,y:cy+36,name:'Validar',result:'Parecer'}];
  return <>
    <Caption c={c}>Dividir tarefas, reunir evidências</Caption>
    <Node x={cx} y={126} label="Coordenação" c={c} on={receive<1} w={229}/>
    {roles.map(({x,y,name,result})=><g key={name}>
      <DataStream from={[cx,171]} to={[x,y-50]} p={dispatch} color={c.accent} bend={-40}/>
      <Node x={x} y={y} label={work===1?result:name} c={c} on={dispatch===1} w={182}/>
      <path d={`M${x-62} ${y+25}h${124*work}`} stroke={c.active} strokeWidth="3" opacity={work>0&&work<1?1:0}/>
      <DataStream from={[x,y+49]} to={[cx+(x<cx?-40:40),cy+170]} p={receive} color={c.active} bend={30}/>
    </g>)}
    <Node x={cx} y={cy+220} label="Síntese" sub={receive===1?'com evidências':undefined} c={c} on={receive===1}/>
  </>;
}

function Signals({p,c}:Art) {
  const set=p(.12,.27), stale=p(.27,.45), read=p(.57,.76), done=p(.78,.92);
  return <>
    <Caption c={c}>Dependências de um signal</Caption>
    <Text x={320} y={137} align="middle" mono size={34} fill={c.accent}>count.set(3)</Text>
    <Node x={238} y={230} label={set<1?'count = 2':'count = 3'} c={c} w={207} on={set>0}/>
    <Node x={500} y={230} label="tema" sub="independente" c={c} w={190}/>
    <DataStream from={[238,278]} to={[238,359]} p={stale} color={c.accent}/>
    <Node x={238} y={409} label={done===1?'double = 6':'double = 4'} sub={done===1?'novo valor':stale===1?'cache inválido':'em cache'} c={c} w={245} on={done===1}/>
    <DataStream from={[500,516]} to={[363,441]} p={read} color={c.active} bend={44} dash/>
    <Text x={503} y={542} align="middle" size={28} fill={c.active}>leitura</Text>
    {label('computed só recalcula ao ler',320,608,c)}
  </>;
}

function Review({p,c}:Art) {
  const mark=p(.13,.28), fix=p(.46,.67), run=p(.73,.92);
  const y=mix(152,108,fix);
  return <>
    <CodeDiff x={32} y={y} w={576} c={c} file="search.ts" focus={1} focusProgress={mark}
      rows={[{text:'const normalize = (q) =>'},{text:fix===1?'+ q.trim().toLowerCase()':'  q.toLowerCase()',kind:fix===1?'add':'context'}]}/>
    {fix<1 && mark>0 && <g opacity={mark*(1-fix)}>
      <Trace d="M404 301Q483 330 480 396" p={mark} color={c.accent}/>
      <Text x={320} y={440} align="middle" fill={c.accent} size={34}>E se houver espaços?</Text>
      <Text x={320} y={484} align="middle" mono fill={c.quiet} size={28}>{'"  Login  "'}</Text>
    </g>}
    {run>0 && <g opacity={run}>
      <path d="M115 474H523" stroke={c.line} strokeWidth="2"/>
      <Text x={320} y={440} align="middle" size={31} fill={c.quiet} mono>{'"  Login  " → "login"'}</Text>
      <Trace d="m153 533 13 12 26-29" p={run} color={c.active} w={6}/>
      <Text x={208} y={542} fill={c.active} size={34}>Teste passou</Text>
    </g>}
  </>;
}

function Debt({p,c}:Art) {
  const add=p(.13,.54,'continuous'), load=p(.51,.7), repair=p(.76,.91,'continuous');
  return <>
    <Caption c={c}>O custo da próxima mudança</Caption>
    <g transform={`translate(320 ${mix(-22,-34,repair)}) rotate(${(load-repair)*5} 0 525)`}>
      <IsoLayer at={[0,500]} w={495} h={170} c={c} active={repair===1}/>
      <IsoLayer at={[0,451]} w={370} h={140} c={c}/>
      <IsoLayer at={[0,451]} w={370} h={140} c={c} z={68} active={add>.25&&repair===0}/>
      <g opacity={add}><IsoLayer at={[0,451]} w={370} h={140} c={c} z={mix(250,136,add)} active={add>0&&repair===0}/></g>
      <g opacity={add}><Text x={0} y={mix(146,224,add)} align="middle" size={34}>Novo requisito</Text></g>
      <g opacity={load*(1-repair)}>
        <Trace d="M-121 505l38-9 22 18 32-9 25 30-14 18" p={load} color={c.alert} w={6}/>
        <Trace d="M-91 525l6 20 19 12" p={load} color={c.alert}/>
      </g>
    </g>
    <Text x={320} y={613} align="middle" size={30} fill={repair===1?c.active:c.quiet}>{repair===1?'Base reforçada':'Atalho acumulado'}</Text>
  </>;
}

function Tokens({p,c}:Art) {
  const split=p(.16,.40), context=p(.39,.64), output=p(.67,.9);
  const groups=[['Bom',' dia','!'],['Oi',',',' tudo',' bem','?']];
  return <>
    <Caption c={c}>A unidade é o token</Caption>
    <Text x={30} y={165} size={49} weight={780}>Bom dia!</Text>
    <path d="M30 195H610" stroke={c.line} strokeWidth="2"/>
    {groups.map((g,r)=>{
      let cursor=30;
      return <g key={r} opacity={r?output:split}>
        <Text x={30} y={r?448:262} size={27} fill={c.quiet}>{r?'Saída':'Entrada'}</Text>
        {g.map((part,i)=>{
          const w=part.length*20+25,x=cursor;cursor+=w+12;
          return <g key={i} transform={`translate(${x} ${mix(r?487:230,r?493:295,r?output:split)})`}>
            <rect width={w} height="63" rx="8" fill={r?c.active:c.accent} opacity={.16+.11*(i%2)}/>
            <path d="M0 62h18" stroke={r?c.active:c.accent} strokeWidth="4"/>
            <Text x={12} y={42} size={30} mono>{part.replace(/^ /,'·')}</Text>
          </g>;
        })}
      </g>;
    })}
    <path d={`M30 395H${30+580*context}`} stroke={c.line} strokeWidth="3" strokeDasharray="8 6"/>
    {label('Segmentação ilustrativa; varia por modelo',320,613,c)}
  </>;
}

function Api({p,c,wide}:Art) {
  const cx=wide?480:320, req=p(.16,.45,'continuous'), res=p(.57,.84,'continuous');
  return <>
    <Caption c={c}>Uma ida. Uma resposta.</Caption>
    <g transform={`translate(${cx-245} 90)`}>
      <rect width="490" height="120" rx="16" fill={c.plate} stroke={c.line} strokeWidth="2"/>
      <path d="M0 35H490" stroke={c.line} strokeWidth="2"/>
      <circle cx="19" cy="18" r="4" fill={c.active}/><circle cx="37" cy="18" r="4" fill={c.line}/>
      <Text x={245} y={85} align="middle" size={34}>{res===1?'Pedidos carregados':'Navegador'}</Text>
    </g>
    <DataStream from={[cx-105,218]} to={[cx-105,385]} p={req} color={c.accent}/>
    <DataStream from={[cx+110,385]} to={[cx+110,218]} p={res} color={c.active}/>
    <Text x={cx-122} y={276} fill={c.accent} size={23} align="end" mono>GET</Text>
    <Text x={cx-122} y={306} fill={c.ink} size={23} align="end" mono>/pedidos</Text>
    <g opacity={req===1?1:.22}>
      <Text x={cx+131} y={276} size={23} fill={c.active} mono>200 OK</Text>
      <Text x={cx+131} y={306} size={23} fill={c.ink} mono>JSON</Text>
    </g>
    <g transform={`translate(${cx} 432)`}>
      <path d="M-126-34H126v74H-126Z" fill={c.plate} stroke={req===1?c.active:c.line} strokeWidth="3"/>
      <path d="M-108 21h36m-36-15h36m155 15h17m-17-15h17" stroke={c.active} strokeWidth="3"/>
      <Text x={0} y={13} align="middle">API</Text>
    </g>
  </>;
}

function Vector({p,c}:Art) {
  const scan=p(.13,.75,'linear'), pick=p(.73,.90), q:Pt=[348,307];
  const points:Pt[]=[[72,340],[145,235],[181,424],[261,193],[288,268],[389,352],[421,256],[491,394],[502,178],[553,285],[465,443],[280,510],[123,167],[215,330]];
  return <>
    <Caption c={c}>Quem está no raio?</Caption>
    {[1,2,3,4,5].map(i=><path key={i} d={`M60 ${100+i*76}H580M${40+i*94} 134V530`} stroke={c.line} strokeWidth="1.5"/>)}
    <path d="M60 130V530H580" stroke={c.line} strokeWidth="3" fill="none"/>
    <circle cx={q[0]} cy={q[1]} r={mix(12,98,scan)} fill={c.active} fillOpacity={.08} stroke={c.active} strokeWidth="2" strokeDasharray="8 10"/>
    {points.map(([x,y],i)=>{
      const inside=Math.hypot(x-q[0],y-q[1])<=98;
      return <g key={i}>
        {inside && pick>0 && <Trace d={`M${q.join(' ')}L${x} ${y}`} p={pick} color={c.active} w={3}/>}
        <circle cx={x} cy={y} r={inside?mix(7,11,pick):7} fill={inside&&pick>0?c.active:c.quiet}/>
      </g>;
    })}
    <path d={`M${q[0]} ${q[1]-16}l16 16-16 16-16-16Z`} fill={c.accent} stroke={c.ink} strokeWidth="2"/>
    {label('Distância euclidiana · raio fixo em 2D',320,594,c)}
  </>;
}

function Perf({p,c}:Art) {
  const elapsed=p(.16,.82,'linear')*120;
  return <>
    <Caption c={c}>Mesmo trabalho, outro tempo</Caption>
    {[{n:'A',ms:120,y:211},{n:'B',ms:72,y:354}].map(({n,ms,y})=>{
      const time=Math.min(elapsed,ms), done=elapsed>=ms-.01, x=96+time/120*484;
      return <g key={n}>
        <Text x={25} y={y+11} size={43} fill={n==='A'?c.accent:c.active}>{n}</Text>
        <path d={`M96 ${y}H580`} stroke={c.line} strokeWidth="3" strokeDasharray="5 10"/>
        <path d={`M96 ${y}H${x}`} stroke={n==='A'?c.accent:c.active} strokeWidth="12" strokeLinecap="round"/>
        <circle cx={x} cy={y} r="13" fill={n==='A'?c.accent:c.active}/>
        <Text x={Math.max(174,x)} y={y-35} align="end" size={37} fill={c.ink} mono>{Math.round(time)} ms</Text>
        {done && <path d={`m${x-14} ${y+36} 7 8 16-19`} stroke={c.ink} fill="none" strokeWidth="4"/>}
      </g>;
    })}
    {[0,40,80,120].map(ms=><g key={ms}><path d={`M${96+ms/120*484} 452v15`} stroke={c.line} strokeWidth="3"/><Text x={96+ms/120*484} y={498} align="middle" size={26} fill={c.quiet}>{ms}</Text></g>)}
    {label('Tempos ilustrativos · não é benchmark',320,589,c)}
  </>;
}

function Refactor({p,c}:Art) {
  const collect=p(.27,.62,'continuous'), proof=p(.69,.92);
  const lines=['users.filter(u => u.active)','     .map(u => u.email)'];
  return <>
    <Caption c={c}>Extrair sem mudar o resultado</Caption>
    <CameraRig focus={[320,324]} p={collect}>
      <rect x="36" y="132" width="568" height="315" rx="18" fill={c.plate} stroke={c.line} strokeWidth="2"/>
      <Text x={60} y={185} fill={c.quiet} size={26} mono>notifications.ts</Text>
      <path d="M36 210H604" stroke={c.line} strokeWidth="2"/>
      <g opacity={collect}>
        <Text x={62} y={266} mono size={29} fill={c.accent}>const activeEmails =</Text>
        <Text x={62} y={412} mono size={29} fill={c.ink}>notify(activeEmails)</Text>
      </g>
      {lines.map((line,i)=><Text key={line} x={mix(81,62,collect)} y={mix(302+i*47,311+i*42,collect)} mono size={29}
        fill={c.ink}>{line}</Text>)}
      <g opacity={1-collect}><Text x={62} y={255} size={29} mono>notify(</Text><Text x={62} y={410} size={29} mono>)</Text></g>
    </CameraRig>
    <Trace d="M145 528H495" p={proof} color={c.active}/>
    <g opacity={proof}><Text x={320} y={579} align="middle" fill={c.active} size={34}>Mesmos destinatários</Text></g>
  </>;
}

export const editorialScenes = {
  'studio-rag': [Rag,'midnight',false,'RAG'],
  'studio-agentes': [Agents,'blueprint',true,'AGENTES DE IA'],
  'studio-signals': [Signals,'paper',false,'ANGULAR SIGNALS'],
  'studio-review': [Review,'midnight',false,'CODE REVIEW'],
  'studio-debito': [Debt,'oxide',false,'DÉBITO TÉCNICO'],
  'studio-tokens': [Tokens,'paper',false,'CONSUMO DE TOKENS'],
  'studio-http': [Api,'blueprint',true,'FRONTEND / BACKEND'],
  'studio-vetorial': [Vector,'midnight',false,'BUSCA VETORIAL'],
  'studio-performance': [Perf,'paper',false,'PERFORMANCE'],
  'studio-refatoracao': [Refactor,'blueprint',false,'REFATORAÇÃO'],
} as const;

export const Editorial:React.FC<SceneProps> = ({kind,mode,theme}) => {
  const {t,length,portrait}=useTime();
  const [Art,defaultTheme,wide,label]=editorialScenes[kind as keyof typeof editorialScenes];
  const selected=typeof theme==='string' && Object.hasOwn(themes,theme)?theme as ThemeName:defaultTheme;
  const index=String(Object.keys(editorialScenes).indexOf(kind)+1).padStart(2,'0');
  return <Stage theme={selected} square={!wide} overlay={mode==='overlay'} texture={kind==='studio-debito'}
    register={{index,label}}>
    <Art p={pace(t,length)} c={themes[selected]} wide={wide&&!portrait}/>
  </Stage>;
};
