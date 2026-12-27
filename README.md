# CH Blender

> **Autoria e utilização:** criação e desenvolvimento original por Softdown. O uso de material protegido que dependa de autorização da Softdown exige crédito ao criador; a exploração comercial que dependa dessa autorização requer acordo prévio por escrito, com participação nos lucros ou remuneração expressamente acordada. Consulte a [política de atribuição e uso comercial](docs/ATTRIBUTION_AND_COMMERCIAL_USE.md). As licenças existentes, os direitos de terceiros e as exceções legais permanecem respeitados.

Ferramenta de produção de assets pré-renderizados para jogos, com contratos versionados e execução automatizada.

Para agentes e operadores, comece em [AGENTS.md](AGENTS.md). Descoberta rápida (Python, sem Blender):

```sh
python tools/ch_blender/ch_blender_cli.py capabilities
python tools/ch_blender/ch_blender_cli.py capabilities --profile city-horizon
python tools/ch_blender/ch_blender_cli.py capabilities --profile terrania
```

O catálogo distingue pipelines reais e experimentais. O comando não executa jobs nem verifica a saúde do host. Consulte [plano de evolução](docs/AGENT_INTERFACE_ROADMAP.md) para pendências.

Interface MCP local opcional: [configuração e ferramentas](tools/ch_blender/mcp/README.md).

Terrania — requisito de quatro direções reais: [migração de sprites V2](docs/TERRANIA_SPRITES_V2.md). O pipeline ainda gera V1; nenhuma conversão definitiva nova no formato espelhado.

## Pesquisa comparativa documentada

- [Auditoria modular de CH Blender e GPT-Ada](docs/PESQUISA_GPT_ADA_MODULOS.md) — código e histórico fixados por revisão, capacidades públicas e limites da comparação.
- [Inventário rastreável por arquivo](docs/PESQUISA_GPT_ADA_INVENTARIO.csv).

## Contato para licenciamento

Para consultas sobre licenciamento de materiais de titularidade da Softdown, escreva para **softloady@gmail.com**. As licenças e permissões existentes permanecem inalteradas.
