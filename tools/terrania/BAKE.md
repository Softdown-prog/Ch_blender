# Terrania canonical bake — agent quick start

**Montarias candidatas (pedido do dono, 2026-12-06):**
[piloto equino](mounts/README.md), mesmo Blender 5.3.0 e estúdio, mas plano próprio
13×8 para preservar oito direções e doze fases. O executor de monstros 8×4 não
deve ser usado como atalho. Sem promoção ou fila das outras nove antes do aceite.

**Candidatos Oeste V2:** [guia e medidas](WEST_V2.md). O executor isolado
`candidate_v2.py` mede 32 poses, gera prévias das quatro vistas e bloqueia o
final sem revisão humana vinculada aos hashes. Complementa o executor canônico
V2 com o portão de revisão das prévias; ainda exige homologação visual e no jogo.

> **Requisito V2 (decisão do dono, 05/12/2026):** quatro direções reais, 8×4/32 quadros, sem espelhar oeste. O conteúdo V1 abaixo descreve o executor atualmente implementado, não o novo requisito. Antes de novos bakes definitivos leia [migração V2](../../docs/TERRANIA_SPRITES_V2.md). Leitura/auditoria V2 implementada (layout explícito); roteamento candidato V2 preparado; execução real e limites finais pendentes.

Profile `terrania` (bpy 5.3.0), not experimental `terrania_actor`.

Keep one model and recipe under `tools/terrania/handoffs/<asset-id>/`. Request a candidate via a NEW uniquely named `tools/terrania/bake_jobs/<job-id>.job.json`:

```json
{"contract":"CH_TERRANIA_BAKE_REQUEST_V1","profile":"terrania","jobId":"coral-crab.review.002","assetId":"coral-crab","kitCommit":"b14bdcdd94a40a6081cc00de6802f7dfd9397ea0"}
```

Validate before pushing: `python tools/terrania/bake_request.py --job-id coral-crab.review.002`. A push to main must add exactly one request; editing models/workflows does not launch an expensive bake. For a retry use workflow_dispatch with existing job_id. Do not enqueue historical jobs in bulk. The example is NOT a submitted job. Allowed kit commits are explicit in bake_request.py; verify a newer kit before adding its exact commit.

The generic workflow stages only the selected model, recipe, shared runner and canonical kit. It uses the existing digest, two CPU threads, 1536 MiB, no network in the render container. Full output in the artifact named after the job: PNG, 24 frames, full report, raw log, source hashes, exact image and kit reference. Success logs include only the compact summary; no Base64. Transfer real PNG bytes through artifact tooling or an explicit separate verified export (not yet generalized). Structural validation is not visual approval. No automatic promotion to the game or installation on VPS.

