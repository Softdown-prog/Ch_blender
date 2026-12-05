# CH Blender — perfil Terrania V1 (candidato)

Primeira fatia isolada da adaptação. O Terrania mantém Phaser/Canvas 2D, tiles de 32×32 e colisão autoritativa independente da arte. City Horizon permanece com os contratos atuais. Não alterar câmera, estúdio, validadores ou jobs existentes.

## Interface funcional

`tools/terrania/profile.json` define escala, direções de tela, clips e orçamento por atlas (provisório: 2048 px por eixo e 16 MiB RGBA decodificado). `pack.py` aceita quadros PNG RGBA **já renderizados e reduzidos à escala final do jogo**, sem sombra assada (o runtime desenha a sombra). Mantém o pivô de chão idêntico em todos os quadros, sem recortes por frame nem redimensionamento. Cada clip recebe um atlas e manifesto separados, incluindo hashes, duração, retângulos e bytes decodificados. A ordem é definida pelo perfil, não pelo nome do arquivo. O manifesto permanece candidato; não promove arte.

Exemplo de entrada (cada direção precisa de todos os quadros na ordem do perfil; exemplo abreviado):

```json
{"contract":"CH_TERRANIA_FRAMES_V1","assetId":"coral-crab","clip":"idle","tilePixels":32,"frameSize":[96,96],"pivot":[48,80],"frameCount":1,"frameDurationMs":150,"directions":["south","southwest","west","northwest","north","northeast","east","southeast"],"frames":[{"direction":"south","frame":0,"file":"south-0.png","pivot":[48,80]}]}
```

Complete os outros sete registros. O pivô deve ser medido da projeção da origem do modelo, não do centro da silhueta. O exportador rejeita arquivos faltantes, duplicados, vazios, sem alpha, bordas tocadas, dimensões ou pivôs inconsistentes, caminhos externos e atlas acima do orçamento.

```bash
python -m pip install Pillow
python tools/terrania/pack.py --spec frames.json --input rendered --output out/terrania/coral-crab
python -m unittest discover -s tools/terrania -p 'test_*.py' -v
```

## Próxima fatia de integração com Blender

A câmera CH_CAMERA_V1 está congelada em 45°/30° e o gate atual mede quatro direções e grid 128×64. Não reutilizar essa etiqueta fingindo que equivale ao Terrania. O perfil ainda não é um preset de render executável: calibrar câmera ortográfica, luz, escala e pivô contra captura real dos primeiros monstros 3D que entrarem no Terrania. A partir da referência, estender o gate por perfil sem alterar o default City Horizon; validar todos os ângulos e extremos de cada animação. Usar a fila CH_BLENDER_AGENT_JOB_V1 com ID único, preflight, proxy SOUTH, revisão humana explícita e bake final; não usar o pack como atalho da aprovação. Não há modelo nem job Blender novo nesta entrega.

Os oito ângulos são capacidade de exportação, não exigência de alterar o gameplay: o renderer atual expõe facing lateral e moving/casting/hurtTime. O adaptador TypeScript deverá consumir estados de animação sem alterar dano, colisão, cooldown, IA ou loot. Preservar o procedural como fallback. Medir carregamento, tamanho comprimido, memória total e tempo de frame antes da promoção (desktop e Android). Os limites por atlas não garantem orçamento total de download. Definir fps, dimensões, número de quadros e identidade gráfica após a referência real.
