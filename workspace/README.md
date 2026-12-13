# workspace/ — área privada de trabalho

Esta pasta é **sua** e **privada**: todo o conteúdo aqui dentro é ignorado pelo
git (apenas este README é versionado). Use-a para materiais que não devem sair
da máquina nem virar commit.

## Convenção sugerida

- `workspace/entrada/` — gravações e mídias de entrada (MP4, WAV, SRT…)
- `workspace/trabalho/` — arquivos intermediários, transcrições e prévias leves
- `workspace/finais/` — vídeos aprovados para entrega

Crie as subpastas conforme precisar — o repositório não cria nada
automaticamente e não espera esses nomes exatos; eles são apenas uma convenção
para organizar o fluxo entrada → trabalho → entrega.

## Exemplos de criação

PowerShell (Windows):

```powershell
mkdir workspace\entrada, workspace\trabalho, workspace\finais
copy "D:\gravações\aula.mp4" workspace\entrada\
```

Bash (Git Bash / WSL / Linux / macOS):

```bash
mkdir -p workspace/entrada workspace/trabalho workspace/finais
cp /caminho/da/aula.mp4 workspace/entrada/
```

## Aviso

O `.gitignore` bloqueia `/workspace/*`, mas confirme com `git status` antes de
qualquer commit que nenhum arquivo privado foi adicionado à força. Não há
nenhuma garantia criptográfica — é apenas isolamento de versionamento.
