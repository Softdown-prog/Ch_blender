# Materiais canônicos do Terrania

Um JSON por material. O índice permite descobrir pelo tipo. Fonte e revisão em cada entrada. As especificações são copiadas sem modificações de receitas existentes. Não são novos materiais aprovados. O kit canônico continua autoridade, inclusive nomes de campos. As cores são RGB linear. HEX de entrada convertido para linear não é o resultado de AgX, que depende de geometria, luz, emissão, exposição e contraste. Próxima fatia: renderizar amostras controladas e medir pixels reais, sem correção automática global. City Horizon tem contrato distinto.

## Calibração medida V1

Workflow `.github/workflows/terrania-material-calibration.yml` com pedido explícito. As 18 esferas são renderizadas sob o estúdio canônico fixado, sem corrigir cores automaticamente. Relatório `calibration.json`, PNGs originais e `comparison.png` no artefato. Quantis 10/50/90 selecionam pixels reais ordenados por luminância codificada; mediana RGB resume amostra opaca. Não inferir a cor exata em outro modelo, distância, material ou exposição. O catálogo permanece inalterado.

## Paleta viva opcional — candidatos, não publicação

O usuário solicitou mais vivacidade nas cores do CH Blender. Para o perfil **Terrania**, `tools/terrania/palette_vivid.py` gera uma **cópia candidata** da receita, sem mudar o `kit.py`, o estúdio AgX, as luzes, a cena aprovada, os bakes anteriores, a fila ou o projeto City Horizon. O modo padrão do pipeline **continua exatamente igual**.

A ferramenta atua apenas nos papéis de material **explicitamente selecionados** (ex.: copa verde, flores, tecido). Converte RGB linear para sRGB, aumenta moderadamente cromaticidade sem mudar o matiz, aplica um leve ganho de luminosidade com margem para não estourar o branco e converte de volta para RGB linear. Preto, quase cinza e cores emissivas ficam preservados; rugosidade, metal, bump, glow, anatomia e geometria não são alterados. A opção `vivo-natural` é mais contida; `vivo-fantasia` amplia o ganho. `--intensity` vai de 0 (sem mudanças) a 1.

Exemplo isolado, sem renderizar nem substituir arquivos existentes:

```bash
mkdir -p out/palette-review
python3 tools/terrania/palette_vivid.py \
  --input tools/terrania/game-recipes/creatures/coral-crab.recipe.json \
  --output out/palette-review/coral-crab-vivo.recipe.json \
  --report out/palette-review/coral-crab-comparacao.json \
  --roles shell,coral --profile vivo-natural --intensity 0.75
```

O relatório lista `beforeSRGB` e `afterSRGB`, que são **cores de entrada, não pixels do render final AgX**. A cópia mantém o esquema original e pode servir de insumo para **um novo render candidato** no fluxo normal, após o agente responsável conferir receita e fontes do jogo. O bake exige novo preflight, revisão visual lado a lado com a versão original, quatro direções quando for personagem e aceite antes de promoção. Nenhuma mudança é feita automaticamente na VPS, no Terrania ou na main.

Para testar sem Blender: `python3 -m unittest discover -s tools/terrania -p 'test_palette_vivid.py' -v`. Não retroagir sobre as 18 amostras históricas da calibração.
