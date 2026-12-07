# Como personalizar

Os caminhos abaixo são relativos à pasta `cinematic-story-studio/`.

## Qual caminho usar

| Você quer mudar... | Onde | Precisa reinstalar? |
|---|---|---|
| só um vídeo | `project.json` / `plan.json` | não |
| preferências do canal | memória viva | não |
| o comportamento de sempre | arquivos da skill | sim |

## Jeito mais fácil: pedir ao Claude

Com a skill instalada, descreva o que quer:

> Atualize a skill: meu canal é em português, a voz padrão é a de ID XXXX e quero legendas amarelas. Rode os testes e me entregue o novo arquivo .skill.

O Claude edita uma cópia, testa, sobe a versão e entrega o pacote. Salvar é com você.

## 1. Ajustes por vídeo (sem mexer na skill)

Campos de `project.json`:

| Campo | Efeito |
|---|---|
| `language` | `"en"` ou `"pt-BR"` (ritmo estimado) |
| `format` | `"short"`, `"film"`, `"series"` |
| `work_title`, `reveal_terms` | nomes que só podem aparecer no final |
| `hook` | até 2 linhas na tela |
| `end_card` | 3 linhas da cartela final |
| `font` | `name`, `file`, `size` da legenda |
| `tts_spelling` | grafia diferente só para a voz |
| `chords` | acordes da trilha por bloco (frequências em Hz) |
| `min_speed` | limite de câmera lenta (padrão 0.5) |
| `scene_threshold` | sensibilidade da detecção de cortes |
| `picture` | área útil `[x, y, w, h]`, se a detecção errar |
| `end_frame_t` | instante do footage usado no fundo da cartela |
| `max_mb` | tamanho máximo do arquivo |
| `target_lufs` | volume; ver o aviso na seção 3 |

## 2. Preferências do canal

Escreva na memória viva (idioma, formato padrão, decisões suas). Quando mais nova, ela prevalece sobre os padrões da skill, **exceto** sobre as regras que não se dobram. O caminho do arquivo é o `memory_path` do `project.json`.

## 3. Mudanças permanentes

| Quero mudar | Arquivos |
|---|---|
| Quando a skill é acionada | `SKILL.md`, campo `description` |
| Voz e modelo padrão | `SKILL.md`, seção *Defaults* |
| Tom e estilo da narração | `references/storytelling.md` |
| Tipos de gancho e abertura | `references/hooks.md`, `references/openings.md` |
| Formato do pacote de aprovação | `references/templates.md` |
| Frases proibidas, palavras de virada | `scripts/lint_script.py`: `BANNED`, `TURN_WORDS` |
| Ritmo ou novo idioma | `lint_script.py`: `WPS_BY_LANG`; `SKILL.md` |
| Faixas de duração | `lint_script.py`: `FORMATS`; `SKILL.md` |
| Peso de cada bloco | `lint_script.py`: `BEAT_SHARE`; `storytelling.md` §5 |
| Cores e posição das legendas | `scripts/captions.py`: chamadas `style(...)`, `MAXW` |
| Palavras por legenda | `captions.py`: `len(cur) >= 3` |
| Duração da cartela final | `scripts/common.py`: `END_SECONDS` **e** `END_FRAMES` (segundos × 30); texto da checagem em `qc.py` |
| Volume da trilha | `scripts/assemble.py`: `volume=0.55` |
| Estilo da trilha | `scripts/music.py` |

### Receitas

**Legendas amarelas.** Em `captions.py`, na linha `style("Cap", size, "&H00FFFFFF", ...)`, troque a cor por `&H0000FFFF`. O formato ASS é `&HAABBGGRR` (azul e vermelho invertidos em relação ao RGB).

**Outro idioma (ex.: espanhol).**
1. Em `lint_script.py`, adicione `"es"` a `WPS_BY_LANG` com um ritmo medido na sua voz.
2. Adicione `"pero"` a `TURN_WORDS` e as frases proibidas em `BANNED`.
3. Use `align.py --method silence`.

**Volume diferente.** Mudar só `target_lufs` para fora de cerca de -16,9 a -16,1 faz o processo falhar. A janela está fixa em `assemble.py` (`-16.9 <= lufs <= -16.1`) e em `qc.py` (`-17.05 <= lufs <= -15.95`). Altere os três juntos.

**Vídeo horizontal ou outra resolução.** Não é um ajuste simples: 1080x1920 está fixo em `render.py`, `assemble.py`, `captions.py` e `qc.py`, e o nome `_9x16_` é conferido pelo QC.

**Mudar os seis blocos.** Afeta `common.py` (`BEATS`), `lint_script.py` (`BEAT_SHARE`), `music.py` (`CHORDS` e referências a `ESCALATION`/`CLOSE`), `storytelling.md`, `templates.md` e os testes.

**Adaptar para outro nicho** (livros, games, história). Reescreva `description` e a abertura do `SKILL.md`, depois `storytelling.md` e `hooks.md`. Os scripts de montagem podem continuar. Se renomear a skill, o nome da pasta deve acompanhar o campo `name`.

### Sobre as regras que não se dobram

Elas protegem a confiança do público, seus créditos e o canal. A skill pede decisão explícita do criador para enfraquecer qualquer uma. Algumas também estão no código (por exemplo, título por último em `lint_script.py`).

## 4. Testar, versionar e reinstalar

1. `python3 -I cinematic-story-studio/tests/selftest.py` (precisa das dependências).
2. Mudou código: acrescente um teste. Mudou critério de escrita: acrescente um caso em `evals/cases.json`.
3. Atualize `VERSION` e `CHANGELOG.md`.
4. `python3 ferramentas/empacotar.py`.
5. Envie o novo pacote em **Customize → Skills**.
