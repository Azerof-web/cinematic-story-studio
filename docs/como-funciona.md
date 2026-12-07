# Como a skill funciona

## Como o Claude a usa

A `description` no topo do `SKILL.md` diz **quando** a skill deve ser acionada. Acionada, o Claude lê o `SKILL.md` e abre os arquivos de `references/` conforme a etapa. Os cálculos e a renderização ficam nos `scripts/`.

## Regras que não se dobram

1. **Verdade:** nada inventado; fatos conferidos.
2. **Narrativa primeiro:** a história é escrita antes de olhar o footage.
3. **Título por último:** nome da obra e atores só no fechamento.
4. **Sem spoiler:** nunca o final nem, aproximadamente, o último quarto.
5. **Roteiro aprovado antes do áudio:** um pedido, uma geração.
6. **Material seguro:** sem gore nem imagens de suicídio ou automutilação.
7. **Entrega honesta:** informa o que não foi conferido e os riscos de direitos.
8. **Curiosidade primeiro:** uma ideia, uma pergunta central, nada de resumo cronológico.

## Etapas

| # | Etapa | O que acontece | Para avançar |
|---|---|---|---|
| 0 | Estratégia | recomenda um título | você concorda |
| 1 | Pesquisa | ficha de fatos com fontes | mesma obra para fatos e footage |
| 2 | Roteiro | seis blocos e mapa de loops | linter sem FAIL e sua aprovação |
| 3 | Voz | estimativa e geração única | você envia o mp3 |
| 4 | Footage | análise e plano de cortes | orçamento de imagens declarado |
| 5 | Montagem | alinhamento, render, legendas, trilha | prévias conferidas |
| 6 | QC | checagens automáticas e visuais | tudo PASS ou exceção avisada |
| 7 | Entrega | vídeo, título, descrição | memória atualizada |
| 8 | Aprendizado | métricas e um experimento | registro atualizado |

## Estrutura do roteiro

`HOOK+PREMISE → CHARACTER → INCIDENT → DEVELOPMENT → ESCALATION → CLOSE`

Os cabeçalhos ficam em inglês no `script.txt`, mesmo com narração em português.

| Formato | Duração total |
|---|---|
| `short` | 28–35 s |
| `film` | 90–170 s |
| `series` | 100–180 s (o vídeo precisa ficar abaixo de 180) |

Ritmo estimado: inglês 2,9 palavras/s; PT-BR 3,2 palavras/s.

## Os dois arquivos que controlam um vídeo

- `project.json`: caminhos, idioma, formato, nome da obra, termos proibidos antes do final, gancho, fonte, fatos. Modelo em `assets/project.example.json`.
- `plan.json`: lista de cortes. `layout` é `C` (tela cheia, rostos), `M` (quadrado com fundo desfocado) ou `F` (largura total). `cx` é o centro do assunto, de 0 a 1. Modelo em `assets/plan.example.json`.

## Scripts

Rode a partir da pasta do projeto, com `python3 -I <skill>/scripts/NOME.py project.json`, nesta ordem:

| Script | Função |
|---|---|
| `lint_script.py` | valida o roteiro e gera `tts.txt` |
| `analyze_footage.py` | detecta área da imagem e cortes, gera folhas de contato |
| `align.py` | marca o tempo de cada palavra |
| `render.py --preview` | mostra onde cada corte 9:16 vai cair |
| `render.py` | renderiza os planos |
| `captions.py` | legendas, gancho na tela e cartela final |
| `music.py` | trilha sintetizada localmente |
| `assemble.py` | junta, ajusta volume e codifica |
| `qc.py` | confere o arquivo final |

Saída: MP4 H.264/AAC, 1080x1920, 30 fps, até 30 MB, entre -17 e -16 LUFS, cartela final de 2,7 s.

## Memória e evolução

A **memória viva** (modelo em `assets/living-memory-template.md`) guarda canal, vídeos, áudios gerados e lições. Uma lição vira regra assim:

| Tipo | Quando vira regra |
|---|---|
| Decisão do criador | na hora |
| Bug técnico | reproduzido uma vez, com teste |
| Técnica ou processo | visto em 2 vídeos |
| Afirmação de desempenho | 3 ou mais vídeos publicados comparáveis |
