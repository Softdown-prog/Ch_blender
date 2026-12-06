# Terrania — migração obrigatória para quatro direções reais (V2)

**Decisão do dono — 2026-12-05.** Todo monstro pré-renderizado do Terrania deve passar a ter quatro linhas com quatro direções renderizadas independentemente no Blender. A vista oeste (esquerda) não pode ser derivada do espelhamento da vista leste (direita). Este documento é requisito de evolução aprovado pelo dono, **não declaração de implementação ou de aprovação artística**. O runtime do Terrania já aceita V2; na revisão fdcaca5 o outro agente integrou 28 folhas 8×4. O pipeline CH permanece V1 para execução; a aprovação artística e a homologação coordenada continuam pendentes. City Horizon e o perfil experimental de oito direções não entram nesta migração.

## 1. Novo layout obrigatório

Uma folha PNG por espécie, células quadradas de lado C, **8 colunas × 4 linhas (32 quadros)**. Preservar as três primeiras linhas para facilitar a transição; acrescentar oeste como linha 3. Direções de tela, não a região de nascimento da criatura.

| Linha (índice) | Direção / vista | Colunas 0–5 | Coluna 6 | Coluna 7 |
|---|---|---|---|---|
| 0 | Sul / frente, descendo | caminhada; 0 parado | preparo médio | preparo máximo |
| 1 | Norte / costas, subindo | idem | idem | idem |
| 2 | Leste / direita | idem | idem | idem |
| 3 | Oeste / esquerda | idem | idem | idem |

Manter a fase de caminhada n/6 e os dois preparos do golpe. Renderizar cada combinação de direção e pose em geometria 3D real: girar o modelo para a direção oposta com a câmera ortográfica a 28°, luzes e estúdio fixos. Não usar flip horizontal de PNG, escala X negativa da imagem, cópia de quadro ou duplicação artificial de linhas. Usar nomes distintos front_N, back_N, side_N (leste), west_N (oeste), N=0..7, conforme ADR 0237 do Terrania. Manter side evita renomear referências existentes. Verificar a correspondência da rotação com direção de tela no piloto; não presumir ângulos por nome.

A luz, armas, marcas, garras, caudas, cristais e outros detalhes assimétricos devem permanecer coerentes com o modelo e o mundo. Não exigir que todos os pares leste/oeste sejam diferentes byte a byte: modelos simétricos podem produzir semelhança natural. Provar a renderização independente com registros de direção/pose, hashes e revisão de uma criatura assimétrica, não somente pela desigualdade dos hashes.

## 2. Escala, dimensões e limites — revisão necessária

