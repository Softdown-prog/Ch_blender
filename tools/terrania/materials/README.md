# Materiais canônicos do Terrania

Um JSON por material. O índice permite descobrir pelo tipo. Fonte e revisão em cada entrada. As especificações são copiadas sem modificações de receitas existentes. Não são novos materiais aprovados. O kit canônico continua autoridade, inclusive nomes de campos. As cores são RGB linear. HEX de entrada convertido para linear não é o resultado de AgX, que depende de geometria, luz, emissão, exposição e contraste. Próxima fatia: renderizar amostras controladas e medir pixels reais, sem correção automática global. City Horizon tem contrato distinto.

## Calibração medida V1

Workflow `.github/workflows/terrania-material-calibration.yml` com pedido explícito. As 18 esferas são renderizadas sob o estúdio canônico fixado, sem corrigir cores automaticamente. Relatório `calibration.json`, PNGs originais e `comparison.png` no artefato. Quantis 10/50/90 selecionam pixels reais ordenados por luminância codificada; mediana RGB resume amostra opaca. Não inferir a cor exata em outro modelo, distância, material ou exposição. O catálogo permanece inalterado.
