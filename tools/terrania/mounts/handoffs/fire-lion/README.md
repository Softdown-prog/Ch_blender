# Leão do Fogo — candidato à quarta montaria 3D

Continuação autorizada após o Alce Imperial. Receita derivada do quadrúpede
montado aprovado, com anatomia felina própria: tronco baixo e musculoso,
cabeça larga, orelhas redondas, focinho claro, olhos de brasa, quatro dedos
por pata, almofadas e garras. Manta vinho e arreio de couro com ferragens.

Juba com duas coroas de 42 chamas conectadas, em borda escura, núcleo laranja
e ponta dourada. Cauda longa em S com tufo de fogo. Materiais sRGB convertidos
para linear; luz, câmera, AgX e kit canônicos preservados. A emissão pertence
ao material das chamas, sem mudar a iluminação do estúdio.

Referência real do jogo `93574a25`: 96 unidades de largura lateral, origem do
herói 31 acima do chão e assento em −37. Célula 224 a 2 px/unidade; prévia a
16 amostras e 672×672, com preflight das 104 poses antes dos doze renders.
Repouso tem uma pose estática; chamas variam com a passada. Sem nova faixa de
animação, overlay procedural ou mudança no contrato 13×8.

`fire_lion.py` constrói o modelo. `flame_profile.py` contém as curvas puras da
juba; `paw_profile.py`, os quatro dedos e garras. Oito regressões cobrem
topologia, determinismo, repouso, validação das medidas, escala, assento e IK.

Workflow `terrania-mounts-lion-preview.yml`: somente esta prévia, sem bakes
históricos ou final automático. Aparência, escala e encaixe precisam de
revisão humana antes do final. Não há PNG ou registro no jogo nesta etapa.
Os quatro heróis atuais têm folhas a pé; a revisão montada usa suas poses
procedurais existentes. Poses 3D montadas não estão disponíveis nos pacotes.

## Revisão interna da prévia 001

Run `47718864808`, fonte `1611298`: integridade e 104 poses aprovadas, mas a
inspeção mostrou a juba plana em perfil e cabeça pequena. Essa prévia não foi
submetida ao dono nem aprovada. A versão 002 acrescenta profundidade às duas
coroas, uma base de pelo volumétrica, cabeça mais larga e tronco mais robusto,
encurtando a cauda para conservar a largura geral. Uma regressão exige
profundidade lateral positiva das chamas. Câmera, escala, sela e kit iguais.
