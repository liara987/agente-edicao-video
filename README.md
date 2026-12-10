# agente-edicao-video

Conjunto local e portátil de agente + skills para edição de vídeo com ffmpeg e motion graphics com Remotion. Tudo roda na sua máquina: não há serviço hospedado nem modelo de IA embutido — o agente (Codex ou equivalente) interpreta a fala, planeja os temas e escreve os componentes de animação.

## Conteúdo

- `.agents/skills/video-editing/` — skill de edição: cortes longos (16:9 >10 min) e curtos (9:16 ≤3 min), fluxo formato → temas → prévia leve → aprovação → final, receitas de reencode/concat, transições, color grading, specs por plataforma e scripts (`gpu_probe.py`, `word_captions*.py`, `face_pan.py`, `make_whoosh.sh`). Legendas são opt-in.
- `.agents/skills/motion-agent/` — skill-índice que aponta para o motor e as subskills locais.
- `motion-agent/` — motor Remotion + CLI (`scripts/motion.py`), skills criativas em `motion-agent/.agents/skills/`, exemplo sintético em `examples/`.
- `THIRD_PARTY/` — licenças de materiais derivados de terceiros.

## Pré-requisitos

- bash (Git Bash/WSL) e python3 com `faster-whisper` e `numpy` (caminho de legendas opt-in e análise)
- ffmpeg + ffprobe no PATH
- Node 20 ou 22 (somente para o motor Remotion)

## Setup

```bash
# dependências do motor de animação
npm ci --prefix motion-agent/engine

# sanidade
ffprobe -version
python .agents/skills/video-editing/scripts/gpu_probe.py
```

O Remotion pode baixar Chromium no primeiro render (requer rede; licença em https://www.remotion.dev/license). Não é necessário instalar `node_modules` para usar apenas a skill de edição.

## Uso

Veja `AGENTS.md` na raiz e os `SKILL.md` de cada skill. Demos e testes ficam em áreas ignoradas pelo git.

## Licenças

Sem licença geral do projeto. Dependências e material derivado de terceiros mantêm seus próprios termos — créditos originais preservados nos documentos copiados e licenças upstream em `THIRD_PARTY/`.
