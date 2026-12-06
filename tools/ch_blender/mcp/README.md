# CH Blender MCP V1 — local, somente leitura

Servidor MCP real via SDK oficial Python (linha 1.x mantida, versão 1.30.0 fixada para esta fatia; v2 requer homologação separada). Usa stdio, sem porta HTTP, sem autenticação remota, sem render ou submissão de jobs. O host deve executar uma cópia confiável do repositório, com usuário sem privilégios. Não é sandbox contra código alterado no checkout.

## Instalação em ambiente isolado

Python 3.12 recomendado, a partir da raiz do checkout:

```sh
python -m venv .venv-ch-mcp
.venv-ch-mcp/bin/python -m pip install -r tools/ch_blender/mcp/requirements.txt
.venv-ch-mcp/bin/python tools/ch_blender/mcp/server.py
```

No Windows use `.venv-ch-mcp\\Scripts\\python.exe`. O último comando aguarda mensagens MCP em stdin; não é CLI interativa. Use um cliente MCP que suporte subprocesso stdio. Exemplo genérico de configuração (substitua os dois caminhos absolutos):

```json
{"mcpServers":{"ch-blender":{"command":"/absolute/path/Ch_blender/.venv-ch-mcp/bin/python","args":["/absolute/path/Ch_blender/tools/ch_blender/mcp/server.py"]}}}
```

Não instalar automaticamente, não registrar tokens, não expor em rede. Configuração de cada cliente varia; ChatGPT conectado via GitHub não ganha acesso a esse servidor automaticamente. Dependências diretas fixadas; dependências transitivas ainda não travadas por hash.

## Ferramentas

| Nome | Entrada | Retorno |
|---|---|---|
| ch_capabilities | profile opcional | catálogo compacto |
| ch_list_materials | kind opcional | IDs e estados |
| ch_describe_material | material_id | referência e propriedades |
| ch_linearize_color | hex_srgb | RGB linear |
| ch_validate_recipe | asset_id | contrato e SHA da receita atual |
| ch_validate_bake_request | job_id | plano existente, sem executar |
| ch_audit_sprite | job_id, expected_sha256 | diagnóstico visual compacto |

Para a auditoria, o operador importa manualmente o PNG do artefato para `out/ch_blender_mcp/<job-id>/<asset>.png` e fornece SHA-256 confiável. O job precisa existir no checkout. A ferramenta valida dimensões, tamanho e hash, usa a receita atual, não extrai ZIP, não baixa arquivos, não grava relatórios, não confere autenticidade ou compatibilidade histórica e não promove o sprite. A versão vem exclusivamente do pedido validado: V1 (8×3, 24 quadros, 250000 bytes) ou V2 candidato (8×4, 32 quadros, 350000 bytes provisórios). O retorno identifica o contrato do pedido e, na auditoria, layoutVersion, rows, poses, bytes, maxBytes e budgetStatus. Uma folha V1 sob pedido V2 é rejeitada; oeste aparece no diagnóstico V2. [Migração V2](../../../docs/TERRANIA_SPRITES_V2.md): o orçamento candidato não é autorização para publicar. Respostas textuais JSON em uma linha, até 4096 bytes, sem duplicação em structuredContent, sem Base64. Erros de entrada viram erros de ferramenta MCP. Métodos novos não substituem CLI nem workflows. Os testes usam cliente e servidor reais via stdio, incluindo PNG sintético, não render Blender.

## Fora do escopo

Servidor remoto/autenticação, fila de execução, publicação, leitura arbitrária de arquivos, MCP de administração da VPS, catálogo City Horizon e migração SDK v2. Para habilitar execução no futuro, criar broker específico de jobs, limites de recursos, idempotência, autorização e auditoria. Nenhum endpoint de shell.
