# agente-edicao-video

Manual do repositório local de edição de vídeo assistida por agente de IA.

**Para quem é:** você, que grava aulas, lives ou sessões de estudo e quer
transformar o material bruto em cortes longos (16:9) e curtos verticais
(9:16) — e, opcionalmente, motion graphics contextuais sobre a fala.

**O que é:** um conjunto de *skills* (receitas e roteiros para o agente) +
scripts ffmpeg/faster-whisper + um motor de animação Remotion. Não há serviço
hospedado nem modelo de IA embutido: um agente de IA da sua escolha
(Claude, Codex, Gemini, Devin ou equivalente, com acesso ao terminal e ao
sistema de arquivos) lê `AGENTS.md`, interpreta a transcrição, propõe temas,
renderiza prévias e só exporta após a sua aprovação.

## Índice

- [1. Instalação](#1-instalação)
- [2. Organização da pasta `workspace/`](#2-organização-da-pasta-workspace)
- [3. Escolhendo e iniciando o agente de IA](#3-escolhendo-e-iniciando-o-agente-de-ia)
- [4. Fluxo completo de edição](#4-fluxo-completo-de-edição)
- [5. Legendas e motion graphics (opcionais)](#5-legendas-e-motion-graphics-opcionais)
- [6. Estrutura do repositório](#6-estrutura-do-repositório)
- [7. Problemas comuns](#7-problemas-comuns)
- [8. Direitos e licenças](#8-direitos-e-licenças)

## 1. Instalação

### 1.1 Clonar o repositório

```bash
git clone https://github.com/liara987/agente-edicao-video.git
cd agente-edicao-video
```

Pré-requisito: `git` instalado ([git-scm.com](https://git-scm.com/downloads);
no Windows, o Git for Windows já inclui o Git Bash usado nas receitas).

### 1.2 FFmpeg e ffprobe

Obrigatórios em tudo — é o motor de corte, encode e inspeção.

- **Windows:** `winget install --id Gyan.FFmpeg -e` (build de
  [gyan.dev](https://www.gyan.dev/ffmpeg/builds/)); alternativas:
  `choco install ffmpeg` ou `scoop install ffmpeg`.
- **macOS:** `brew install ffmpeg`
- **Linux (Debian/Ubuntu):** `sudo apt install ffmpeg`

Verifique em um terminal novo:

```bash
ffmpeg -version
ffprobe -version
```

### 1.3 Python 3.10+ (análise e legendas)

Necessário para transcrição local com faster-whisper, detecção de GPU e
scripts auxiliares. Baixe em [python.org](https://www.python.org/downloads/)
(no Windows, marque “Add python to PATH”) ou use o gerenciador da sua
distribuição.

```powershell
# Windows (PowerShell)
py -3 -m venv .venv
```

```bash
# Linux / macOS
python3 -m venv .venv
```

Ativação por plataforma:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# Git Bash no Windows
source .venv/Scripts/activate
```

```bash
# Linux / macOS
source .venv/bin/activate
```

```bash
python -m pip install faster-whisper numpy
```

### 1.4 GPU (opcional, autodetectada)

Não é obrigatória. As receitas testam os **encoders** disponíveis em tempo
de execução via `gpu_probe.py` (NVENC etc., não o Whisper) e escolhem os
parâmetros conforme o resultado — nunca edite parâmetros de placa no
código:

```bash
python .agents/skills/video-editing/scripts/gpu_probe.py
```

### 1.5 Node (npm) — dois usos independentes

Node/npm entra em dois lugares, para necessidades diferentes:

- **CLIs de agente via npm:** Codex e Gemini CLI se instalam com
  `npm install -g` (item 3). Se você escolher um deles, instale o Node em
  [nodejs.org](https://nodejs.org/) — siga o requisito de versão de cada
  ferramenta.
- **Motor de motion graphics (opcional):** se for animar, rode também

```bash
npm ci --prefix motion-agent/engine
```

O Remotion pode baixar Chromium no primeiro render (requer rede; licença em
<https://www.remotion.dev/license>). Para usar apenas a edição de vídeo,
não é preciso instalar o Remotion.

### 1.6 Shell

As receitas são escritas em **Bash**. No Windows, use o Git Bash (instalado
com o Git) ou WSL. Pequenos trechos marcados como PowerShell são exceções
indicadas no texto.

## 2. Organização da pasta `workspace/`

`workspace/` é a sua área privada: todo o conteúdo é ignorado pelo git
(apenas `workspace/README.md` é versionado). Convenção sugerida — crie você
mesma quando precisar, nada é criado automaticamente:

- `workspace/entrada/` — gravações e mídias de entrada
- `workspace/trabalho/` — transcrições, análises e prévias leves descartáveis
- `workspace/finais/` — vídeos aprovados para entrega

```powershell
# PowerShell
mkdir workspace\entrada, workspace\trabalho, workspace\finais
```

```bash
# Bash
mkdir -p workspace/entrada workspace/trabalho workspace/finais
```

**Pasta de saída:** decida **antes** do primeiro pedido onde os finais serão
gravados e informe o caminho ao agente no brief (ex.: `workspace/finais` ou
`D:\Videos finais` no Windows, se o disco existir). Crie a pasta escolhida
se necessário; se o disco estiver indisponível ou sem permissão, avise antes
de mudar o destino — não há fallback silencioso.

## 3. Escolhendo e iniciando o agente de IA

O repositório funciona com qualquer agente que tenha **acesso ao seu sistema
de arquivos e a um terminal** — edição de vídeo exige rodar ffmpeg e ler
seus MP4s locais. Um chat somente-web, sem acesso a FS+shell, não consegue
renderizar nada aqui.

**Ferramentas locais vs. provedor:** o agente é um software cliente; a
conta, os dados enviados ao modelo e eventuais cobranças são do provedor
correspondente. O que o provedor recebe depende da ferramenta (trechos de
texto, comandos, planos e, em agentes remotos, a própria mídia). Consulte os
termos de cada um antes de enviar conteúdo sensível.

**Em todos os guias abaixo:** inicie o agente **uma única vez**, a partir da
pasta clonada e com o `.venv` ativado, conclua a autenticação e cole o
prompt do final da seção.

### Claude Code

Fonte oficial: <https://code.claude.com/docs/en/quickstart>

1. Instale conforme o quickstart oficial.
2. Entre na pasta clonada e ative o `.venv`.
3. Rode `claude` e conclua o login quando solicitado.
4. “Leia AGENTS.md.” e depois cole o prompt do final da seção.

### Codex (OpenAI)

Fonte oficial: <https://github.com/openai/codex>

1. `npm install -g @openai/codex`
2. Entre na pasta clonada e ative o `.venv`.
3. Rode `codex` e conclua o *sign in*.
4. “Leia AGENTS.md.” e depois cole o prompt do final da seção.

### Gemini CLI

Fonte oficial: <https://github.com/google-gemini/gemini-cli>

1. `npm install -g @google/gemini-cli`
2. Entre na pasta clonada e ative o `.venv`.
3. Rode `gemini` e conclua o *sign in* com um método de autenticação
   elegível (a disponibilidade de camada gratuita varia — confira no site).
4. “Leia AGENTS.md.” e depois cole o prompt do final da seção.

### Devin CLI (local)

Fonte oficial: <https://docs.devin.ai/cli/index>

1. Instale conforme o instalador oficial.
2. `devin auth login`.
3. Entre na pasta clonada, ative o `.venv` e rode `devin`.
4. “Leia AGENTS.md.” e depois cole o prompt do final da seção.

### Devin Cloud (remoto)

Fluxo diferente, porque a VM não vê o seu `D:`:

1. Inicie com `devin --cloud`.
2. Antes da primeira mensagem, anexe o repositório com `/repo`.
3. Envie a mídia privada (que você tem direito de subir) para a VM pelo
   mecanismo de upload/mount da ferramenta — **não** por git e não espere
   que `D:\` exista lá.
4. Com o repo selecionado, peça ao agente para **preparar e verificar as
   dependências dentro da VM** (ffmpeg, Python, pacotes) e confirmar o
   caminho real da mídia antes de editar qualquer vídeo.
5. Trabalhe normalmente; ao final, baixe os artefatos aprovados **antes**
   de desligar a VM.
6. A mesma ressalva vale para outros agentes remotos: o sistema de
   arquivos e as dependências da sessão remota não são os da sua máquina.

### Conteúdo para começar

Se você ainda não tem gravação, um primeiro teste simples: grave uma
explicação curta com áudio limpo (tela + voz, poucos minutos) e copie o
arquivo original para `workspace/entrada/aula.mp4`.

### Primeiro pedido (copie e cole)

```text
Leia AGENTS.md. Minha gravação é workspace/entrada/aula.mp4. Quero um curto
para quem nunca viu a aula. Salve a entrega em workspace/finais. Primeiro
liste os temas com horários e duração estimada, sem exportar.
```

## 4. Fluxo completo de edição

O agente segue esta sequência — e você pode cobrá-la a qualquer momento:

1. **Brief:** você diz o que quer e para quem é. Dois formatos:
   **longo 16:9** (horizontal, estritamente **mais de 10 minutos**, ex.:
   YouTube) ou **curto 9:16** (vertical, **até 3 minutos**, ex.:
   Reels/Shorts/TikTok). Se você não disser o formato, o agente deve
   **perguntar antes de propor temas**.
2. **Análise:** o agente transcreve a gravação localmente e lê o material.
3. **Temas:** ele lista candidatos numerados com intervalos de tempo na
   fonte e duração estimada — **sem exportar nada ainda**. Você responde
   só com o número: “2”.
4. **Prévia leve:** para o tema escolhido, gera um MP4 pequeno (640×360 ou
   360×640) só para revisão.
5. **Revisões:** você pede ajustes (“tira 7s do começo”, “termina depois da
   piada”); novas prévias são geradas. As bordas devem preservar frases
   completas e a respiração natural — nada de cortar no meio de palavra.
6. **Aprovação da versão:** você aprova **aquela** prévia específica.
7. **Final:** o agente renderiza a versão aprovada **a partir da gravação
   original** em 1080p/1080×1920 com encode de qualidade — nunca a partir
   da prévia comprimida.
8. **QA e limpeza:** verificação de duração, decode, emendas e quadros.
   Depois de um QA bem-sucedido, o agente pode apagar **apenas** os
   arquivos de prévia rastreados como descartáveis (de forma reversível
   quando houver como); originais, finais, legendas pedidas e receitas são
   sempre preservados.

Exemplo de diálogo (seleção numerada):

```text
Você:   Leia AGENTS.md. Minha live é workspace/entrada/live.mp4. Quero um
        curto para Reels. Liste os temas, sem exportar.
Agente: 1) 12:04–13:31 — o bug que só aparecia ao vivo (~87 s)
        2) 44:20–45:02 — por que o teste passava na minha máquina (~42 s)
        3) 1:10:55–1:12:40 — explicação do índice vetorial (~105 s)
Você:   2
Agente: [gera a prévia leve] Abra workspace/trabalho/previa-teste.mp4.
Você:   Tira 7s do começo.
Agente: [nova prévia]
Você:   Aprovado.
Agente: [renderiza o final da gravação original em workspace/finais/]
```

Exemplo de brief longo: “Quero um vídeo de 15 minutos desta live para o
YouTube” → temas → prévia do tema escolhido → aprovação → final em
`workspace/finais/`.

## 5. Legendas e motion graphics (opcionais)

- **Legendas são opt-in.** Nada é gerado ou queimado no vídeo sem pedido
  explícito. Quando quiser, peça “gera o SRT” ou “queima legendas
  palavra a palavra” — a skill `video-editing` descreve os estilos.
- **Motion graphics contextuais** (diagramas, tipografia cinética sobre a
  fala) usam o motor Remotion em `motion-agent/` — veja
  [`motion-agent/README.md`](motion-agent/README.md) e
  [`motion-agent/AGENTS.md`](motion-agent/AGENTS.md). O novo fluxo é storyboard
  → prévia montada → avaliação com evidências → sua aprovação. Consulte o
  [catálogo de estilos](motion-agent/references/animation-catalog.md) e as
  [dez demonstrações reproduzíveis](motion-agent/README.md#dez-demos).

## 6. Estrutura do repositório

```
agente-edicao-video/
├── AGENTS.md                 # fonte única das instruções ao agente
├── CLAUDE.md / GEMINI.md     # apontam para AGENTS.md
├── README.md                 # este manual
├── workspace/                # sua área privada (ignorada pelo git)
│   └── README.md             # convenção entrada/trabalho/finais
├── .agents/skills/
│   ├── video-editing/        # skill de edição + scripts (gpu_probe, captions…)
│   └── motion-agent/         # skill-índice do motor
├── motion-agent/
│   ├── AGENTS.md             # fluxo criativo de motion
│   ├── scripts/motion.py     # CLI storyboard, render, avaliação e exportação
│   ├── scripts/scene_plan.py # parsing/validação de plano de cenas
│   ├── templates/review.html # página local de revisão por cena
│   ├── engine/               # Remotion (Node 22)
│   ├── references/           # pesquisa e catálogo visual
│   ├── evaluation/           # rubrica, auditoria e exemplos de revisão
│   └── examples/             # demos sintéticas reproduzíveis
└── THIRD_PARTY/              # licenças de materiais derivados
```

## 7. Problemas comuns

- **`ffmpeg`/`ffprobe` não encontrado:** instalação feita em outra sessão —
  abra um terminal novo; confirme o PATH (`where ffmpeg` / `which ffmpeg`).
- **Transcrição lenta:** em CPU é esperado. Se quiser acelerar com GPU,
  verifique drivers/CUDA; o faster-whisper também pode ser configurado
  para modelos menores.
- **Erro “cublas64_12.dll not found” (Windows):** os scripts de análise
  aplicam correção de PATH via `captions_common.setup_cuda_dlls`; se
  persistir, rode a transcrição em CPU.
- **Render Remotion trava no primeiro uso:** é o download do Chromium;
  requer rede. Repita o comando.
- **Agente diz que não pode editar vídeo no chat web:** esperado — use um
  agente com terminal (seção 3).
- **Preview com join estranho ou frase cortada:** peça a revisão citando o
  ponto (“em 1:23 corta no meio da palavra”) — o agente realinha as bordas
  por timestamps de palavra.
- **Pasta de saída não existe:** o agente deve parar e pedir o caminho, não
  escolher outro silenciosamente.

## 8. Direitos e licenças

- Este repositório não tem licença geral definida; os documentos copiados
  mantêm os créditos originais.
- Dependências e materiais derivados de terceiros mantêm seus próprios
  termos — licenças upstream em [`THIRD_PARTY/`](THIRD_PARTY/) e, para o
  Remotion, <https://www.remotion.dev/license>.
- Você é responsável pelos direitos sobre as gravações que processar e por
  aprová-las antes de publicar. Subir mídia para agentes remotos exige que
  você tenha autorização para isso.
