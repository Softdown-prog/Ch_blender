# CH Blender

Ferramenta de produção de assets pré-renderizados para jogos, com contratos versionados e execução automatizada.

Para agentes e operadores, comece em [AGENTS.md](AGENTS.md). Descoberta rápida (Python, sem Blender):

```sh
python tools/ch_blender/ch_blender_cli.py capabilities
python tools/ch_blender/ch_blender_cli.py capabilities --profile city-horizon
python tools/ch_blender/ch_blender_cli.py capabilities --profile terrania
```

O catálogo distingue pipelines reais e experimentais. O comando não executa jobs nem verifica a saúde do host. Consulte [plano de evolução](docs/AGENT_INTERFACE_ROADMAP.md) para pendências.

Interface MCP local opcional: [configuração e ferramentas](tools/ch_blender/mcp/README.md).
