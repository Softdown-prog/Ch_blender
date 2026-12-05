# CH Blender — entrada para agentes

Comece aqui, independentemente do modelo de IA. Não leia todos os jobs ou todos os documentos para uma tarefa pequena.

1. Execute `python tools/ch_blender/ch_blender_cli.py capabilities` (sem Blender); se só tiver acesso GitHub, leia `tools/ch_blender/agent_profiles.json`.
2. Selecione explicitamente o perfil com `capabilities --profile <id>`. Leia apenas o guia e o contrato daquele perfil e os arquivos do asset solicitado.
3. City Horizon: Blender 4.2.3, instruções em `tools/ch_blender/AGENTS.md`. Terrania canônico: bpy 5.3.0, kit do jogo e workflows específicos. `terrania_actor` é experimental, não gera sprites do jogo.
4. Preserve câmera, iluminação, paleta, formato e aprovação de cada projeto. Não invente aprovação, resultados, nem mude estúdio para corrigir um asset.
5. Consulte estado/artefatos pelo ID da execução; leia logs apenas se necessário e filtre o relatório. Não traga PNG em Base64 para o contexto.
6. Trabalhe em microtarefas e respeite a autorização de branch/deploy, sem sobrescrever mudanças de outros agentes. Não agrupe assets nem execute a fila histórica toda por engano.

A descoberta declara capacidades do checkout, não saúde do runner nem disponibilidade da VPS. O manifesto antigo permanece compatível. Não instale ou publique automaticamente.

MCP local opcional e somente leitura: [guia](tools/ch_blender/mcp/README.md). Use os sete comandos especializados quando o cliente estiver configurado; caso contrário, CLI/GitHub continuam válidos. Não habilite HTTP nem execução remota a partir desta V1.
