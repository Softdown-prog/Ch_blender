# Oeste do Terrania — candidatos V2

Pedido do dono: converter **todas as quatro espécies do catálogo oeste** e integrar
as folhas ao jogo após os contratos e a revisão visual. Fonte: Terrania
`fdcaca5b5f9c49c500ce16ee97c6372c9382f993`.

| Espécie | Largura lateral procedural medida (unidades do jogo) |
|---|---:|
| basalt-golem | 77,5 |
| cliff-draconid | 76,0 |
| summit-griffin | 86,3 |
| magma-salamander | 84,0 |

Cada modelo e receita está em seu próprio `handoffs/<espécie>/`. As paletas vieram
dos painters equivalentes em `src/render/creatures/west/`; cores sRGB foram
convertidas para RGB linear. Não houve mudança no estúdio nem no gameplay.

`candidate_v2.py` complementa o executor canônico V2 com o portão das prévias,
separado da fila V1 histórica. Usa o
kit/preset/empacotador reais do checkout canônico fixado. Antes de renderizar,
mede a geometria avaliada das **32 poses**, incluindo oeste a -90 graus.
Não reutiliza cache V1. A prévia mostra frente/costas/leste/oeste com 16 amostras;
o final usa 64 amostras e resolução de três vezes a célula. Cada quadro final
registra rotação, fase, preparo e hash. O teto é 250000 bytes do estúdio (mais
restritivo que os 256000 bytes do jogo),
sem redução automática de cores ou da qualidade. A auditoria V2 continua candidata.

O estágio final exige `--proxy <pasta>` e `--approval <arquivo>` com `assetId`,
`proxyReviewed: true`, `approvedProxySha256`, `sourceFingerprint` e `reviewer`.
Só preencher após o dono revisar a prévia correspondente; mudança de modelo,
receita, kit ou executor invalida a revisão. `status: pass` não aprova arte.

Depois da revisão: render final, conferir hashes/pixels/escala, copiar modelo,
receita e PNG ao Terrania, carimbar a receita, registrar o sprite V2 e acionar
o mesmo painter do jogo. Comparar com herói em desktop e Android, testar
caminhada e respawn e executar todos os checks do Terrania. A promoção e o merge
continuam sujeitos ao aceite; nenhum workflow publica automaticamente no jogo.
