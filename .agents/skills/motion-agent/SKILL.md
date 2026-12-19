---
name: motion-agent
description: >-
  Criar e revisar motion graphics contextuais sobre vídeo com Remotion.
  Use quando a pessoa pedir animações, overlays ou gráficos em cima da fala
  (ex.: "anima este trecho", "motion graphics", "overlay animado").
---

# Motion Agent: direção de arte programática

Use o motor local `motion-agent/` e leia `motion-agent/AGENTS.md`. O objetivo é tornar uma transformação compreensível, não decorar a fala. Preserve voz, respiros, identidade e trechos humanos que a câmera explica melhor. Legendas só sob pedido.

Antes de planejar animações para uma versão nova ou revisada, pergunte “Você quer um tom engraçado ou técnico?” se o tom ainda não foi escolhido para essa versão. Siga a rota escolhida em `motion-agent/DIRECAO-VISUAL.md`. A rota Engraçado pode misturar SFX à voz original sem alterar seu tempo; a rota Técnica mantém o áudio original sem SFX por padrão.

## Sequência obrigatória

1. **Analisar:** leia a fala inteira e marque intenção, tom, público, conceito, relação causal e âncoras no relógio do corte. Use transcrição interna JSON ou SRT fornecido; não entregue legendas por padrão.
2. **Idear:** para cada intervenção, compare pelo menos duas representações, incluindo manter a câmera quando fizer sentido. Escolha pelo ganho, precisão, variedade e custo. Não copie estilos reconhecíveis nem invente um avatar da apresentadora.
3. **Dirigir:** anote referências, composição, paleta, tipografia, luz, profundidade, enquadramento, transição e ritmo. Valide um quadro-chave em cada proporção planejada. Se imagem não informa ou não cabe na área segura, reformule.
4. **Planejar:** escreva fala → ação → resultado, estados de entrada/saída e eventos com timestamps. Compile com `storyboard`. Defina a colocação de fullscreen, overlay ou PiP no corte.
5. **Renderizar:** componha com Remotion e os componentes existentes; cenas novas entram no registry. Render por frame/fps, sem runtime de rede, interação, relógio ou seed não fixa. Renderize prévias pequenas, reuse cache, mantenha fonte e áudio.
6. **Avaliar:** rode `evaluate`, olhe frames/vídeo e a montagem, e envie justificativas. 85/100 e nenhum bloqueio liberam a revisão; não liberam exportação. Se falhar, refine só a cena afetada até o limite. Só aplique decisões reais; final depois de aprovação explícita da versão.

## Carregue só o necessário

- Art direction: `motion-agent/DIRECAO-VISUAL.md`, `references/animation-catalog.md`, `references/visual-references.md`, `references/visual-metaphors.md`.
- Planejamento: `storyboards/README.md` e subskills de transcrição, oportunidade e direção.
- Implementação: `references/motion-principles.md`, `engine/src/design-system/README.md`, subskills motion-designer e technical-illustrator.
- Timeline e entrega: `motion-agent/README.md` e subskill timeline-composer.
- QA e aprendizado: `evaluation/visual-rubric.md`, subskills visual-review e feedback-manager, exemplos aprovados/rejeitados quando pertinentes.
