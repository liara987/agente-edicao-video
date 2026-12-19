# Sistema visual

`tokens.ts` serve à camada programática. `preferences/style.json` continua sendo o briefing da instalação, não um lock de estilo.

- **Temas:** `midnight` (tinta e violeta/ciano), `paper` (editorial claro), `blueprint` (arquitetura de alto contraste), `oxide` (analogia material). `active` sempre indica ação/resultado; `alert` sugere problema. Use texto/forma junto da cor.
- **Escalas:** 24/28/36/48 no viewBox base; `Consolas`/`DejaVu Sans Mono` para código, fontes de sistema para texto. Espaço base 24, respiro 48. Não carregar fontes da rede. Confirme a rasterização na máquina de render.
- **Superfícies:** borda fina; sombra suave só para separação; identidade pelo enquadramento, não por glow. O fundo pode ter grid, textura discreta ou nada.
- **Tempo:** resposta `.22s`, percurso `.64s`, assentamento `.32s`, leitura `1.2s` são sugestões. Use `transition(t, a, b, curva)` e `mix` para ações determinísticas. O tempo do storyboard prevalece.
- **Câmera e luz:** `locked`, `inspect`, `detail`; escolha ponto de foco e intensidade. O preset de luz define direção; isometria usa faces de valores diferentes. Preserve o estado final antes do corte.
- **Áreas seguras:** em retrato 12% topo, 25% base, 8% esquerda, 16% direita; em paisagem 8/14/7/7. São margens editoriais conservadoras, não garantia das interfaces de cada plataforma. `Stage` posiciona o viewBox. Confira manualmente as plataformas e legendas reais.

`Stage`, `CameraRig`, `Trace`, `Text`, `DataStream`, `Node`, `IsoLayer` e `CodeDiff` são compostos em `../examples/editorial.tsx`. `Stage` suporta arte quadrada reaproveitável e viewBox horizontal dedicado, não reaplica um crop automático. Exemplos são pontos de partida; derive posição, sombra e ritmo do storyboard. Preserve componentes legados para projetos existentes.
