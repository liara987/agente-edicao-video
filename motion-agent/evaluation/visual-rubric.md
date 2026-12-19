# Rubrica de revisão visual

Execute `evaluate` após renderizar. O CLI roda FFprobe e FFmpeg, decodifica a cena inteira, testa dimensões, FPS, duração e formato esperado de alpha e extrai quadros no início, quartis, fim e âncoras do storyboard. Veja `evaluation.json` e `previews/*-qa.jpg`. As verificações não checam opacidade de cada pixel, anatomia, estética ou leitura de tela.

Abra as imagens com um modelo que enxergue frames ou com uma pessoa. Confira também a montagem `preview.mp4`, com áudio quando houver, por volta de cada entrada e saída. Para fluidez, assista a animação se possível ou extraia quadros vizinhos na velocidade original; declare como a conferência foi feita. Não invente uma inspeção.

| Campo | Máximo | Evidência para pontuar |
|---|---:|---|
| `relevance` | 25 | A ação visível explica a relação narrada e melhora o que a câmera já fornece. |
| `aesthetics` | 20 | Composição, contraste, escala, cor, luz e acabamento têm função. |
| `clarity` | 20 | O estado inicial, a causa e o efeito aparecem corretamente. |
| `fluidity` | 15 | Continuidade, aceleração e pausas sustentam leitura; sem artefatos nas emendas. |
| `originality` | 10 | Composição adequada ao conceito; não é a mesma grade de cartões com rótulos trocados. |
| `legibility` | 5 | Texto essencial lê bem no celular e respeita bordas e legenda. |
| `sync` | 5 | Eventos e retornos à câmera acompanham as âncoras e a voz. |

`evaluate --assessment <arquivo>` recebe um objeto por ID:

```json
{
  "minha-cena": {
    "evidence": "<copiar de evaluation.json: SHA-256 do vídeo da cena>",
    "reviewer": "pessoa ou modelo com inspeção de quadros/vídeo",
    "criteria": {
      "relevance": {"points": 24, "why": "A mudança de cache explicita a fala."},
      "aesthetics": {"points": 17, "why": "O nó independente fica subordinado."},
      "clarity": {"points": 19, "why": "Invalidação precede a leitura."},
      "fluidity": {"points": 13, "why": "A pausa sustenta o estado inválido."},
      "originality": {"points": 8, "why": "Arestas só propagam na ação."},
      "legibility": {"points": 5, "why": "Rótulos e números cabem na área útil."},
      "sync": {"points": 5, "why": "Mudanças conferidas contra a fala na montagem."}
    },
    "blockers": [],
    "recommendation": "Manter os holds; testar no formato horizontal."
  }
}
```

O CLI soma e aplica o mínimo de 85 (configurável para cima). `technical_error`, `render_error`, `clipping`, `illegible`, `overlap`, `duration` e `severe_sync` reprovam mesmo com 100. Sem avaliação visual, nota nula e status pendente, salvo falha técnica. Sem áudio nas demos, pontue somente o alinhamento com as marcas do roteiro sintético e declare que fala real não foi verificada.

Após falha, proponha o ajuste mais barato que resolva o bloqueio. Incremente a versão e renderize o ID relevante. Com `evaluation.max_attempts` falhas distintas (padrão 3), não inicie outro render automático; sinalize o motivo, considere retirar o B-roll. Uma avaliação `passed` libera **revisão humana**, não aprovação ou exportação.
