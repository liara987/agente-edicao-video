---
name: motion-agent
description: >-
  Criar e revisar motion graphics contextuais sobre vídeo com Remotion.
  Use quando a pessoa pedir animações, overlays ou gráficos em cima da fala
  (ex.: "anima este trecho", "motion graphics", "overlay animado").
---

# Motion Agent

Motor local em `motion-agent/` relativo à raiz deste repositório: `motion-agent/scripts/motion.py` (CLI), `motion-agent/engine/` (projeto Remotion) e skills locais em `motion-agent/.agents/skills/`.

## Leitura obrigatória antes de trabalhar

1. `motion-agent/AGENTS.md` — fluxo obrigatório (init → plano → componentes → render → QA → review → apply → export).
2. `motion-agent/README.md` — pré-requisitos, comandos Windows e limites.
3. Subskills em `motion-agent/.agents/skills/<nome>/SKILL.md` conforme a etapa: transcript-analysis, visual-opportunity-detector, creative-director, motion-designer, technical-illustrator, timeline-composer, visual-review, feedback-manager.

## Setup

```bash
npm ci --prefix motion-agent/engine
```

Depois rode o CLI a partir da raiz do repositório (ex.: `python motion-agent/scripts/motion.py init --project demo --video ... --srt ...`). O Remotion pode baixar Chromium no primeiro render.

## Regras de transcrição e legendas

- Para análise de fala, use transcrição interna em JSON/texto (projects/<nome>/transcript.json ou arquivos de trabalho); não é entrega de legenda.
- SRT externo do usuário ou transcrição gerada pelo agente (ex.: faster-whisper) pode ser usado como transcrição interna quando a pessoa pedir animação.
- Não produza arquivo de legenda (SRT/ASS/VTT) nem burn-in como saída por padrão; somente quando legendas forem explicitamente pedidas como entregável, seguindo a política da skill video-editing.

## Limites

Aprovação humana por cena; nunca exportar sem confirmação explícita. Áudio original preservado; sem assets externos sem licença; componentes determinísticos (frame/fps), sem rede ou aleatoriedade não semeada.
