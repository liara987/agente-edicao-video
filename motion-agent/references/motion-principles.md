# Movimento com intenção

Escreva a mudança primeiro: **o espectador vê A, percebe o evento, entende B**. Cheque se o plano funciona sem som e se o som ainda faz sentido sem o plano. Crie enquadramentos pensados para a altura útil no celular, não recortes automáticos da versão horizontal.

| Problema narrativo | Técnica | Verificação no render |
|---|---|---|
| O olho precisa encontrar a ação | Staging, contraste funcional, quietude e zoom contextual | Um foco domina o quadro; a cor nunca é a única pista. |
| Uma ação tem causa e reação | Anticipation breve, timing/spacing, pausa, follow-through e overlapping action | A mão/cursor/pacote tem alvo; consequência só aparece depois do evento. |
| Vários itens se revelam | Stagger por ordem semântica, não atraso igual automático | Ainda é possível relacionar os itens com sua origem e ler o resultado. |
| Movimento parece mecânico | Easing no início/fim; spring amortecido quando há massa; squash/stretch só em materiais ou humor adequados | O objeto não quica sem motivo nem deforma texto/código. |
| Mostrar um detalhe interno | Perspectiva, luz direcional, parallax, profundidade de campo e câmera motivada | O contexto não desaparece; o núcleo importante permanece em foco. |
| Mostrar continuidade de estado | Morph com correspondência, máscara, clipping intencional, match cut | Antes e depois compartilham uma âncora; bordas não recortam conteúdo informativo. |
| Mostrar percurso | Caminho parametrizado, velocidade em arco, trail ou motion blur localizado | Direção, origem e chegada são legíveis; blur não se aplica ao texto. |
| Procedimento, volume ou partículas | Seed fixa e função de `frame/fps`, orçamento de objetos/amostras | Mesmo frame independente da ordem de render; não inventar volume de dados. |

Comece com uma composição-chave e dois estados antes de animar. Um hold de leitura é parte do ritmo. Utilize `transition`, `DataStream`, `Trace`, `CameraRig` e os tokens em `engine/src/design-system/`. Refaça a composição quando o mesmo arranjo não servir ao novo problema.
