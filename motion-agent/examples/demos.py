"""Build a public synthetic fixture; no source footage, network or new captions."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = [
    ('rag','data-flow','RAG','A pergunta vira embedding. Recuperamos trechos relevantes. Com o contexto, o modelo escreve a resposta.','Pergunta isolada','Embedding, recuperação e resposta com fontes','embedding','Recuperar documentos','midnight'),
    ('agentes','diagram','Agentes de IA','A coordenação distribui pesquisa e validação. As evidências retornam e são reunidas na síntese.','Solicitação única','Duas evidências reunidas','validação','Retorno e consolidação','blueprint'),
    ('signals','node-graph','Angular Signals','Mudar count invalida o cache de double, sem afetar tema. Uma nova leitura recalcula o valor.','Cache válido','Valor atualizado depois da leitura','cache','Invalidar o dependente','paper'),
    ('review','code-animation','Code Review','A revisão identifica espaços na entrada. O ajuste remove esses espaços. Um teste confirma o comportamento.','Código sem normalizar espaços','Teste da entrada com espaços passa','espaços','Destacar e corrigir a linha','midnight'),
    ('debito','visual-metaphor','Débito técnico','Um atalho na base aumenta o custo quando um requisito chega. Reforçar a base facilita a próxima mudança.','Base frágil','Estrutura reforçada para a próxima mudança','requisito','A carga revela a fragilidade','oxide'),
    ('tokens','kinetic-typography','Consumo de tokens','O texto de entrada e o de saída são divididos em tokens. A segmentação varia conforme o modelo.','Texto contínuo','Entrada e saída segmentadas','entrada','Segmentar a primeira frase','paper'),
    ('http','ui-motion','Frontend e backend','O navegador envia uma solicitação para a API. O backend responde com JSON, e a interface atualiza.','Navegador antes da requisição','Resposta aparece no navegador','JSON','Retornar a resposta à origem','blueprint'),
    ('vetorial','particle','Busca vetorial','Marcamos o vetor de consulta num plano. A distância euclidiana identifica os pontos dentro do raio neste exemplo.','Consulta e pontos distribuídos','Vizinhos ligados à consulta','raio','Revelar a vizinhança local','midnight'),
    ('performance','split-screen','Comparação de performance','Duas implementações fazem a mesma tarefa. Os tempos ilustrativos aparecem no mesmo relógio; não são um benchmark.','Duas tarefas no mesmo ponto','Comparação no mesmo eixo','tempos','Parar cada trilha no seu tempo','paper'),
    ('refatoracao','state-transformation','Refatoração','Extraímos a seleção de destinatários para uma variável. O filtro e o mapeamento continuam iguais.','Expressão inline','Expressão equivalente com nome','seleção','Manter as linhas ao extrair a variável','blueprint'),
]

STAGING=[
    (1.16,'Três níveis: pergunta e embedding no alto, documentos no meio, resposta embaixo.'),
    (4.40,'A coordenação no alto distribui entre duas funções; os resultados convergem por canais distintos.'),
    (2.54,'Uma trilha vertical muda o dependente; o tema fica isolado à direita.'),
    (1.65,'Editor no alto; o comentário e o teste ocupam a área de resposta abaixo.'),
    (2.20,'Pilha isométrica abaixo do título; a carga desce no eixo da base.'),
    (2.18,'Espaço branco e duas linhas tipográficas segmentadas, deslocadas verticalmente.'),
    (4.00,'Navegador acima e API abaixo; ida à esquerda, retorno à direita.'),
    (4.64,'A consulta fica fixa; pontos mudam de destaque somente dentro do raio.'),
    (3.50,'Duas pistas empilhadas e eixo comum, ambas no mesmo relógio.'),
    (3.22,'Um plano de código aproxima o bloco deslocado; o mesmo resultado aparece abaixo.'),
]

ALTERNATIVES=[
    'Um plano de vizinhança 2D explica similaridade, mas sozinho não mostra geração.',
    'Troca de mensagens num terminal; explicaria o payload, mas não a divisão de trabalho.',
    'Mostrar o código Angular completo; consumiria o tempo dedicado à invalidação.',
    'Split-screen antes/depois; esconderia o comentário que motiva a mudança.',
    'Linha do tempo de esforço; sem dados, criaria uma medida falsa do custo.',
    'Medidor de consumo; o público ainda precisa entender o que o medidor conta.',
    'Captura de uma ferramenta de rede; exigiria ler várias colunas pequenas.',
    'Projeção 3D; sem outra dimensão útil, dificultaria comparar as distâncias.',
    'Dois números finais; esconderiam o instante em que um processo termina primeiro.',
    'Diff com linhas removidas e adicionadas; não evidencia tanto o que permanece igual.',
]


def save(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--project',default='vitrine-motion')
    parser.add_argument('--browser-executable')
    parser.add_argument('--landscape',action='store_true')
    parser.add_argument('--concurrency',type=int,default=4)
    opt=parser.parse_args()
    if not opt.project or not all(c.isascii() and (c.isalnum() or c in '_-') for c in opt.project):
        parser.error('Nome de projeto inválido')
    work=ROOT/'projects'/opt.project
    if work.exists():
        parser.error('Projeto já existe; use outro nome ou retome por motion.py')
    work.mkdir(parents=True)
    transcript=[]
    shots=[]
    for i,(key,style,title,phrase,initial,final,cue,action,theme) in enumerate(DEMO):
        a=1+i*7
        offset,layout=STAGING[i]
        transcript.append({'start':a,'end':a+6,'text':phrase})
        shots.append(dict(id=key,start=a,end=a+6,style=style,concept=title,mode='fullscreen',
                          initial=initial,final=final,layout=layout,
                          intent='Explicar uma mudança, sem depender de legenda.',tone='Didático',
                          audience='Desenvolvedores iniciantes',complexity='Um conceito em seis segundos',
                          benefit=f'{initial} → {final}',camera='Fixa, exceto quando a mudança pede aproximação.',
                          transition='Corte na pausa para retornar ao plano-base.',
                          ideas=[f'Simular a ação: {action}',ALTERNATIVES[i]],choice=0,
                          events=[{'at':a+offset,'cue':cue,'action':action}],
                          props={'kind':f'studio-{key}','title':title,'theme':theme}))
    direction={'palette':'Papéis claros, laboratório azul, tinta violeta e cobre',
               'typography':'Sans editorial e monoespaçada para código','composition':'Um foco por quadro',
               'lighting':'Luz direcional suave','depth':'Projeção e contraste quando explicam a relação',
               'perspective':'Ortográfica em diagramas; isométrica na estrutura',
               'framing':'Respeitar as áreas seguras da entrega','rhythm':'Um evento visível, depois leitura',
               'camera':'Fixa ou aproximação suave','transitions':'Corte junto à mudança de frase',
               'references':['https://github.com/3b1b/videos','https://blog.bytebytego.com/p/why-is-restful-api-so-popular',
                             'https://developer.apple.com/videos/play/wwdc2018/803/']}
    save(work/'script.json',transcript)
    save(work/'brief.json',{'direction':direction,'shots':shots})
    base=work/'fixture.mp4'
    dim='960x540' if opt.landscape else '540x960'
    subprocess.run(['ffmpeg','-nostdin','-v','error','-n','-f','lavfi','-i',
                    f'color=c=0x191d29:s={dim}:r=30:d=71','-f','lavfi','-i',
                    'anullsrc=r=48000:cl=stereo','-t','71','-c:v','libx264','-preset','ultrafast',
                    '-pix_fmt','yuv420p','-c:a','aac',str(base)],check=True)
    def motion(action,*args):
        subprocess.run([sys.executable,str(ROOT/'scripts'/'motion.py'),action,
                        '--project',opt.project,*map(str,args)],check=True)
    motion('init','--video',base,'--transcript',work/'script.json')
    motion('storyboard','--storyboard',work/'brief.json')
    browser=['--browser-executable',opt.browser_executable] if opt.browser_executable else []
    motion('render','--preview-edge','540','--concurrency',opt.concurrency,*browser)
    motion('evaluate')
    motion('preview','--preview-edge','540')


if __name__=='__main__':
    main()
