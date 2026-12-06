# Evolução da interface de agentes — plano incremental

Auditoria de 2026-12-05, base 92a61eca6e5b54ebf19483501bf4f02863af755a. 838 arquivos, 366 jobs no mesmo diretório; catálogo e instruções centradas no City Horizon antes desta entrega. A serpente foi renderizada em 24 quadros; o log de 377407 caracteres contém 321960 caracteres de PNG Base64. Não é medida de tokens faturados.

| Prioridade | Entrega | Estado |
|---|---|---|
| P0 | **Terrania V2: 4 direções reais, 8×4, sem espelhamento; migrar todos os sprites e revisar orçamentos** | Terrania fdcaca5 integrou 28 folhas 8×4; leitura/auditoria CH V2 aprovada (47584859276); núcleo V2 aprovado (47585673528); roteamento/manifesto V2 preparados, piloto pendente — [plano](TERRANIA_SPRITES_V2.md) |
| P0 | Catálogo por projeto, descoberta compacta, instruções corretas | Concluída — CI 47546910235 aprovado |
| P0 | Executor Terrania canônico compartilhado, um caminho de modelo, testes de roteamento | Validado — CI 47548266707 aprovado |
| P0 | Relatório compacto, códigos de erro, artefatos sem binário no contexto | Validado em execução real — CI 47550380495 |
| P1 | Cache por inputs/digest e retomada por quadro, sem reutilizar aprovação inválida | Render e armazenamento aprovados; recuperação entre execuções pendente |
| P1 | Biblioteca de materiais por perfil, calibração AgX, referências reais | Catálogo e calibração Terrania aprovados — CI 47551031155 |
| P1 | Preflight das poses, qualidade de movimento, escala, revisão de cores | Preflight e auditoria real aprovados — CI 47553184378 |
| P1 | Reorganização dos jobs históricos e descoberta recursiva sem disparar renders | Concluída — CI 47553496304; planner 47553496366 selecionou zero |
| P2 | MCP restrito de consulta/validação | CI de protocolo 47554806029 aprovado (V1); adaptar ao V2 |
| P2 | Admissão e execução one-shot no Painel; homologação de versão | Pendente |

## Contrato da descoberta
`CH_AGENT_CAPABILITIES_V1`: JSON compacto em uma linha, código de saída 0 para sucesso, 11 para catálogo/perfil inválido. Sem Blender, rede ou alterações em arquivos. Sem perfil, lista mínima; com perfil, caminhos e limites daquele pipeline. Catálogo versionado `CH_AGENT_PROFILE_CATALOG_V1`, apontado pelo manifesto anterior. Não substitui o manifesto de render, o kit do jogo ou o doctor. Não consulta status real de jobs, não executa nem promove assets. Os comandos legados mantêm formato.

## Critérios da próxima fatia
Unificar apenas o bake canônico de Terrania (caranguejo e serpente) por um entrypoint validado, manter o modelo e receita por espécie. Testar resolução de modelo/receita e perfil antes de baixar a imagem. Preservar os hashes e a revisão do que já foi renderizado; não disparar render histórico em massa. Nenhuma alteração artística global.

## Regression discovered by the first CI

Run 47546704139: all six discovery tests passed. The existing queue test failed on 15 historical jobs with absent authoring scripts, confirmed absent at the audited base commit and unchanged in the discovery commit. The 15 jobs are preserved byte-for-byte under retired_jobs with reasons. Validator unchanged; active queue revalidation required. No render requested. Full recursive reorganization remains pending.

## Executor compartilhado

Um pedido explícito por job, [guia](../tools/terrania/BAKE.md). Substitui os dois workflows completos de espécie e seus runners duplicados. A prévia antiga do caranguejo permanece independente. Nenhuma mudança de modelo, estúdio, imagem ou aprovação. Sem render histórico automático; CI de roteamento separado. Relatório resumido em logs, detalhado em artefato, sem Base64 na execução genérica; recuperação/transferência de binários e códigos de erro completos continuam pendentes.

## Evidência de regressão e transporte

Run 47548266707: 24 quadros, 130.84 s, 659.7 MiB RSS, PNG 147547 bytes, SHA256 24d8c5a5015ff4e984bb947aa730ea95ea09fe4045765854ac0e79c7036b4794. Artefato 15944945457. A folha antiga publicada tem SHA diferente e 169034 bytes; equivalência binária NÃO demonstrada. Não promover nem substituir o arquivo no jogo sem nova revisão. O novo verificador de transporte compara hashes de todos os 24 quadros e da folha, registra manifesto de 31 arquivos, e o resumo final inclui o ID e URL do artefato somente após upload aprovado. Não verifica qualidade artística nem substitui o validador estrutural. O resumo de falha identifica a primeira etapa que não passou; OOM e timeout (124) quando o estado do container prova a causa. Execução interrompida antes da etapa final pode não produzir resumo. Transferência permanece por download de artefato, sem publicação automática em outro repo. City Horizon não foi alterado.

## Checkpoints de render

Cache por fingerprint estrito de inputs e ambiente CPU, checkpoints atômicos por quadro, restauração com hash e validação PNG, workflow sem disparar renders históricos. O loop preserva a ordem do kit oficial e atualiza todas as poses, pulando apenas render de pixels válidos. Resultados permanecem candidatos; cache parcial depende de salvamento no CI. Testes de PNG sintético não provam equivalência artística. Validação em render real e hit de cache ainda pendentes.

## Biblioteca de materiais

18 referências com fonte exata em receitas do jogo e do candidato serpente. Uma entrada JSON por material, índice leve, consulta por tipo/ID e conversão sRGB → RGB linear explícita. Não confundir conversão de encoding com a resposta AgX sob luz. Nenhuma receita existente alterada. Calibração de aparência no estúdio, revisão visual e catálogo City Horizon ainda pendentes.

