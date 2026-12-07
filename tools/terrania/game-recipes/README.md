# Receitas 3D do jogo Terrania (cópia de referência)

Cópia das receitas que o repositório do jogo (`Softdown-prog/Terrania`, pasta `scripts/sprites3d/`) guarda para cada sprite pré-renderizado, para o CH Blender ter o histórico de como cada peça foi feita (estúdio, caixa, escala, resolução, amostras, paleta, hashes das folhas).

- `creatures/<espécie>.recipe.json` (43): contrato `TERRANIA_CREATURE_RECIPE_V1` — monstros do Centro, Norte e Pântano do Sul.
- `npcs/npc.recipe.json` e `npcs/roster.json`: os 33 moradores, um modelo paramétrico (`scripts/sprites3d/npc.py`) com as cores e o visual de cada um no roster (ADR 0256 do jogo).

Origem: Terrania `main` em `d2c86b1` (2026-12-07). O jogo é a fonte da verdade: se a receita mudar lá, atualize aqui por cópia.

## O que esta pasta NÃO é
- Não é uma fila de bake: não segue o contrato `CH_TERRANIA_BAKE_REQUEST_V1` nem o formato de `tools/terrania/handoffs/<asset>/` (que exige o modelo `.py` junto). Os scripts de modelo (`wild_boar.py`, `npc.py`...) continuam só no repositório do jogo.
- Não prova que o CH Blender renderiza essas peças: todas foram renderizadas localmente com Blender 5.3 (bpy), e o pino do CH é Blender 4.2.3. Os bytes das folhas não repetem entre máquinas.
- Os ícones 3D de itens (loot e inventário) não têm arquivo de receita; ficam em `scripts/sprites3d/loot_icons.py`, `item_icons.py` e `items/palettes.json` do jogo.
