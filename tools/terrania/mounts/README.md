# Montarias candidatas do Terrania

Pedido do dono em 2026-12-06: pré-renderizar as dez montarias, com o Cavalo de
Batalha como piloto de encaixe do cavaleiro. Mesmo perfil `terrania`, Blender
5.3.0, kit/luz/câmera do jogo; não usar `terrania_actor` experimental.

Este formato é **13×8** (104 poses), separado do 8×4 dos monstros: repouso
próprio, doze fases de passada e oito direções reais sem flip. A referência é
`src/render/creatures/shared/anatomy/gait.ts` do jogo. O herói continua procedural.
O plano e as medidas do painter são lidos de um commit fixado do Terrania.

`proxy.py` valida as 104 poses avaliadas, os comprimentos dos ossos depois da
escala e os soquetes da sela, antes de renderizar oito repousos e quatro fases
laterais a 16 amostras. Só aceita `warhorse`: as demais aguardam o método e a
aprovação do piloto. É prévia, não é folha final ou autorização de publicação.

```sh
python tools/terrania/mounts/proxy.py --canonical-root <kit-fdcaca5> --game-root <contrato-do-jogo> --game-commit <sha-do-jogo> --asset warhorse --output <pasta-nova>
python -m unittest discover -s tools/terrania/mounts -p 'test_*.py'
```

Receita e modelo individuais em `handoffs/warhorse/`, derivados de quadrúpede
existente. O IK resolve em coordenadas já calibradas; anterior e jarrete dobram
em sentidos opostos, sem esticar ossos. A aparência, o assento, as rédeas,
estribos, oclusão e transições andando/parando precisam de inspeção humana e
comparação com `renderHero`. Não interpretar o preflight verde como aceite.

`report.json` liga hashes da prévia, frames, kit, receita, modelo, executor,
plano, referência do jogo, geometria e soquetes. `proxy.png` tem oito repousos;
`walk-proxy.png` é amostra da passada. O final de 64 amostras e o orçamento de
admissão serão tratados depois do aceite. Sem cache histórico, fila em lote,
VPS, deploy, merge ou promoção automática ao jogo.
