# CH Blender — perfil Terrania V1 (candidato)

> **Nova decisão do dono:** a evolução canônica será 8×4 (32 quadros, quatro direções reais sem espelhamento). [Plano V2](TERRANIA_SPRITES_V2.md). V1 permanece em execução até migração homologada. Este perfil de oito direções continua experimental.

> **Atualização após ADR 0225/0226:** o pipeline abaixo é experimental e não gera o formato oficial do jogo. A main do Terrania consolidou câmera 28° e folha 8×3. Ver [handoff e contrato de compatibilidade](../tools/terrania/handoffs/coral-crab/README.md). Não promover os atlas experimentais.

Primeira fatia isolada da adaptação. O Terrania mantém Phaser/Canvas 2D, tiles de 32×32 e colisão autoritativa independente da arte. City Horizon permanece com os contratos atuais. Não alterar câmera, estúdio, validadores ou jobs existentes.

## Interface funcional

`tools/terrania/profile.json` define escala, direções de tela, clips e orçamento por atlas (provisório: 2048 px por eixo e 16 MiB RGBA decodificado). `pack.py` aceita quadros PNG RGBA **já renderizados e reduzidos à escala final do jogo**, sem sombra assada (o runtime desenha a sombra). Mantém o pivô de chão idêntico em todos os quadros, sem recortes por frame nem redimensionamento. Cada clip recebe um atlas e manifesto separados, incluindo hashes, duração, retângulos e bytes decodificados. A ordem é definida pelo perfil, não pelo nome do arquivo. O manifesto permanece candidato; não promove arte.

Exemplo de entrada (cada direção precisa de todos os quadros na ordem do perfil; exemplo abreviado):

```json
{"contract":"CH_TERRANIA_FRAMES_V1","assetId":"coral-crab","clip":"idle","tilePixels":32,"frameSize":[96,96],"pivot":[48,80],"frameCount":1,"frameDurationMs":150,"directions":["south","southwest","west","northwest","north","northeast","east","southeast"],"frames":[{"direction":"south","frame":0,"file":"south-0.png","pivot":[48,80]}]}
```

Complete os outros sete registros. O pivô deve ser medido da projeção da origem do modelo, não do centro da silhueta. O exportador rejeita arquivos faltantes, duplicados, vazios, sem alpha, bordas tocadas, dimensões ou pivôs inconsistentes, caminhos externos e atlas acima do orçamento.

```bash
python -m pip install Pillow
python tools/terrania/pack.py --spec frames.json --input rendered --output out/terrania/coral-crab
python -m unittest discover -s tools/terrania -p 'test_*.py' -v
```

## Próxima fatia de integração com Blender

A câmera CH_CAMERA_V1 está congelada em 45°/30° e o gate atual mede quatro direções e grid 128×64. Não reutilizar essa etiqueta fingindo que equivale ao Terrania. A câmera candidata está isolada em `camera.py`; calibrar visualmente câmera, luz, escala e pivô contra captura real dos primeiros monstros 3D que entrarem no Terrania. A partir da referência, estender o gate por perfil sem alterar o default City Horizon; validar todos os ângulos e extremos de cada animação. Usar a fila CH_BLENDER_AGENT_JOB_V1 com ID único, preflight, proxy SOUTH, revisão humana explícita e bake final; não usar o pack como atalho da aprovação. Não há modelo nem job Blender de render nesta entrega.

Os oito ângulos são capacidade de exportação, não exigência de alterar o gameplay: o renderer atual expõe facing lateral e moving/casting/hurtTime. O adaptador TypeScript deverá consumir estados de animação sem alterar dano, colisão, cooldown, IA ou loot. Preservar o procedural como fallback. Medir carregamento, tamanho comprimido, memória total e tempo de frame antes da promoção (desktop e Android). Os limites por atlas não garantem orçamento total de download. Definir fps, dimensões, número de quadros e identidade gráfica após a referência real.

## Câmera candidata — fatia 02 (2026-12-05)

`CH_TERRANIA_CAMERA_CANDIDATE_V1` propõe câmera ortográfica orientada com +X à direita, +Y ao norte e +Z para cima. A inclinação inicial é 60° acima do chão, ajustável; 32 pixels por unidade Blender no eixo horizontal. A profundidade projetada vale 32 × sen(60°) ≈ 27,71 pixels por unidade, portanto o preset é para **atores**, não uma projeção de tiles quadrados do mapa. Não distorcer o sprite para compensar. A câmera mantém o mesmo pivô de origem e escala em telas quadradas, retrato e paisagem; o tamanho final é definido pelo ativo e pelo orçamento, sem recortar por quadro. A iluminação, as rotações dos modelos e o gate de enquadramento de todas as poses ainda não foram integrados.

