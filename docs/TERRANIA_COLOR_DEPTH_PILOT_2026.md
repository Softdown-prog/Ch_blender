# Piloto — fidelidade de cor nos sprites do Terrania (07/12/2026)

**Escopo:** comparação real de 3 folhas originais do CH Blender. Sem alteração de sprite publicado, estúdio, render, orçamento, deploy, VPS ou configuração do Terrania. **Não equivale à homologação para produção.**

## Origem verificável

| Asset | Run do CH Blender | Artefato | Original SHA-256 |
| --- | ---: | ---: | --- |
| coral-crab | [47587235687](https://github.com/Softdown-prog/Ch_blender/actions/runs/47587235687) | 15960819863 | `2ae82546986b4142689561cca7c90a5b7162fe0c163f1ec2ed5f99679cc6b822` |
| storm-serpent | [47591380457](https://github.com/Softdown-prog/Ch_blender/actions/runs/47591380457) | 15962713555 | `f1974b4301ccb359ec0b238331e353d1ae38f92d4296bdd172a60def8f02b513` |
| south-rukh | [47739140308](https://github.com/Softdown-prog/Ch_blender/actions/runs/47739140308) | 16024964238 | SHA conferido automaticamente contra `report.json` do artefato |

Cada pacote preserva o render Blender original, 32 quadros e relatório. As imagens originais são PNG **RGBA com milhares de cores efetivas**; o suposto limite geral de 256 cores não se aplica a todos os bakes. Verificação por SHA-256 conforme `report.json` antes de qualquer comparação. O script de comparação não rerenderiza nem altera os arquivos originais.

## Medições reais

Mesmas dimensões e transparência disponível em três empacotamentos: FASTOCTREE 160, 256 e RGBA completo. PNGs salvos com `optimize=True`. Tamanhos em bytes (não confundir kB decimal e KiB).

| Sprite | 160 cores | 256 cores | RGBA completo | Memória RGBA decodificada |
| --- | ---: | ---: | ---: | ---: |
| Caranguejo de coral (1280×640) | 101779 | 106295 | 196101 | 3276800 |
| Serpente da tempestade (1280×640) | 176375 | 180966 | 326206 | 3276800 |
| NPC Rukh (768×384) | 73156 | 74848 | 134949 | 1179648 |
| **Soma (apenas 3)** | **351310** | **361109** | **657256** | **7733248** |

A serpente RGBA (326206 bytes) excede o **limite atual de 250 KiB = 256000 bytes** que `tests/creatures/sprite-registry.test.ts` aplica no Terrania. Quantização também altera parcialmente o alpha antialias das bordas; por isso não afirmar que é apenas redução de cor. Os três casos originais já eram RGBA: converter uma folha quantizada de volta para RGBA **não** recupera detalhes perdidos.

## Navegador

Teste exploratório local em Chromium, repetindo carregamento/decode e desenhos em Canvas em duas configurações: desktop e viewport Android emulado. Não foram encontrados erros de decodificação/draw. Porém a precisão de temporização foi insuficiente para uma conclusão confiável sobre FPS ou latência; **não** considerar isso um teste de desempenho em celular físico ou gameplay real. Memória decodificada RGBA dos três casos é idêntica independentemente da compactação, embora tráfego e velocidade de download variem.

## Decisão e próximos portões

1. Manter o pipeline atual e os assets originais. Para sprites menores, **avaliar manter RGBA completo**; para os que excedem o limite, escolher quantização por espécie com inspeção de bordas e gradientes.
2. Aumentar o teto do jogo **somente depois** de medir download total, consumo de memória, Playwright no runtime real e Android físico. O teto e a política atual não foram alterados neste piloto.
3. Exigir revisão visual antes/depois e validação dos 4 sentidos; quando a qualidade visual melhorar de forma perceptível, testar um piloto no jogo sem alterar movimento, PvE ou física.
4. Nenhuma promoção automática e nenhum novo bake disparado.

### Reproduzir com artefatos existentes

Extraia cada ZIP original numa pasta separada (conservar `report.json` e `<asset>.png`). Instale Pillow e execute, por exemplo:

```bash
python3 tools/terrania/color_depth_pilot.py \
  --source coral-crab=/tmp/ch-pilot/crab \
  --source storm-serpent=/tmp/ch-pilot/serpent \
  --source south-rukh=/tmp/ch-pilot/rukh \
  --out /tmp/ch-pilot/results
```

O script rejeita origem sem hash correspondente, modo não-RGBA, atlas diferente de 8×4 e sobrescrita do diretório de saída. A CI testa os casos sintéticos sem dependência dos artefatos temporários do GitHub. A reprodução dos números acima requer os artefatos reais enquanto estiverem disponíveis.
