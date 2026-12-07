# Cinematic Story Studio

Skill para o Claude que produz **YouTube Shorts verticais (9:16) recontando um filme ou série como um amigo que recomenda**: conta o essencial, para antes do desfecho e só revela o nome da obra no final.

Versão documentada: **5.2.0**

## O que ela faz

Do pedido ("próximo vídeo", "roteiro sobre Dark") até o MP4 pronto:

- escolhe o tema e pesquisa os fatos com fontes;
- escreve gancho e roteiro pelo método "curiosidade primeiro", e um linter confere o texto;
- prepara a narração (ElevenLabs), só depois da sua aprovação, para não desperdiçar créditos;
- analisa o footage, corta em 9:16, legenda, cria a trilha e mixa;
- roda um controle de qualidade e entrega o arquivo com título e descrição;
- registra métricas e lições para o próximo vídeo.

Você só precisa: **aprovar o título, aprovar o roteiro, enviar o mp3 e o footage, revisar o vídeo**.

## Instalação

### No Claude (web ou desktop)

1. Baixe este repositório (**Code → Download ZIP**) e descompacte.
2. Gere o pacote: `python3 ferramentas/empacotar.py` (cria `dist/cinematic-story-studio-v5.2.0.skill`, que é um ZIP).
   Sem Python, compacte em ZIP a pasta `cinematic-story-studio/` (a pasta inteira, não só o conteúdo).
3. No Claude: **Customize → Skills → "+" → Create skill → Upload a skill**. Se o seletor não aceitar a extensão `.skill`, renomeie para `.zip`.

A execução de código precisa estar ativada. Fonte: [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

### No Claude Code

Copie a pasta para `~/.claude/skills/cinematic-story-studio/`.

## Requisitos para renderizar

| Item | Para quê |
|---|---|
| `ffmpeg` e `ffprobe` 4.1+ | corte, mixagem, codificação |
| Pacotes de `requirements.txt` | análise de imagem, alinhamento, legendas, trilha |
| Fonte condensada (Alvaro ou Anton) | legendas |
| Conector ElevenLabs | narração (consome créditos) |

`bash cinematic-story-studio/scripts/setup.sh [alvaro.zip]` instala o que falta. Atenção: ele instala os pacotes **no Python do sistema** (`--break-system-packages`). Use uma máquina virtual ou contêiner se isso for um problema.

## Primeiro uso

Escreva no Claude, por exemplo:

> roteiro de 30 segundos sobre Dark, em português

Guia curto do criador: [GUIA_PT.md](cinematic-story-studio/GUIA_PT.md).

## Documentação

- [Como funciona](docs/como-funciona.md)
- [Como personalizar](docs/como-personalizar.md)

## Estrutura

```
cinematic-story-studio/     a skill (é isto que se instala)
  SKILL.md                  roteador: regras, etapas e padrões
  references/               método de roteiro, ganchos, produção, aprendizado
  scripts/                  pipeline em Python e Bash
  assets/                   modelos e exemplo pronto (Dark, 30 s)
  tests/ evals/             testes do código e casos de avaliação do roteiro
docs/                       esta documentação
ferramentas/empacotar.py    gera o arquivo .skill
```

## Limites conhecidos

- Os 27 testes automáticos passam, mas usam **material sintético**. Segundo o CHANGELOG, a skill ainda não foi usada numa produção real, e os casos de `evals/` não foram rodados com um modelo.
- O alinhamento forçado de legendas usa um modelo **só de inglês**. Em português, use `align.py project.json --method silence` (erro esperado de cerca de 0,3 s).
- **Direitos autorais:** usar imagens de estúdio traz risco de Content ID e bloqueio. A skill não garante fair use nem monetização.
- A fonte Alvaro é comercial e não está neste repositório. Não a publique aqui.
- Este repositório ainda não tem licença. Sem uma, outras pessoas não recebem permissão formal de reutilização.
