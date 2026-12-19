# Motion Agent — direção de arte programática

O agente interpreta a fala, estuda referências e cria a cena. O CLI valida, renderiza e integra B-roll ao corte com Remotion, React, FFmpeg e FFprobe, sem API de modelo separada.

## Setup no Windows

Python 3.10+, Node 20/22, FFmpeg e FFprobe no PATH. Na raiz do repositório:

```powershell
npm ci --prefix motion-agent/engine
```

O Remotion pode baixar um navegador no setup. Para usar Chrome já instalado, passe `--browser-executable` ou defina `MOTION_BROWSER`. Consulte a [licença do Remotion](https://www.remotion.dev/license).

## Pipeline

Leia as [instruções](AGENTS.md) e o [contrato de storyboard](storyboards/README.md). No CLI, `init` recebe o **corte-base na resolução final**, com o enquadramento escolhido. A saída não transforma automaticamente horizontal em vertical.

Para cortes engraçados de live, veja a [direção de Humor de Live](references/humor-de-live.md) e o [catálogo de memes em vídeo](references/memes-em-video.md). Esse fluxo pode usar a câmera, clipes e SFX separados da voz, sem substituir a rota técnica do Remotion.

```powershell
python motion-agent/scripts/motion.py init --project corte1 --video 'D:\videos\corte.mp4' --transcript fala.json
python motion-agent/scripts/motion.py storyboard --project corte1 --storyboard brief.json
python motion-agent/scripts/motion.py render --project corte1
python motion-agent/scripts/motion.py preview --project corte1
python motion-agent/scripts/motion.py evaluate --project corte1
# Depois de inspecionar as cenas e a montagem:
python motion-agent/scripts/motion.py evaluate --project corte1 --assessment notas.json
Start-Process motion-agent/projects/corte1/review.html
python motion-agent/scripts/motion.py apply --project corte1 --review "$HOME\Downloads\review.json"
# Após QA e autorização explícita:
python motion-agent/scripts/motion.py export --project corte1 --confirm --output 'D:\Videos finais\Corte.mp4'
```

É possível importar SRT existente com `--srt`; não crie nem queime legendas por padrão. Os planos legados em `examples/plan.json` continuam aceitos e renderizam no tamanho de entrada. Planos do storyboard usam prévia reduzida e render nativo para exportação, sem ampliar B-roll de baixa resolução.

`--id` restringe `render` e `evaluate`. `--preview-edge` controla o lado curto da prévia (360 por padrão); escolha antes do primeiro render da versão. `--concurrency` e `--timeout` limitam recursos. O pacote, código e assets públicos entram na chave de cache; o bundle é compartilhado por conteúdo. Alterações no motor invalidam conservadoramente até cenas não relacionadas. Preserve o snapshot usado na revisão e evite escritas simultâneas no mesmo projeto.

## Dez demos

```powershell
python motion-agent/examples/demos.py --project vitrine-motion
# Opcionais: --landscape, --concurrency 4 e --browser-executable 'C:\...\chrome.exe'
```

Gera `review.html`, `preview.mp4` e dez clipes isolados em `projects/vitrine-motion/previews/`. As demos usam roteiro sintético e trilha silenciosa: testam timing visual, mas não simulam a narração da apresentadora. Somente código e receita entram no Git; a mídia resultante é local. Veja [os resultados da revisão](evaluation/demo-review.md) e [a auditoria da mudança](evaluation/audit.md).

## Revisão e limites

- A [rubrica visual](evaluation/visual-rubric.md) combina diagnóstico técnico e notas com evidências. Sem um avaliador que veja o render, não há nota estética. `passed` não é aprovação humana.
- `apply` guarda decisão, versão e motivo; `feedback` compila apenas comentários autorizados para uso futuro. Antes/depois: [caso C23](evaluation/rejected-examples/c23.md).
- Fullscreen, transparência e PiP compartilham o compositor. Confira faces e áreas seguras reais. O MP4 é H.264, copia áudio (AAC recomendado) e não inclui efeitos. Use base de pixels quadrados com timestamps normalizados; trate HDR, multicâmera e reenquadramento antes.
- Consulte [referências](references/visual-references.md), [catálogo](references/animation-catalog.md) e [design system](engine/src/design-system/README.md) conforme o problema, não como templates fixos.