A função `configure_camera` cria uma câmera Blender dedicada em uma cena fornecida, com RGBA transparente, sem alterar presets City Horizon. `probe_camera_blender.py` verifica projeções reais em nove combinações de formato e inclinação, sem renderização cara.

```bash
python -m unittest discover -s tools/terrania -p test_camera.py -v
blender --background --factory-startup --python-exit-code 1 --python tools/terrania/probe_camera_blender.py
```

Validação da entrega: quatro testes matemáticos locais passaram (Python 3.13). O probe Blender não foi executado; Blender e clone integral não estavam disponíveis no ambiente. Nenhum ativo foi aprovado. A referência consultada no Terrania foi a main `3847d572554e6fe0391f13b0031fce20b6b83ff2`, anterior à entrada dos novos monstros 3D. A elevação escolhida é experimental, não uma decisão estética definitiva.

## Estúdio e materiais candidatos — fatia 03 (2026-12-05)

O estúdio de atores do Terrania agora possui preset próprio (`studio.json`) e construtor (`studio.py`) que exige cena vazia. Não modifica o mundo, câmera, luzes ou materiais do City Horizon. As luzes ficam fixas enquanto o modelo deverá girar: principal quente (450 W, noroeste), preenchimento frio (140 W, sudeste), recorte suave (100 W, norte). Ambiente frio discreto, Cycles CPU, 24 amostras, seed fixa 17, denoising desligado para compatibilidade com o backend legado; valores experimentais, sujeitos a render real. Fundo RGBA, sem plano de chão: a sombra de contato continua no runtime.

`material.py` cria materiais Principled BSDF novos por papel (pele, carapaça, pedra, metal, tecido), com cor linear RGB fornecida pela ficha de cada ativo. As cinco famílias fixam rugosidade/metalicidade candidatas; não são texturas completas nem substituem a identidade individual. O hash de configuração é determinístico e permite detectar mudanças na receita; não comprova que a cena não sofreu alterações posteriores. A etapa seguinte deverá verificar o estado real da cena e enquadramento durante todas as poses.

```bash
python -m unittest discover -s tools/terrania -p 'test_*.py' -v
blender --background --factory-startup --python-exit-code 1 --python tools/terrania/probe_studio_blender.py
```

Validação local: 11 testes Python (3 atlas, 4 câmera, 4 estúdio) aprovados, usando cópia dos módulos anteriores e novos arquivos; nenhum Blender disponível neste ambiente. O probe de criação de cena e materiais foi escrito, mas não executado. Não houve render de criatura, aprovação estética, mudança no City Horizon, fila de produção ou importação no jogo. Referência da main do Terrania permanece `3847d572554e6fe0391f13b0031fce20b6b83ff2`, sem novos sprites 3D.

## Preflight de geometria e animação — fatia 04 (2026-12-05)

O gate puro `geometry_gate.py` verifica a sequência completa (oito direções × 1 a 32 quadros), geometria não vazia, limites finitos, margem mínima de 2 px, pivô estável (tolerância 0,01 px), ausência de vértices abaixo do chão além de 0,05 unidade e papéis semânticos obrigatórios declarados por ativo. Contato com o chão é opcional para criaturas aéreas; papéis de malha são propriedades `terrania.role` do objeto (não confundir com papéis de material). O relatório identifica a direção e o índice do quadro com falha, sem aprovar arte.

O adaptador `blender_gate.py` mede a geometria avaliada de malhas descendentes de uma raiz EMPTY sem pai, na cena dedicada, em cada quadro solicitado. Assume modelo base olhando para -Y; gira a raiz em passos de -45° para a ordem do perfil. As animações de pose ficam nos descendentes; sem root motion. Compara projeção real da câmera com quatro pontos de referência matemática, rejeita malha vazia, geometria fora da profundidade da câmera, mudanças de resolução/alpha/pivô e objetos renderizáveis fora da raiz. Não renderiza PNGs. É conservador: instâncias e tipos não-mesh precisam ser convertidos antes da validação; modificadores com visibilidade divergente entre viewport e render são rejeitados. A malha avaliada em viewport ainda pode diferir do render (por exemplo subdivisão com níveis diferentes). O gate não comprova ausência de interpenetração, continuidade artística, orientação semântica do modelo, iluminação sem deriva ou cobertura de quadros intermediários não amostrados. Essas verificações e a validação do Blender real ficam pendentes antes da integração na fila.

