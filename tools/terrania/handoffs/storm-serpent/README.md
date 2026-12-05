# Serpente da Tempestade — candidata

Modelo separado do caranguejo, com espira contínua e crista de cristais. Usa kit/estúdio do Terrania fixado em b14bdcdd94a40a6081cc00de6802f7dfd9397ea0, mesma imagem GHCR e limites de 2 vCPU/1536 MiB. 24 quadros em 64 amostras e folha 8×3. Workflow derivado do bake do caranguejo; manter contratos equivalentes (unificar adaptadores de bake numa fatia posterior). Artefato e bytes verificados para handoff; sem promoção automática ao jogo. Escala candidata e revisão no renderer/jogo pendentes.


O run 47545669786 produziu os 24 quadros (241469 bytes); integração ao jogo pendente. Novas execuções pelo [executor compartilhado](../../BAKE.md), não pelo workflow histórico.

Requisito novo: [migração V2](../../../../docs/TERRANIA_SPRITES_V2.md), 8×4, 32 quadros e oeste independente. O candidato 8×3 é histórico e deve ser regenerado após homologação. Nenhum bake acionado.
