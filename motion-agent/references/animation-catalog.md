# Catálogo de estilos

O índice consultável [styles.json](styles.json) é a fonte única para os 18 estilos. Cada entrada contém, nesta ordem: **nome, descrição, aplicações, quando usar, quando evitar, técnicas, referências, exemplo, componentes**. O primeiro campo da chave é o ID válido para `shot.style`.

```bash
python -c "import json; d=json.load(open('motion-agent/references/styles.json', encoding='utf8')); print('\n'.join(d['code-animation']))"
```

Selecione conforme o problema, não o assunto: uma explicação de IA pode pedir fluxo (RAG), grafo (coordenação), interface (review) ou só câmera (reação). Compare duas alternativas; se a ação e a composição repetirem a cena anterior, mude a lente visual ou retire a cobertura.

| Pergunta | Comece considerando |
|---|---|
| Onde a informação vai, de quem depende? | `data-flow`, `node-graph`, `diagram`, `particle` |
| Que estado mudou e o que ficou igual? | `state-transformation`, `shape-morphing`, `code-animation`, `ui-motion` |
| Como se comparam tempo, quantidades ou estados? | `timeline`, `split-screen`, `data-storytelling` |
| O espaço ou estrutura interna é a informação? | `isometric`, `exploded-view`, `3d`, `cinematic` |
| Qual imagem explica melhor uma ideia difícil ou uma piada? | `visual-metaphor`, `kinetic-typography`, `cartoon` |

Os componentes são ferramentas, não templates obrigatórios. `studio-*` são estudos autorais para os dez temas. 3D real, personagem articulado e morph genérico não estão implementados: a biblioteca oferece a base e o catálogo indica como construí-los quando forem justificados. Para direção e fontes, consulte [referências visuais](visual-references.md).
