# Auditoria e evolução

**Antes.** `motion.py` preparava props por cena e chamava o CLI Remotion. `MotionScene` escolhia entre componentes externos no registry e três saídas nativas (WebSocket, barras e tipografia/lista). O fallback recorria à mesma hierarquia, entrada em escala/opacidade ou spring e mesma paleta; não havia uma camada de storyboard por beat nem uma biblioteca de composição. Os projetos particulares já faziam B-roll dedicado, mas cada cena reconstruía câmera, estilos, widgets e regras de QA. O projeto C23 ilustra um problema de direção, não de codec: a animação original se move, mas não explica a fala nem preserva identidade visual.

**Integração preservada.** Remotion continua responsável pelos quadros. FFmpeg continua fazendo overlay por intervalo e copiando o áudio. Nenhuma biblioteca nova foi adicionada. A CLI aceita planos antigos; não converte nem exporta projetos pendentes. Com o storyboard novo, cada cena tem ação, resultado, âncora, alternativa descartada e posição. A composição simples de MP4 para fullscreen e VP9 com alpha para overlay também serve ao novo modo PiP. A prévia montada usa a base de áudio existente.

**Critérios de operação.** Agora há bundle reaproveitável, prévia pequena e cache de cena vinculado a código, mídia renderizada e metadados. O hash conservador do motor evita usar renders velhos, em troca de invalidar cache quando outro componente muda. As decisões humanas ficam associadas à versão; refinamento não reutiliza a aprovação antiga. Falhas e comentários continuam no projeto, com exportação local de preferências opt-in.

**Limites.** A avaliação de estética e precisão usa um revisor com visão; CPU não dá nota de direção de arte. A inspeção de frames não prova toda a fluidez da cena. A validação de clipping/legendas sociais depende do enquadramento real e da plataforma. As demos usam roteiro sintético, não uma segunda voz. Fonte disponível, navegador e encoder podem mudar os bytes entre máquinas. 3D real, personagens articulados e highlight multilíngue são candidatos a pilotos, não dependências adicionadas. Para cenas curtas, um timecode explícito e arte 2D foram suficientes.

**Testes reproduzíveis.**

```bash
python -m unittest discover -s motion-agent/tests -v
python -m unittest discover -s .agents/skills/video-editing/tests -v
node motion-agent/engine/node_modules/typescript/bin/tsc --noEmit --jsx react --target ES2022 --moduleResolution bundler --module ESNext --esModuleInterop --skipLibCheck motion-agent/engine/src/index.tsx
python motion-agent/examples/demos.py --project vitrine-motion
```

Os testes incluem nota abaixo do mínimo, bloqueio absoluto mesmo com 100, validade de evidência, limite de tentativas, relógio e sobreposição, decisão antes da autorização, posição de PiP e preservação de áudio. A vitrine não altera vídeos privados e não representa nenhuma cena aprovada.
