# CH Blender — entrada para agentes

**Autoria e uso externo:** consulte a [política de atribuição, autorização e participação comercial](docs/ATTRIBUTION_AND_COMMERCIAL_USE.md). Preserve créditos e licenças de terceiros; não conceda autorização comercial em nome do proprietário nem modifique os termos de licenciamento existentes.

Comece aqui, independentemente do modelo de IA. Não leia todos os jobs ou todos os documentos para uma tarefa pequena.

1. Execute `python tools/ch_blender/ch_blender_cli.py capabilities` (sem Blender); se só tiver acesso GitHub, leia `tools/ch_blender/agent_profiles.json`.
2. Selecione explicitamente o perfil com `capabilities --profile <id>`. Leia apenas o guia e o contrato daquele perfil e os arquivos do asset solicitado.
3. City Horizon: Blender 4.2.3, instruções em `tools/ch_blender/AGENTS.md`. Terrania canônico: bpy 5.3.0, kit do jogo e workflows específicos. `terrania_actor` é experimental, não gera sprites do jogo.
4. **Terrania:** requisito obrigatório de evolução para quatro direções reais (8×4, 32 quadros; oeste sem espelhamento). Leia [migração V2](docs/TERRANIA_SPRITES_V2.md) antes de criar ou alterar sprites. O executor V2 aceita pedidos candidatos explícitos; homologar piloto antes de produção. Não iniciar novas conversões definitivas V1 nem promover V2 sem homologação. Rever orçamento de bytes e dimensões, migrar todas as criaturas, não disparar bakes históricos.
5. Preserve câmera, iluminação, paleta, formato e aprovação de cada projeto. Não invente aprovação, resultados, nem mude estúdio para corrigir um asset.
6. Consulte estado/artefatos pelo ID da execução; leia logs apenas se necessário e filtre o relatório. Não traga PNG em Base64 para o contexto.
7. Trabalhe em microtarefas e respeite a autorização de branch/deploy, sem sobrescrever mudanças de outros agentes. Não agrupe assets nem execute a fila histórica toda por engano.

A descoberta declara capacidades do checkout, não saúde do runner nem disponibilidade da VPS. O manifesto antigo permanece compatível. Não instale ou publique automaticamente.

MCP local opcional e somente leitura: [guia](tools/ch_blender/mcp/README.md). Use os sete comandos especializados quando o cliente estiver configurado; caso contrário, CLI/GitHub continuam válidos. Não habilite HTTP nem execução remota a partir desta V1.
