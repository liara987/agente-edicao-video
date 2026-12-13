# Motion Agent — MVP para agente de IA
Agente local para transformar falas em motion graphics. O agente de IA (Codex, Claude, Gemini, Devin ou equivalente) é o orquestrador; não há serviço de IA separado. O motor inicial é Remotion; HyperFrames fica como extensão futura. Integração FilmCraft via MP4 + SRT, não via API proprietária.

## Windows / PowerShell
Pré-requisitos: Python 3.10+, Node 20 ou 22, FFmpeg e ffprobe no PATH, um agente de IA com acesso ao terminal (Codex CLI, Claude Code, Gemini CLI, Devin CLI ou extensão equivalente). Extraia o ZIP em D: se desejar. Abra a pasta no agente.
```powershell
npm ci --prefix motion-agent/engine
```
Remotion pode baixar Chromium no primeiro render. Confira sua licença: https://www.remotion.dev/license. Instalação requer rede. Se quiser complementar as skills locais com as oficiais, consulte https://github.com/remotion-dev/skills.

## Uso
Peça ao agente: “Leia AGENTS.md e use as skills locais. Analise meu vídeo em D:\videos\corte.mp4 e o SRT correspondente. Crie animações contextuais originais, renderize previews, valide e abra a revisão. Não exporte sem minha aprovação.”
O agente deve criar o plano, gerar componentes e executar os comandos. Você pode também usar o CLI manualmente:
```powershell
python motion-agent/scripts/motion.py init --project corte1 --video 'D:\videos\corte.mp4' --srt 'D:\videos\corte.srt'
# O agente preenche motion-agent/projects/corte1/plan.json
python motion-agent/scripts/motion.py render --project corte1
Start-Process motion-agent/projects/corte1/review.html
python motion-agent/scripts/motion.py apply --project corte1 --review "$HOME\Downloads\review.json"
# Após QA e autorização explícita:
python motion-agent/scripts/motion.py export --project corte1
```
Se não houver SRT, use Whisper local (instalação separada): `whisper video.mp4 --language Portuguese --output_format srt`. Para FilmCraft, utilize o SRT do corte, não da live completa. Se os tempos ainda forem da live, converta primeiro.

## Demo sem vídeo próprio
```powershell
ffmpeg -f lavfi -i color=c=gray:s=1080x1920:r=30 -t 6 -c:v libx264 -pix_fmt yuv420p motion-agent/examples/demo.mp4
python motion-agent/scripts/motion.py init --project demo --video motion-agent/examples/demo.mp4 --srt motion-agent/examples/demo.srt
Copy-Item motion-agent/examples/plan.json motion-agent/projects/demo/plan.json -Force
python motion-agent/scripts/motion.py render --project demo
Start-Process motion-agent/projects/demo/review.html
```
Demo é silenciosa; a animação ilustra o texto fictício do SRT. O motor inclui WebSocket, comparison e tipografia/lista (kind typography). Componentes inéditos são escritos pelo agente em generated.tsx ou arquivos importados.

## Revisão e limites
A página HTML é local e exporta decisões; não executa o agente automaticamente. Para ajustes, entregue review.json ao agente. O agente incrementa a versão, ajusta o componente e renderiza somente o ID. A exportação bloqueia cenas não resolvidas e aprovadas sem QA. QA é inspeção pelo agente, não um classificador automático. Previews são isolados, não uma timeline completa; verifique overlays contra o vídeo original. Exportação reencoda vídeo H.264 e copia áudio (entrada MP4 com AAC recomendada); não inclui efeitos sonoros. O fingerprint cobre metadados de cena, não alterações transitivas no código, portanto mantenha componentes aprovados imutáveis. Não há detector automático de rosto nem integração direta com FilmCraft; o agente deve avaliar frames. A paleta inicial é sugestão editável.

## Referências
Remotion, skills oficiais, FFmpeg e HyperFrames (links em AGENTS.md). Princípios: edição educativa, diagramas progressivos, tipografia cinética, revisão humana por cena. Não depende dos repositórios experimentais mencionados na pesquisa anterior.
