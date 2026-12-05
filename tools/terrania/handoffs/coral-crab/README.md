# Handoff do Caranguejo de Coral — candidato, NÃO aprovado

Fonte normativa: Terrania main em [fcf46d2](https://github.com/Softdown-prog/Terrania/commit/fcf46d2efde4c8b6a37fc62d58a0019ae914f3d5), `docs/CRIATURAS_3D.md`, ADR 0225/0226. Já existem quatro sprites (Gigante de Gelo, Lebre da Neve, Raposa Ártica e Corvo da Nevasca). Não copiar/forkar o kit ou alterar o estúdio do jogo.

A folha oficial é 8×3: frente/costas/lado direito, seis quadros de caminhada (0 parado), dois de preparo. Câmera 28°, Cycles CPU, AgX, OIDN, 3x supersample com LANCZOS e alpha premultiplicado. O padrão candidato antigo (60°, oito direções, atlas por clip) não é compatível. A versão Blender usada nas receitas do jogo é bpy 5.3.0; CH Blender é 4.2.3 e o backend CPU legado desliga denoising: equivalência visual NÃO demonstrada.

Arquivos abaixo são uma proposta de modelo/receita para revisão, não um job ativo. O caranguejo mantém carapaça, oito patas locomotoras, duas pinças e corais. A geometria e a animação são candidatas, sem teste Blender. O modelo usa o kit do Terrania como autoridade. Copiar manualmente para um checkout de trabalho isolado do Terrania (`scripts/sprites3d/coral_crab.py` e `scripts/sprites3d/recipes/coral-crab.recipe.json`), somente na etapa de revisão, e executar a partir dele:
```bash
python scripts/sprites3d/coral_crab.py -- out/crab-proxy 480 32 test 0 0 0
# após revisar, render de todos os quadros para pasta candidata, não public/
python scripts/sprites3d/coral_crab.py -- out/crab-frames 480 64 all
python scripts/sprites3d/build_atlas.py out/crab-frames out/coral-crab.png 160
```
Não promover sem prévia comparativa e captura real do herói, ajuste da escala, registro e ADR corretos, carimbo do output real, testes de caminhada/respawn, build e checks. A receita ainda tem ADR pendente e largura antiga nula intencionalmente; não falsificar medições. A ordem oficial de conversão é Norte, Centro, Sul, Oeste, Leste. Este é um protótipo técnico, não antecipação de promoção do Leste.

O validador `tools/terrania/runtime_contract.py` verifica compatibilidade estrutural e orçamentos (250000 bytes do estúdio), não aprovação de arte. Testes sintéticos: 4/4. Não houve execução Blender, workflow, integração ao runtime ou mudança na main de qualquer repo. Não há PNG gerado.

## Folha direcional candidata

A prévia de frente foi aceita como base pelo dono; não mudar o modelo neste bake. O workflow `.github/workflows/terrania-crab-sheet.yml` usa a imagem GHCR validada por digest, o mesmo kit, preset e empacotador do Terrania fixados em `fcf46d2efde4c8b6a37fc62d58a0019ae914f3d5`, AgX explícito, 64 amostras, OIDN, duas threads, limite 1536 MiB. Renderiza 24 PNGs reais a 480 px, monta a folha a 160 px por célula (1280×480), verifica cada quadro e o orçamento do runtime, e testa diversidade mínima dos quadros. A folha fica em artefato do Actions, não em public/creatures. Inclui as quatro folhas de referência reais e suas receitas para comparar estilo e proporções. Nenhuma promoção, mudança no Terrania ou deploy da VPS; comparação com desenho antigo, captura real do jogo, ADR e registro continuam pendentes. O teste de diversidade não prova qualidade da animação.

## Executor atual

O workflow antigo acima é histórico; para novos bakes use [executor compartilhado](../../BAKE.md). O run 47539061672 e sua folha permanecem evidência histórica; a integração do caranguejo ao Terrania foi publicada no commit b14bdcd, CI 47541078010. Refinamento lateral pendente.

## Migração obrigatória V2

A folha 8×3 acima é histórica. O dono exige quatro direções renderizadas de verdade, sem espelhamento: [plano V2](../../../../docs/TERRANIA_SPRITES_V2.md). Refazer todos os 32 quadros do caranguejo quando o kit V2 estiver homologado; preservar o PNG publicado até revisão e promoção. Não disparar o bake V1 por esta nota.
