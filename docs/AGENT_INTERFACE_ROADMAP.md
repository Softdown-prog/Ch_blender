# Evolução da interface de agentes — plano incremental

Auditoria de 2026-12-05, base 92a61eca6e5b54ebf19483501bf4f02863af755a. 838 arquivos, 366 jobs no mesmo diretório; catálogo e instruções centradas no City Horizon antes desta entrega. A serpente foi renderizada em 24 quadros; o log de 377407 caracteres contém 321960 caracteres de PNG Base64. Não é medida de tokens faturados.

| Prioridade | Entrega | Estado |
|---|---|---|
| P0 | Catálogo por projeto, descoberta compacta, instruções corretas | Concluída — CI 47546910235 aprovado |
| P0 | Executor Terrania canônico compartilhado, um caminho de modelo, testes de roteamento | Implementado; validação real pendente |
| P0 | Relatório compacto, códigos de erro, artefatos sem binário no contexto | Pendente |
| P1 | Cache por inputs/digest e retomada por quadro, sem reutilizar aprovação inválida | Pendente |
| P1 | Biblioteca de materiais por perfil, calibração AgX, referências reais | Pendente |
| P1 | Preflight das poses, qualidade de movimento, escala, revisão de cores | Pendente |
| P1 | Reorganização dos jobs históricos e descoberta recursiva sem disparar renders | Pendente |
| P2 | Admissão e execução one-shot no Painel; homologação de versão; MCP restrito | Pendente |

## Contrato da descoberta
`CH_AGENT_CAPABILITIES_V1`: JSON compacto em uma linha, código de saída 0 para sucesso, 11 para catálogo/perfil inválido. Sem Blender, rede ou alterações em arquivos. Sem perfil, lista mínima; com perfil, caminhos e limites daquele pipeline. Catálogo versionado `CH_AGENT_PROFILE_CATALOG_V1`, apontado pelo manifesto anterior. Não substitui o manifesto de render, o kit do jogo ou o doctor. Não consulta status real de jobs, não executa nem promove assets. Os comandos legados mantêm formato.

## Critérios da próxima fatia
Unificar apenas o bake canônico de Terrania (caranguejo e serpente) por um entrypoint validado, manter o modelo e receita por espécie. Testar resolução de modelo/receita e perfil antes de baixar a imagem. Preservar os hashes e a revisão do que já foi renderizado; não disparar render histórico em massa. Nenhuma alteração artística global.

## Regression discovered by the first CI

Run 47546704139: all six discovery tests passed. The existing queue test failed on 15 historical jobs with absent authoring scripts, confirmed absent at the audited base commit and unchanged in the discovery commit. The 15 jobs are preserved byte-for-byte under retired_jobs with reasons. Validator unchanged; active queue revalidation required. No render requested. Full recursive reorganization remains pending.

## Executor compartilhado

Um pedido explícito por job, [guia](../tools/terrania/BAKE.md). Substitui os dois workflows completos de espécie e seus runners duplicados. A prévia antiga do caranguejo permanece independente. Nenhuma mudança de modelo, estúdio, imagem ou aprovação. Sem render histórico automático; CI de roteamento separado. Relatório resumido em logs, detalhado em artefato, sem Base64 na execução genérica; recuperação/transferência de binários e códigos de erro completos continuam pendentes.
