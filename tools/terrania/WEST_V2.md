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

## Revisão de cor e acabamento pedida pelo dono

O dono aceitou a base e pediu mais cor e detalhe. A revisão 2 preserva escala,
poses, pivô, câmera e luz, e exige novas prévias antes do final:

- Golem: basalto azul-acinzentado mais escuro, falhas profundas, veios minerais,
  musgo em pequenas manchas e olhos âmbar com cavidade visível.
- Draconato: escamas azuladas sobrepostas, placas ventrais quentes, chifres de
  osso, olhos com pupila e membranas de brasa com pregas e regiões de cor.
- Grifo: corpo azul-ardósia, penas marfim e primárias escuras em duas camadas,
  pontas afiladas e nervuras reais; olhos e bico dourados ganham contraste.
- Salamandra: crosta escura e fosca, placas irregulares, fissuras ramificadas
  laranja/douradas e detalhes nos olhos, focinho e mandíbula.

As mudanças estão nos materiais e na geometria de cada receita/modelo. O
estúdio continua canônico; os scripts também podem importar o kit quando
copiados para `scripts/sprites3d/west/` no jogo. O aceite da base não é carimbo
de aprovação dos novos hashes.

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

## Seleção após rebase

O workflow final busca o SHA anterior exato quando o checkout não o contém
(caso observado no run `47601964818` depois do rebase). Se não conseguir obtê-lo,
falha sem trocar a base por `main` ou repetir a fila. O seletor lê somente
aprovações adicionadas no diff do push; alteração de documento/workflow ou de
aprovação existente produz `[]` e pula o render. Isso não aprova nem revalida
uma folha; o gate de hashes do estágio final permanece obrigatório.
Seis regressões cobrem seleção nova, histórico, edição, commit ausente,
aprovação inválida e duplicação. A falha original é preservada no histórico.
