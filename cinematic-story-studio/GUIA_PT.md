# Guia rápido (criador)

**Como pedir:** "próximo vídeo", "roteiro sobre <obra>", envie o mp3 e o footage, ou cole métricas e peça análise.

**Suas 4 ações:** aprovar o título; aprovar o roteiro (e dizer se você mesmo gera a voz); enviar mp3, footage e opcionalmente alvaro.zip; revisar o vídeo ouvindo as legendas.

**Como o roteiro é escrito agora (v5.2.0):** uma ideia só por vídeo; uma pergunta central que só o filme responde; a última frase é escrita primeiro; o gancho abre essa pergunta nos 3 primeiros segundos; cada frase tem que passar no teste do "e daí?" — se ela não deixa você mais curioso, ela é cortada. Nada de resumo cronológico. O nome da obra só aparece no final, como antes.

**O que mudou em v5.2.0:** o linter agora avisa quando um trecho do roteiro cresce demais (o gancho comendo 40% do texto é o caso comum), quando o roteiro tem mais de 4 nomes de personagem, quando a duração não cai em nenhuma faixa (short 28-35 s, filme 90-170 s, série 100-180 s) e quando um fato foi usado sem fonte. Também: um título que também é palavra comum ("It", "Her", "Up") não trava mais a produção — o linter avisa para você conferir com o olho. No `project.json` há dois campos novos: `work_title` (o nome da obra, que o linter exige no final) e `format` (a faixa de duração).

**Exemplo pronto:** `assets/example-dark-30s/script.txt` — Dark em 30 segundos, nesse formato.

**Como ela melhora:** cada vídeo atualiza a memória viva (claude/13_LIVING_MEMORY.md). Uma lição vira regra quando repete (bug: 1 vez com teste; técnica: 2 vídeos; desempenho: 3 vídeos publicados comparáveis; decisão sua: na hora). Com 3 ou mais regras novas, peça "atualize a skill": você recebe um novo arquivo para salvar.
