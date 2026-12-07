# Pirata Esqueleto — candidato do Leste

Referência visual aprovada como conceito pelo dono em 2026-12-06: esqueleto com tricorne, casaco naval azul e dourado, bandana/faixa vermelha, olhos turquesa, costelas expostas, sabre corroído na mão direita, cracas, algas, flor e folhagem. O modelo é geometria 3D procedural articulada, não projeção da imagem conceitual.

- Perfil `terrania`, bpy 5.3.0, kit V2 fixado em [fdcaca5](https://github.com/Softdown-prog/Terrania/commit/fdcaca5b5f9c49c500ce16ee97c6372c9382f993).
- Câmera ortográfica oficial 28°, luzes fixas, Cycles CPU, AgX, OIDN; nenhuma mudança de estúdio.
- Célula candidata 144×144, render 432×432, 64 samples, 8×4 (1152×576), RGBA, pivô 72/120. Altura desejada ~70 px no jogo a zoom 1, ainda sem aferição.
- Linhas front 0°, back 180°, side +90°, west -90°. Quadros 0–5 caminhada, 6–7 preparo do sabre. Oeste real, sem espelhar.
- Candidato sem render real; sem carimbo, sem registro no runtime, sem estatísticas de combate ou spawn definidos.

## Prévia e bake isolado (não executados)

Em um checkout temporário do Terrania no commit fixado, copiar `skeleton_pirate.py` para `scripts/sprites3d/` e a receita para `scripts/sprites3d/recipes/`. Reutilizar o kit e seu ambiente Blender canônico.

```bash
for yaw in 0 180 90 -90; do
  python scripts/sprites3d/skeleton_pirate.py -- "/tmp/pirate-preview/$yaw" 432 32 test "$yaw" 0 0
done
# Somente depois da revisão das prévias e da autorização do bake integral:
python scripts/sprites3d/skeleton_pirate.py -- /tmp/pirate-frames 432 64 all
python scripts/sprites3d/build_atlas.py /tmp/pirate-frames /tmp/skeleton-pirate.png 144
```

Executar preflight geométrico de todas as poses, verificar margens, pivô, altura em comparação com herói, qualidade visual, identidade da mão do sabre, diversidade de poses, bytes e hashes. Limite candidato do CH V2: 350000 bytes; confirmar limite vigente do jogo antes de promover. Não acionar V1, não iniciar outros assets, não alterar VPS ou publicar automaticamente. Sem pedido em bake_jobs nesta entrega. Revisão artística e validação no jogo continuam obrigatórias.