## Evidência real do checkpoint

Run 47550380495: 24 renderizados, 0 recuperados, 77.943 s, 549.02 MiB RSS, 169034 bytes, SHA256 542c4ce5236984278879c1d4e467ccb02ddd2462a5cfbf34d2c34f8464c4e27e (idêntico à folha original publicada). Cache completo salvo com fingerprint cfc4b8836771081403cd3981f01c94e0c4d9884638a7260103603592bc1bea1a. Relatório compacto OK e artefato 15945601275. Esta execução não demonstra recuperação nem determinismo universal. Novo pedido de validação de cache com entradas iguais; CPU diferente pode causar miss. Não promove asset.

## Calibração AgX V1

18 esferas de geometria idêntica, kit fixado b14bdcd, bpy 5.3.0, CPU 2 threads, 240², 32 samples. Medição de RGB codificado nos pixels com alfa >=250 (mediana por canal e quantis de luminância codificada); não é transformação inversa de AgX. Folha comparativa e PNGs individuais, relatório com SHA256 e proveniência. Sem alterações no estúdio/receitas nem promoção. CI de extração e execução real pendentes. Calibração de materiais muito translúcidos pode exigir outra métrica; V1 rejeita amostras com poucos pixels opacos. City Horizon separado.

## Auditoria visual V1

Calibração real: run 47551031155, 18/18, 20.442 s, 460.46 MiB RSS, artefato 15945692644. Segunda tentativa de cache 47550778478 passou com fingerprint diferente, 0 recuperados; sem prova de hit entre hosts. Auditoria visual lê PNG e receita, mede silhueta alfa >=128 em unidades do jogo, deslocamento relativo ao pivô, contraste de luma codificada, transições de caminhada e preparo com RGB premultiplicado. Limiares iniciais 1.5% e 25 níveis de luma são avisos de revisão, não portões artísticos universais. Workflow de avaliação usa dois artefatos reais existentes, sem novo render. Comparação com painter antigo, preflight geométrico e incorporação ao bake permanecem pendentes.

## Preflight geométrico V1

CI anterior 47551864537 verde; auditoria real 47551864404 aprovada. Caranguejo 80/80/47.33 unidades de largura; serpente 61.33/61.33/67.33; nenhum aviso heurístico, revisão artística ainda necessária. Novo executor avalia os vértices de meshes/curvas das 24 poses, usando câmera ortográfica e margem de 2px na resolução de render, em container separado antes de Cycles. Rejeita geometria vazia/não finita, clipping, instâncias não suportadas e divergências de modificadores. Limites não garantem equivalência de visibilidade de materiais, deslocamento de shader, efeitos ou qualidade artística. Relatórios geométrico e visual pós-render integram evidência de pacote com hashes. Validação de pixels continua obrigatória. Mudança no executor invalida cache anterior por fingerprint, sem afrouxar proteção. CI unitário e render real pendentes.

## Regressão de preflight

Run 47552670687 bloqueou antes do Cycles por instância avaliada na primeira pose. Correção: projetar cada instância em sua matriz world própria, incluindo suas bordas na mesma validação; não desabilitar a margem. Nova execução real requisitada. O cache continua estrito.

## Organização de jobs V1

351 jobs ativos movidos sem modificar blobs, por categoria do nome. Maior categoria coaster: 109 jobs. Descoberta recursiva na CLI, pool e testes. Planner Linux usa Git trees para distinguir conteúdo novo/editado de realocação byte-idêntica; Windows não é solicitado se seleção vazia. Caminhos flat legados resolvidos pela CLI/pool para nome único. Histórico retired_jobs e jobs_ground intactos. Testes com repositório Git temporário e inventário real. Sem execução de fila histórica. Teste Windows real ainda depende do runner.

## MCP V1

Servidor local stdio com SDK oficial mcp 1.30.0, sete ferramentas de consulta/validação. Reutiliza catálogo, biblioteca, contratos e auditoria existentes. Sem escrita, shell, render, rede ou deploy. Limite de 4096 bytes por resposta, PNG local com SHA esperado e receita atual; não confundir medição com aprovação ou proveniência histórica. Teste real de protocolo com cliente SDK e PNG sintético. Instalação/configuração por cliente ainda necessária; dependências transitivas sem lock por hash. Sem alteração da VPS ou dos jogos.

## Prioridade atual — quatro vistas reais

Decisão do dono: parar novas conversões definitivas no formato espelhado, coordenar Terrania e CH Blender para V2 e atualizar o catálogo/fila do Painel antes de liberar renderização remota de criaturas. [Contrato de migração](TERRANIA_SPRITES_V2.md). A fila/instalador do Painel continuam independentes e a prova sintética ainda depende de homologação da VPS. Documentação apenas; sem novos jobs nem alterações de pixels.

## Núcleo V2 — plano compartilhado e cache separado

V2 exige quatro rotações do kit (front 0°, back 180°, side +90°, west -90°) e 32 poses com ordem canônica. Preflight e renderer usam o mesmo plano puro. Cache V2 usa contrato/fingerprint próprio e 32 nomes; recusa checkpoints V1 mesmo com fingerprint igual, não reaproveita os 24 quadros antigos. CLI explícita --layout-version 2; padrão V1 preservado. Núcleo produz relatórios V2 separados, verifica versão/asset/resolução/poses do preflight e usa auditoria V2. CI unitário com PNGs sintéticos; nenhum bake novo. Ainda falta autorizar kit V2 no roteador, atualizar verificador de transporte, workflow/cache keys e MCP, e medir render real antes de liberar produção. Não alteramos a imagem Docker ou VPS.
