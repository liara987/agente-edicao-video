# Revisão da vitrine

Dez cenas originais de 6 s, montagem de 71 s em 540×960, 30 fps, H.264/AAC. Inclui entradas e saídas em um corte-base sintético. Não há narração gravada nem legendas: a sincronização vale para marcas do roteiro, não para voz. A avaliação usou quadros renderizados (início, ação, resultado, âncoras e transições) e decode completo, não uma análise do código sozinha.

| Cena | Técnica e resultado visível | QA / 100 |
|---|---|---:|
| RAG | Data Flow: pergunta, embedding, seleção de trechos e resposta | 85 |
| Agentes de IA | Diagrama dirigido: distribuir papéis, receber evidências, consolidar | 88 |
| Angular Signals | Grafo: cache inválido, nova leitura e recálculo localizado | 89 |
| Code Review | Código: comentário sobre espaços, ajuste e resultado do teste ilustrativo | 88 |
| Débito técnico | Metáfora isométrica: uma carga expõe a fragilidade, e a base é reforçada | 89 |
| Consumo de tokens | Tipografia segmentada: entrada e saída; tokenizer não especificado | 87 |
| Frontend e backend | Interface e fluxo: ida HTTP, retorno JSON e renderização no cliente | 88 |
| Busca vetorial | Distância euclidiana didática: vizinhança por raio num plano | 90 |
| Performance | Pistas em relógio comum; tempos ilustrativos, não benchmark | 90 |
| Refatoração | Transformação de estado: a expressão vira variável sem mudar destinatários | 88 |

Refinamentos entre os renders: tipografia e enquadramento mais claros; distinção entre busca por raio e top-k; separação dos conectores de RAG e dos rótulos sobre a pilha de débito. Os renders mediram entre 22 e 31 segundos por cena nesta máquina. A segunda execução sem alterações reutilizou as dez prévias do cache.

No teste horizontal separado, Fullscreen, overlay VP9 transparente e PiP foram renderizados pelo Remotion e compostos pelo FFmpeg. O stream AAC manteve hash idêntico nas duas montagens. Também foi testado o exemplo legado WebSocket. As notas de protótipo não são aprovação humana nem autorização de exportação.

Gere a mídia novamente com `python motion-agent/examples/demos.py --project vitrine-motion`. A pasta local do projeto contém `review.html`, `previews/`, `preview.mp4` e a avaliação técnica; as notas estéticas requerem nova inspeção se o render mudar.
