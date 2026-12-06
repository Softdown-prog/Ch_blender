# Bode Montanhês Gigante — prévia candidata

Próxima montaria explicitamente solicitada pelo dono. Parte da receita do
Cavalo de Batalha aceito, com anatomia própria: tórax compacto, pelos longos,
barba, chifres curvos anelados, pupila horizontal, cauda curta e cascos fendidos.
Cabresto e sela de dorso curto; não reutiliza crânio, cauda ou ferradura equinos.

Referência real em `reference.json`, medida no Terrania `a1728c28`: largura
lateral 64,5, cavaleiro a 32 unidades do chão. A célula é 192 a 2 px/unidade,
render a 576; soquete calculado para −38, incluindo as seis unidades entre
origem do herói e base do torso. O valor será conferido no Blender e na prancha.
Câmera/luz/AgX continuam no mesmo kit canônico; a receita concentra a paleta
convertida de sRGB para linear e os parâmetros da passada e chifres.

`mountain_goat.py` monta o animal; `horn_profile.py` define somente os chifres
e anéis determinísticos. O IK compartilhado mantém dois ossos constantes por
perna. Os testes matemáticos não substituem preflight ou revisão de imagem.

Executor: `tools/terrania/mounts/preview.py --asset mountain-goat`, com checkouts
fixados do kit e da referência do jogo. Prévia: oito repousos e quatro fases
laterais a 16 amostras, depois de medir as 104 poses. Cada fonte da referência
é conferida por hash. A autoria do cavalo aprovado permanece intacta.

**Estado:** candidato ainda sem aprovação visual. Não registrar PNG do bode no
jogo, não executar final nem tratar compilação/testes como aceite artístico.
