# Direção visual para B-roll

## Escolha o tom antes de planejar

Pergunte “Você quer um tom engraçado ou técnico?” a cada nova versão com animações, salvo se o pedido já responder. Registre a escolha no plano da versão.

- **Técnico:** preserve a abordagem explicativa: UI, gráficos, diagramas e transformações sincronizadas. Sem memes, zoom cômico ou efeitos sonoros por padrão; mantenha o áudio original.
- **Engraçado:** use [Humor de Live](references/humor-de-live.md) e carregue `style-meme-comedy` e `sound-design`, se instaladas. A câmera e a reação real continuam protagonistas; seleção, timing e áudio têm revisão própria. Não reutilize os B-rolls técnicos só para preencher.

## Antes de animar

- Para uma direção nova, estude imagens de duas ou três referências pertinentes. Registre no projeto os links e o princípio aproveitado, sem copiar marcas, personagens ou layouts. Uma referência não é licença de uso. Guarde origem e licença de cada ativo incorporado.
- Para cada trecho, escreva **fala → ação visível → resultado**. Por exemplo, em revisão de software, alguém testa a busca, identifica a falha, solicita a alteração e verifica o resultado. Deixe claro no plano o que é exemplo visual, sem atribuir ao narrador fatos, métricas ou exemplos que não mencionou.
- Retire objetos e metáforas que precisariam de outra explicação. Se a imagem não esclarecer o trecho, mantenha a câmera. Para tecnologia, prefira demonstrar o trabalho com interfaces e materiais reais em vez de usar mascotes genéricos.
- Preserve a pessoa nas imagens reais. Não invente um avatar, acessórios ou estampas para representá-la. Se a pessoa pedir uma ilustração dela, use referências autorizadas e confira cabelo, silhueta, expressão, ligação entre cabeça, pescoço, ombros e roupa e o contato das mãos com os objetos em todas as poses.

## Composição e movimento

Defina primeiro um quadro-chave na proporção de entrega. Use um foco por vez, margem para a interface do celular, contraste, tipografia legível, profundidade e luz coerentes. Anime a mudança de estado, não um enfeite em loop. Dê tempo para ler o resultado. Na tela cheia, corte para o B-roll sem interromper a voz e volte para expressões e conclusões importantes. Não transcreva a fala como decoração.

## Revisão que bloqueia a entrega

Veja o começo, a ação principal, o resultado e as transições na montagem, em tamanho de celular. Confira a leitura sem som e a sincronia com a fala. Se a cena depender de explicação externa, tiver anatomia quebrada, rosto cortado, texto truncado, cursor sem alvo ou mostrar o resultado antes da ação, marque `qa: failed`, corrija ou retire a cena. Se não inspecionou, mantenha `pending`. QA técnico e aprovação da pessoa são etapas distintas.

## Referências para software

- [Linear](https://linear.app/now/behind-the-latest-design-refresh): hierarquia e foco.
- [Stripe](https://stripe.com/blog/connect-front-end-experience): iluminação, profundidade e movimento de produto.
- [GitHub](https://github.com/features/copilot/code-review): uma sugestão de código não substitui a decisão humana.