Exemplo dentro do Blender, depois de construir cena e modelo:
```python
from blender_gate import preflight
report = preflight(scene, root, spec, range(1, 9), required_roles=("body",), grounded=True)
if report["status"] != "pass":
    raise RuntimeError(report)
```

Testes locais: 17 aprovados (3 atlas, 4 câmera, 4 estúdio, 6 geometria), em Python 3.13. O adaptador foi compilado sintaticamente com py_compile, mas não executado em Blender; o ambiente não possui o executável. Não houve render, job enfileirado nem promoção. Os limiares são candidatos, sujeitos a avaliação visual. Nenhuma alteração nos contratos City Horizon.

## Integração com a fila — fatia 05 (2026-12-05)

Nova operação `terrania_actor` no worker existente e no contrato do CLI. Job CH_BLENDER_AGENT_JOB_V1 com ID exclusivo prefixado por `terrania.`, receita JSON versionada em `tools/terrania/recipes/` e diretório de saída exclusivo sob `out/ch_blender_agent/`. Não aceita script/args arbitrários. Builders são registrados explicitamente em `queue_contract.py`; primeiro builder é apenas uma caixa de calibração, não um monstro. O worker valida a receita antes de iniciar o Blender, coleta hashes dos módulos e receita, chama o entrypoint dedicado e exige relatórios frescos de preflight. Para proxy, renderiza SOUTH no primeiro quadro com até oito amostras, verifica PNG RGBA, dimensões, bordas, hash e correspondência com a receita. O studio candidato não foi alterado. Os contratos City Horizon continuam usando seu próprio caminho. Não há modificação no workflow.

Exemplo fora da fila ativa (não dispara o runner por push):
```bash
python tools/ch_blender/ch_blender_cli.py validate-job --job tools/terrania/examples/terrania.calibration.proxy.001.job.json
python tools/ch_blender/ch_blender_cli.py run-job --job tools/terrania/examples/terrania.calibration.proxy.001.job.json --report out/ch_blender_agent/reports/terrania.calibration.proxy.001.report.json
```
Pillow necessário no Python externo do worker, tal como para as outras revisões de proxy. Para execução pelo runner Windows, copiar o exemplo com ID e saída únicos para `tools/ch_blender/jobs/` e usar o fluxo existente (push na main ou workflow_dispatch com job_path). A operação rejeita estágio final inclusive se houver campos de aprovação; só habilitar após validar o Blender real, fixar a calibração e implementar vinculação da aprovação ao proxy e aos hashes, bake completo e validação de atlas. A caixa não valida anatomia de criaturas. Nenhum job foi submetido ou executado no runner nesta entrega.

Validação local: 21 testes unitários dos módulos Terrania (4 novos de contrato da fila); entrypoint e builder compilados com py_compile. Sem execução da integração completa do worker, dos testes gerais City Horizon nem do Blender, pois não há checkout completo/executável disponíveis. O relatório de prévia é candidato, não promoção ou aprovação de arte.

## Alinhamento ao Terrania real — fatia 06 (2026-12-05)

A main avançou para `fcf46d2efde4c8b6a37fc62d58a0019ae914f3d5`. Registrada a divergência entre o perfil experimental CH e o kit oficial. Adicionado validador estrutural do runtime e proposta inicial de modelo/receita coral-crab em handoff separado. Quatro testes Python sintéticos passaram; nenhum render real. A integração da fila ao kit oficial e equivalência Blender 4.2.3/5.3.0 continuam pendentes. Manter final bloqueado e não modificar o Terrania.

## Referência atualizada ao Terrania (2026-12-05)

`runtimeCompatibility.sourceCommit` passou para `1d507e5650761572fdef0266e1ac237178ea3bce` (main do Terrania com o lote 2 do Norte aprovado pelo dono: Yeti Boreal, Mamute Blindado da Tundra, Urso Polar Rúnico e Lobo de Cristal Glacial, ADR 0227). O formato oficial não mudou (28°, folha 8x3). O kit ganhou `quad_legs()`, `trot_pose()` e os materiais `glow` e `crystal`; receitas novas em `scripts/sprites3d/recipes/` do Terrania. O pin do workflow `terrania-crab-preview.yml` (fcf46d2) foi mantido de propósito, para a prévia continuar reprodutível.

## Prova de capacidade da VPS

Ver [prova isolada de capacidade](../tools/terrania/vps/README.md). Primeiro validar bpy 5.3.0/Cycles CPU/OIDN em 2 vCPUs e 1536 MiB, sem tocar no worker legado ou no Painel. Ainda não instalada nem executada; nenhuma promoção.