Revisão de referência: Terrania main [4dda657](https://github.com/Softdown-prog/Terrania/commit/4dda657debb0d3e0fc1d72854186382a99df367f). A função spriteCell.ts usa mirror para oeste no V1. O validador CH usa 250000 bytes, mas o teste do jogo usa 250×1024 = 256000 bytes por folha e 12×1024×1024 = 12582912 bytes no total; essa divergência deve acabar no V2. Inventário da revisão: 25 PNGs em public/creatures, 3502640 bytes comprimidos somados, maior boreal-yeti.png com 249963 bytes. A contagem é fotografia desta revisão; recensear o registro inteiro no início da migração.

| Célula C | Folha V1 | Folha V2 | RGBA V2 decodificado (bytes) |
|---:|---:|---:|---:|
| 112 | 896×336 | 896×448 | 1605632 |
| 128 | 1024×384 | 1024×512 | 2097152 |
| 160 | 1280×480 | 1280×640 | 3276800 |
| 192 | 1536×576 | 1536×768 | 4718592 |
| 256 | 2048×768 | 2048×1024 | 8388608 |

Fórmula V2: largura=8C, altura=4C, 32 células, memória bruta RGBA=128C² bytes por folha. Mantendo C, há 33,33% mais pixels/quadros; não é promessa de aumento proporcional de tamanho comprimido, tempo ou pico de RAM. Manter inicialmente C=64..256, escala pxPerUnit, pivô footX/footY, sombra, barY, render 3C, 64 samples, AgX/OIDN e enquadramento do jogo; qualquer ajuste de escala exige comparação no runtime. Não diminuir célula, qualidade de cor ou transparência para esconder estouro do orçamento.

**Proposta inicial para medir e homologar, não limite já em vigor:** teto uniforme de 350000 bytes por PNG (350 kB decimais, ≈341,8 KiB; 40% acima dos 250000 bytes do CH V1) e 16777216 bytes de download total (16 MiB). O simples fator 4/3 do limite CH daria 333334 bytes arredondados para cima; a margem inicial de 350000 permite avaliar compressão e detalhes sem aceitar aumentos ilimitados. Medir PNGs reais (incluindo maiores/assimétricos), tamanho total previsto para todo bestiário, memória decodificada/residente, decodificação, carregamento, FPS e desempenho desktop/Android. Usar bytes inteiros no contrato e mostrar kB ou KiB corretamente. Fixar os valores finais no ADR do Terrania e nos contratos CH/Painel/MCP antes de produção. Não confundir 16 MiB de download comprimido com memória decodificada. Se necessário, avaliar compressão sem perdas, quantização com comparação visual, carregamento sob demanda e descarte de texturas; sem sacrificar identidade artística.

## 3. Migração integral, em microtarefas

1. Terrania: criar ADR V2 e atualizar docs/CRIATURAS_3D.md; versionar formato/layout por espécie, receita, estúdio/kit e registro. Manter leitor V1 para os assets existentes durante transição; leitor V2 escolhe linha 3 quando vertical=0 e facing=-1, sem espelhamento de sprite em qualquer direção. Testar mudança de heading, caminhada, parada, preparo e fallback procedural. Sem mudança de IA, hitbox, combate, spawn, loot ou gameplay.
2. Kit e empacotador: gerar as 32 poses com as mesmas fases, câmera, luzes, pivôs e escala. Suportar o piloto antigo ice_giant.py que não usa kit comum. Contrato V2 explícito, sem reetiquetar V1; rejeitar linha ausente, 8×3 indevido, dimensões, alpha, clipping, peso e nomes errados. Receitas e carimbo de SHA/bytes devem acompanhar o formato.
3. CH Blender: atualizar em conjunto bake_request.py, render_sheet.py, runtime_contract.py, geometry_preflight.py, frame_cache.py, visual_audit.py, bake_result.py, workflows e documentação de capacidade. Preflight de 32 poses, quatro direções na auditoria visual, pacote de 32 quadros, manifesto com prova de cada vista e checagem de integridade. Novo namespace/versão de cache, fingerprint inclui layout; não completar V2 com frames reaproveitados de V1 ou espelho. MCP valida/relata versão, linhas, poses, orçamento e hashes; V1 continua identificável como histórico. Evitar Base64 e manter relatórios compactos.
4. Painel: revisar catálogo de fontes, digests, identidade da tarefa, fila, admissão, orçamento de tempo/RAM/disco, transporte e verificadores. Jobs V1 bloqueados não viram V2 automaticamente. Nenhum worker de criaturas na VPS antes de homologação real e reserva de recursos. Não aumentar limites da VPS por simples proporção; medir.
5. Piloto real: caranguejo de coral e uma criatura assimétrica/complexa; comparar as quatro vistas com painter antigo e lado a lado com herói no jogo. Checar cores, nitidez, escala, pivô e animações, incluindo frente/costas e leste/oeste em movimento. Capturas reais em jogo, build/CI/Playwright desktop e Android emulado; validar memória e desempenho.
6. Inventariar **todas** as folhas existentes e candidatos, regenerar 32 quadros de cada criatura (incluindo as já publicadas, piloto antigo e pendentes). Um asset por modelo/receita/job; migrar em lotes pequenos e não disparar a fila histórica em massa. Atualizar registro, carimbo e testes apenas com evidência real. Manter fallback e arte V1 até o V2 daquele asset passar revisão e ser promovido explicitamente. Arquivos e hashes antigos permanecem evidência histórica, não aprovação V2.
7. Fechar migração somente quando todo o registro de criaturas 3D estiver 8×4 V2, nenhum sprite depender de espelhamento, todos os limites finais forem conferidos nos dois repositórios e os checks estiverem verdes. Remover compatibilidade V1 em tarefa separada após inventário e confirmação de zero consumidores, não antes.

## 4. Estado e aceite

Requisito registrado; implementação V2, ADR no jogo, orçamento final, piloto, renders e integração **pendentes**. Até a migração coordenada, não iniciar novas conversões definitivas de criaturas no layout 8×3; apenas manter o sistema existente ou executar testes legados explicitamente identificados. Não promover arte V1 como nova V2. Não alterar ou publicar sprites automaticamente por este documento. A produção de criaturas V2 depende de aprovação do piloto e checks de integração. Esta mudança tem prioridade sobre habilitar o worker de render de criaturas na VPS; a prova sintética de capacidade permanece independente.

## Atualização de integração — 05/12/2026

O Terrania avançou simultaneamente: [fdcaca5](https://github.com/Softdown-prog/Terrania/commit/fdcaca5b5f9c49c500ce16ee97c6372c9382f993), [ADR 0237](https://github.com/Softdown-prog/Terrania/blob/fdcaca5b5f9c49c500ce16ee97c6372c9382f993/docs/adr/0237-direcao-oeste-de-verdade-nas-criaturas-3d.md). 28 folhas (24 Norte, 3 Centro, 1 Leste) passaram a quatro linhas; as três antigas foram preservadas e oeste acrescentado, com quantização de Yeti/Mamute para caber no limite antigo, conforme ADR. Não equivale a refazer todos os 32 quadros nem a aprovação artística. O mesmo preset/receitas V1 recebeu quatro linhas, então leitura CH exige seleção explícita de layout, não inferência por ID ou dimensões. A entrada check(recipe,sheet,2) e audit --layout-version 2 verificam 32 células e todas as vistas (side=leste, west=oeste), preservando APIs V1 padrão. O relatório V2 é diagnóstico, orçamento experimental 350000 bytes; jogo ainda aplica seu próprio limite. CI de referência usa o caranguejo real dessa revisão e confere carimbo. Não contorna o clipping/pivô conhecido do Gigante de Gelo. Falta unificar versão de receitas/estúdio e valores finais, re-render integral, cache/preflight/executor/manifesto/MCP/Painel e homologação real. Não foi alterado nenhum PNG, nem acionado bake.

### Núcleo V2 preparado (execução ainda não roteada)

Preflight, cache e render core agora recebem layout explícito (1 padrão histórico, 2 candidato); plano compartilhado exige as quatro rotações canônicas. Cache com contrato e fingerprint V2 não mistura pixels do V1; preflight exige 32 poses, relatório do render V2 distinto. O workflow de bake e manifesto de transporte ainda são V1 e não aceitam a nova revisão do kit: não submeter jobs V2 antes dessa adaptação. Testes offline não comprovam render real. Nenhuma mudança de orçamento publicado, nem alteração de arte.

### Roteamento V2 e transferência

Kit candidato fixado em fdcaca5b5f9c49c500ce16ee97c6372c9382f993; pedido CH_TERRANIA_BAKE_REQUEST_V2 distingue a revisão quatro-vistas do legado. Workflow calcula a contagem por versão, mantém chaves de cache separadas e valida o manifesto/relatórios V2 incluindo todos os 32 hashes, checkpoint e estado limpo do preflight. O orçamento continua experimental; CI offline verifica pacotes sintéticos (integridade, não render). Primeiro pedido real será um único piloto separado. Não libera worker da VPS nem substitui a arte do jogo.

### Evidência do primeiro bake integral V2 — 05/12/2026 (Brasília)

[Execução 47587235687](https://github.com/Softdown-prog/Ch_blender/actions/runs/47587235687), commit `25aaa5ce7c4b41affa9848d06d7699ad0344a0f8`: `coral-crab.full-v2.001`, Blender 5.3.0, 32 quadros renderizados e zero reaproveitados, 8 células distintas por direção, 1280×640, 196101 bytes, 64 samples, 179.909 s, pico cgroup 475648000 bytes e RSS de processo 672.59 MiB (métricas distintas). Preflight 32 poses, zero alertas visuais automáticos, manifesto de 43 arquivos validado. SHA-256 PNG `2ae82546986b4142689561cca7c90a5b7162fe0c163f1ec2ed5f99679cc6b822`. [Artefato candidato](https://github.com/Softdown-prog/Ch_blender/actions/runs/47587235687/artifacts/15960819863). Estado: `candidate-not-approved`; revisão humana/in-game, piloto assimétrico e orçamento final continuam pendentes. Não promove arte nem autoriza worker. Os trabalhos de proxies do Oeste estão isolados na branch `feat/west-creatures-v2`; não duplicar a fila enquanto houver execuções ativas.

### Revisão offline dos bytes e da folha do piloto — 05/12/2026 (Brasília)

Artefato 15960819863 do run 47587235687 efetivamente baixado e inspecionado. ZIP 4742593 bytes, SHA-256 `448308c30565218891b5a271d16b3d210339a86eeb91c6cba294e5a3605db36f`; todos os 43 registros do manifesto conferem em bytes e SHA-256. PNG RGBA 1280×640, 196101 bytes; as 32 células possuem alpha não vazio e margens internas, sem tocar bordas. Nenhum dos oito pares side_N/west_N é idêntico após flip horizontal exato (diagnóstico complementar, não prova isolada da renderização independente). Render e preflight: Status=exited, ExitCode=0, OOMKilled=false. Referência `reference/coral-crab.png` do mesmo pacote: RGBA 1280×640, 196523 bytes. Inspeção estática das duas folhas: silhueta, paleta e orientações visualmente consistentes; variação da caminhada frontal/traseira é discreta. Métrica maxWalkChange do relatório: front 0.0292, back 0.0302, side 0.0727, west 0.0737; zero flags automáticas. Estado mantido `candidate-not-approved`: revisão estática não homologa animação em movimento, comparação de escala com herói, painter original, criatura assimétrica ou desempenho em jogo. Não houve novo bake, alteração de PNG no repositório ou promoção. CI do verificador de recursos (run 47589155003, commit 049a0e513aba9664b0994fee292039a2c61d04bc) concluído com sucesso.

### Execução coordenada das pendências

Segundo piloto assimétrico `storm-serpent.full-v2.001` submetido isoladamente. Inventário e revisão do caranguejo em checkout descartável do Terrania fixado em fdcaca5: workflow `terrania-v2-review.yml` verifica o ZIP original, SHA, carimbo, contratos do jogo, build, captura com renderer e movimento real, e regressões desktop/Android emulado. Não grava no Terrania nem publica. Inventário calcula bytes comprimidos e RGBA decodificado por espécie, verifica identidade/carimbo/layout e relata células vazias ou em borda sem mascarar defeitos existentes. Orçamento definitivo permanece condicionado aos pilotos, desempenho e contrato do jogo; 250000 bytes CH legado, 256000 jogo, 350000 V2 provisório. O PR #7 do Oeste está em revisão artística; não substituir o trabalho concorrente. Homologação da VPS requer evidência real do host e autorização/rota do Painel; runner GitHub não comprova capacidade da VPS.

### Inventário confirmado e benchmark de navegador

Run 47591533183, job inventory 145898813517 aprovado: 28 folhas/receitas/registro coincidentes, 4464627 bytes PNG, 86638592 bytes RGBA teóricos (82.62 MiB), maior brutal-walrus (240326 bytes). Todos RGBA, 8×4, carimbos conferidos. Única célula com alpha em borda/vazio: ice-giant linha 2 coluna 7 (preparo leste); modelo legado, requer migração separada ao kit, não reduzir escala arbitrariamente. Teto atual do jogo 256000 por folha e 12582912 total. 28 × 350000 = 9800000 bytes; não comprova memória residente nem qualidade. `terrania-v2-budget.yml` mede carregamento/decodificação das 28 imagens reais e desenho pelo renderer em Chromium desktop e Pixel 5 emulado, comparando referência publicada e candidato caranguejo em contextos independentes. Resultados de microbenchmark não são FPS real do aparelho nem RSS do jogo. Sem alteração no Terrania ou VPS.