Historical evidence remains at [crab run 47539061672](https://github.com/Softdown-prog/Ch_blender/actions/runs/47539061672) and [serpent run 47545669786](https://github.com/Softdown-prog/Ch_blender/actions/runs/47545669786). Neither result is replaced by this refactor.

## Resultados compactos e transferência

Use a linha `CH_BAKE_RESULT` ou o resumo do workflow; contrato `CH_TERRANIA_BAKE_RESULT_V1`. Sucesso requer todas as etapas, manifesto conferido e artefato com ID e URL. Erros indicam etapa e código estável (por exemplo CH_BAKE_REQUEST_INVALID, CH_BAKE_HOST_CAPACITY, CH_BAKE_OOM, CH_BAKE_TIMEOUT, CH_BAKE_INTEGRITY, CH_BAKE_UPLOAD); cancelamento pode impedir a geração. Não confundir validação estrutural com aprovação visual. Baixe e extraia o ZIP em uma pasta nova e execute `python tools/terrania/bake_result.py check --root <pasta> --job <id> --asset <asset>` para verificar os bytes pelos hashes do relatório; o modo check confere o manifesto original sem sobrescrevê-lo; confiança na origem do artefato é necessária. Nunca publique bytes a partir de logs. O transporte verifica integridade, não autenticidade independente ou nova análise de pixels. A publicação entre repos ainda é manual.

## Cache conservador e retomada

`CH_TERRANIA_FRAME_CACHE_V1`: fingerprint de todos os arquivos staged (incluindo kit, estúdio, receita, modelo e executores), commit do kit, digest da imagem, CPU/microcode/flags, arquitetura, kernel e threads. Cache GitHub Actions somente da main, com chave exata por fingerprint; preferir checkpoint completo, depois parcial mais recente. Cada PNG é registrado atomicamente após validar formato, dimensão, transparência e margem; na recuperação, SHA e pixels são conferidos. A sequência de poses e atualizações da cena continua canônica mesmo ao pular o render dos quadros recuperados. Um quadro não registrado não é reutilizado. Checkpoint parcial é salvo se o workflow chegar à etapa de salvamento; cancelamento abrupto do host pode perder progresso. Falha do serviço de cache não aprova nem bloqueia um render válido. Evicção do cache ou mudança de CPU/kit/receita força novos renders. Não é garantia de equivalência binária entre CPUs nem revisão artística. Não usar cache para aprovações. Relatório inclui contagem de quadros recuperados/renderizados. Nenhuma mudança de configuração da VPS; armazenamento persistente nela ainda pendente.

## Materiais reutilizáveis

`python tools/terrania/material_library.py list --kind fur` ou `describe glacial-wolf.crystal`. As entradas guardam o material exato e sua origem; `game-recipe-reference` significa proveniência de receita do jogo, não aprovação para outra criatura. `candidate-render-reference` não promove o candidato. Copie `spec` para a receita individual (sem referências dinâmicas durante o bake). `linearize '#808080'` converte sRGB para RGB linear; `inputSwatchSRGB` é somente amostra de entrada sem luz, não previsão de AgX. Não substitua paletas publicadas nem altere o estúdio. Veja [guia de materiais](materials/README.md).

Calibração de aparência: consulte o artefato do workflow `terrania-material-calibration.yml` para PNGs reais, amostras medidas e origem. O resultado só vale para a geometria e estúdio da calibração; não substitui revisão no jogo.

Auditoria visual pós-render (sem Blender): `python tools/terrania/visual_audit.py --sheet <PNG> --recipe <JSON> --out <novo JSON>`. Use `--expected-sha256` quando houver evidência confiável. Relatório detalhado e resumo compacto CH_VISUAL_AUDIT. Mede dimensões em unidades de jogo, centro e base relativos ao pivô, luminância opaca e transições visíveis; avisos heurísticos exigem revisão, nunca aprovação automática. Não compara geometria com o painter antigo nem executa teste em jogo. Workflow `terrania-visual-audit.yml` usa artefatos existentes; integração automática no bake ainda pendente.

Preflight geométrico V1: antes de Cycles, container separado avalia 24 poses e projeta geometria avaliada na câmera ortográfica. Erro CH_BAKE_GEOMETRY impede render; relatório `geometry-preflight.json` indica pose e causa. Inclui instâncias avaliadas em suas próprias matrizes; divergências viewport/render de modificadores continuam proibidas. Não substitui validação de pixels. `visual-audit.json` após render é diagnóstico, nunca aprovação. Manifesto vincula ambos ao relatório da folha. Cache anterior invalida pela mudança de executor. Nenhum ajuste no modelo ou iluminação.

Correção após run 47552670687: a primeira pose do caranguejo encontrou uma instância avaliada. O preflight agora mede a geometria de cada instância com sua matriz própria; não ignora sua silhueta. Nova validação real necessária.

## Auditoria de referência 8×4 (somente leitura)

`python tools/terrania/visual_audit.py --layout-version 2 --sheet /path/to/candidate.png --recipe /path/to/recipe.json --out /tmp/audit-v2.json`. V2 usa nomes front/back/side/west e orçamento candidato 350000 bytes. V1 continua padrão; não passa folha 8×4 como V1. A receita estrutural atual do jogo ainda tem ID V1 (ADR 0237); não inferir versão pelo ID. Sem nova fila, cache, promoção ou render V2 neste passo.

O núcleo de preflight/render e cache aceita `--layout-version 2` de forma explícita. O roteamento V2 agora exige pedido V2 e kit fixado de quatro vistas; homologação por piloto ainda pendente. Não usar a opção V2 com kit histórico de três direções; plano recusa quantidade e rotações divergentes. Nenhuma aprovação automática.

## Pedido candidato V2

Contrato CH_TERRANIA_BAKE_REQUEST_V2: mesmos cinco campos, kitCommit fixado em fdcaca5b5f9c49c500ce16ee97c6372c9382f993, revisão ADR 0237 com quatro vistas e empacotador 8×4. V1 continua limitado aos dois kits históricos; não misturar kits/layouts. Exemplo (não é pedido submetido):

```json
{"contract":"CH_TERRANIA_BAKE_REQUEST_V2","profile":"terrania","jobId":"coral-crab.full-v2.example","assetId":"coral-crab","kitCommit":"fdcaca5b5f9c49c500ce16ee97c6372c9382f993"}
```

Workflow usa layout e contagem derivados do pedido, preflight de 32 poses, cache/fingerprint V2 e manifesto CH_TERRANIA_ARTIFACT_V2. V2 exige checkpoint, preflight limpo, auditoria das quatro vistas e relatório compatível. Resumo CH_TERRANIA_BAKE_RESULT_V2 em sucesso ou falha após resolução explícita do pedido. O workflow repassa a versão validada ao resumo, mesmo sem pasta de saída; divergência entre plano e manifesto bloqueia sucesso. Somente falhas antes da resolução mantêm envelope V1 sem versão conhecida. Limite candidato 350000 bytes, sem paleta automática; publicação no jogo ainda limitada pelo contrato do Terrania. O primeiro piloto é separado, sem promoção ou alteração de VPS. Nenhuma alteração nos pedidos históricos.

### Evidência de recursos V2

O verificador de transferência exige métricas válidas de duração (até 1200 s + 15 s de encerramento), pico cgroup (até 1536 MiB), RSS positivo e finito, 2 threads e 64 samples. Render e preflight precisam estar em estado `exited`, sem OOM e com código inteiro zero. O resumo V2 inclui `resources` com pico cgroup, RSS, threads e samples, além do campo `seconds` existente. RSS e cgroup são métricas distintas; somente o cgroup é comparado com o limite do container. Os limites são os do workflow candidato existente, não uma nova política de admissão nem homologação da VPS. V1 histórico permanece compatível. O primeiro piloto real (run 47587235687) registrou 179.909 s, 475648000 bytes de cgroup e 672.59 MiB de RSS. Não modificar os limites de execução ou instalar o worker por esta validação.

## Icones 3D dos itens de monstro (Terrania ADR 0242)

Workflow `terrania-loot-icons.yml` (somente `workflow_dispatch`): `kit_ref` (commit do Terrania com `scripts/sprites3d/loot_icons.py`, listado em `tools/terrania/loot/kit_refs.txt`) e `samples` (padrao 64). Stage isolado (kit.py, estudio, `loot_icons.py`, `build_loot_atlas.py`, `loot/looks.json`), Blender 5.3 sem rede (2 vCPU, 1536 MiB), 192 px por icone, empacotamento igual ao do jogo (celulas de 64 px). Artefato `terrania-loot-icons-<run>`: `loot-icons.png`, `loot-icon-atlas.ts`, quadros, `manifest.json` (SHA-256 de cada arquivo e se a folha e identica a publicada no Terrania) e logs. Estado `candidate-not-approved`; nao grava no Terrania. Item novo: refazer `looks.json` no Terrania (`dump-loot-looks.mts`) e liberar o commit novo em `kit_refs.txt`.

## Moradores (NPCs) do Terrania em lote (ADR 0256 do jogo)

Os 33 moradores são UM modelo paramétrico (`npc.py` + `biped.py`, copiados do kit fixado) com a ficha de cada um em `game-recipes/npcs/roster.json`. `python tools/terrania/npc_handoffs.py write` gera `handoffs/<id>/<id_com_sublinhado>.py` (invólucro que entrega a ficha e a receita) e `<id>.recipe.json` (formato de criatura: caixa 4,0, célula 96, 64 amostras, 288 px). O pedido V2 de cada um é `<id>.npc-v2.001.job.json` (`write-jobs`); eles não ficam na main (um push na main só aceita um pedido novo): rode `python tools/terrania/npc_handoffs.py write-jobs` num branch para recriá-los. Rodada de 2026-12-07: 33 de 33 passaram (branch `terrania-bake-output`, `results/<id>.npc-v2.001/`, kit `16b52ce1`).

- Um morador: `workflow_dispatch` de `terrania-sheet.yml` com `job_id` e `publish=true`.
- Todos, em sequência: `tools/terrania/run_npc_batch.sh <branch> [id ...]` (despacha um pedido, espera terminar e passa ao próximo, porque o grupo de concorrência guarda só um pedido em espera). Um workflow com matriz `max-parallel: 1` seria o caminho natural, mas um arquivo de workflow novo só aceita `workflow_dispatch` depois de existir na main; não foi enviado sem teste.
- `publish=true` grava a folha verificada e as evidências (sem os 32 quadros) no branch `terrania-bake-output`, em `results/<job>/`, para quem não consegue baixar artefatos: `report.json` e `artifact-manifest.json` trazem os SHA-256. A folha do CH não tem paleta; o jogo reduz para 80 cores com `build_atlas.py palette=80` sobre ela (mesma operação, mesmo resultado).
- O preflight exige 2 px de margem em todas as 32 poses: a primeira rodada local pegou o cajado do Gorrak e do Khemet cortado no topo (corrigido no `npc.py`). A verificação de movimento exige 4 poses de caminhada distintas em 6 quadros (o `walk` antigo repetia poses: só 3).

## Prancha GIF de caminhada (V2)

Novos bakes canônicos V2 incluem `walk-preview.gif` ao lado da
spritesheet RGBA. A prancha mostra sul/frente, norte/costas, leste/direita
e oeste/esquerda, sincronizados em um loop de seis fases. Os dois quadros
de preparo não entram. A linha indica o pivô, e o ritmo fixo do GIF é só
para revisão, não define a velocidade de caminhada no jogo.

O GIF é derivado do PNG original, sem novo render, sem espelhar direções
e sem modificar o PNG. O relatório e o manifesto vinculam tamanho e hash
ao PNG de origem. O arquivo acompanha a transferência opcional para
`terrania-bake-output`, não entra no jogo e não aprova o candidato.
Artefatos V1 e V2 anteriores continuam verificáveis.

Para gerar de uma folha V2 que já existe, sem renderizar outra vez:

```sh
python tools/terrania/walk_preview.py --sheet dune-rat.png \
  --foot-y 77 --title "Rato das Dunas" --output walk-preview.gif
```

Use o `footY` do relatório/receita daquele candidato.
