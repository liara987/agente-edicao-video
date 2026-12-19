# Storyboard como contrato

O agente escreve o storyboard com base no corte e na fala; o CLI **compila e valida**, não inventa intenção a partir de palavras-chave. Use a transcrição interna JSON `[{start,end,text}]`, em segundos da timeline editada, ou SRT já disponível. Marcas de palavras são preferíveis; numa transcrição por bloco, o CLI valida o bloco, e a sincronização precisa é conferida contra o vídeo.

1. Identifique conceito principal e secundários, público, intenção, tom, dificuldade, duração e palavras-âncora. Se a câmera explicar melhor, não crie a cena.
2. Escreva ao menos duas ideias e escolha pelo ganho didático, precisão, diversidade e custo. Defina arte antes do código.
3. Use o exemplo funcional em [`examples/demos.py`](../examples/demos.py). `direction` é global; personalize `shots[].layout`, `camera` e `transition`. Inclua `concept` (principal), `secondary` quando pertinente, `intent`, `tone`, `audience`, `complexity`, `benefit`, `initial`, `final`, `ideas`, `choice` (índice começando em zero), `style`, `props`, `mode`, `start/end` e `events`.
4. Cada evento inclui `{at,cue,action}`. `at` é o segundo absoluto no corte, `cue` uma palavra ou frase realmente encontrada na transcrição naquele ponto. O motor entrega `props.cues` com `frame` local já quantizado; use essas marcas com `useCurrentFrame()` para condicionar a mudança. A arte precisa traduzir a ação/resultado, não a palavra sozinha.
5. `motion.py storyboard --project X --storyboard brief.json` gera plano versão 1 pendente. Em um refinamento, edite `plan.json` e sincronize o storyboard, incremente `version`, mantenha histórico e marque `status: adjust`. Não sobrescreva um projeto aprovado.

Fullscreen substitui só a imagem; overlay usa VP9 com alpha no canvas inteiro. Em PiP use `placement: {"x":0.08,"y":0.15,"width":0.40,"height":0.40}` (retângulo normalizado que contém a animação, proporção preservada). Escolha o retângulo inspecionando rosto, legendas já existentes e interface da plataforma. A timeline não aceita sobreposição de intervalos entre cenas; faça trabalhos simultâneos dentro de uma composição.
