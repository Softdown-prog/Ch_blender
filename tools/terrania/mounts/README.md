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

## Final do piloto aceito

O dono aceitou a prévia corrigida 002 e o encaixe com a mensagem “Ok vamos lá”
após ver a comparação. Registro em `approvals/warhorse.preview-002.json`, preso
à prévia do run `47606148502` e ao fingerprint `842a5112…`. Os arquivos de autoria
e o executor da prévia permanecem byte a byte como foram aceitos.

`final.py` confere o aceite e todos os insumos, mede as 104 poses novamente e
renderiza os 104 quadros independentes a 64 amostras. Gera atlas 13×8 RGBA,
soquetes e proveniência do executor final; reporta bytes e RGBA decodificado.
Estado `rendered` significa render concluído, **não admissão automática** no
jogo. O orçamento e a captura no jogo desktop/Android ainda são necessários.
Seis regressões novas reprovam troca de fonte/PNG/soquete, prévia incompleta
e tentativa de tratar sucesso estrutural como revisão humana.

```sh
python tools/terrania/mounts/final.py --canonical-root <kit-fdcaca5> --game-root <contrato-do-jogo> --game-commit <sha-do-jogo> --asset warhorse --proxy <artefato-revisto>/proxy --approval tools/terrania/mounts/approvals/warhorse.preview-002.json --output <pasta-nova>
```

O run `47609372007` atingiu 1200 s depois de salvar 75/104 frames; permanece
falho e não foi promovido. A continuação usa `part.py`: quatro partes de duas
vistas/26 frames, no máximo duas em paralelo. Cada container mantém dois CPUs,
1536 MiB e 1200 s, com preflight das 104 poses, aceite e hashes próprios. O
coletor `assemble.py` só aceita quatro partes completas das mesmas fontes e
execução, sem quadros ausentes/duplicados, e confere PNGs, geometria e soquetes.
Não reaproveita os 75 frames antigos sem checkpoint de produtor. Novos renders
gravam checkpoint com hash a cada frame; não se promove um checkpoint parcial.
Seis regressões puras e duas fixtures de pixels no container cobrem a junção.
Somente o coletor gera `mount-final-warhorse`; partes não são folhas finais.

## Próxima montaria: Bode Montanhês Gigante

Autorização explícita do dono para iniciar o próximo item do catálogo.
[Autoria caprina](handoffs/mountain-goat/README.md), com modelo, receita,
perfil dos chifres e referência medida próprios. O runner novo `preview.py`
seleciona arquivos explícitos da receita, confere os painters do commit medido
e mantém o kit único; não modifica `proxy.py` nem as fontes aprovadas do cavalo.
Workflow isolado `terrania-mounts-goat-preview.yml`: somente a prévia do bode,
sem fila das outras oito e sem final automático. Nove testes novos cobrem os
arquivos permitidos, assento, pernas e chifres. Revisão visual ainda pendente.
# Final do Bode Montanhês Gigante aprovado

O dono respondeu **“Aprovo o visual”** à comparação do run
[47671249415](https://github.com/Softdown-prog/Ch_blender/actions/runs/47671249415).
O recibo `approvals/mountain-goat.preview-001.json` fixa fonte, fingerprint,
duas imagens da prévia, pranchas com herói e a mensagem literal. A receita
histórica permanece com o estado em que foi escrita; o aceite fica separado.

O workflow `terrania-mounts-goat-final.yml` executa somente essa espécie, em
quatro partes de 26 quadros, 64 amostras e 576×576 por quadro. Usa o mesmo
estúdio, imagem e kit fixados da prévia, duas CPUs/1536 MiB, até duas partes
simultâneas. `render_part.py` reconstrói exatamente os insumos de `preview.py`
antes do gate humano; seus próprios hashes são registrados separadamente.
`mount_parts.py` rejeita fontes, espécies, poses, qualidade e partes misturadas;
`assemble_mount.py` confere os pixels e gera a folha RGBA 13×8 em célula 192.

Os executores equinos aceitos foram preservados. O final do bode passou no run 47674579106: quatro partes e coletor, 104
quadros a 64 amostras, RGBA 2496×1536, 1359381 bytes PNG e 15335424 bytes
decodificados. Hash `827ad5625224489738fb3242224d9f54925a8a1b24a9604cf41b69fb2fed0dfd`.
A conferência independente verificou os insumos contra os blobs fixados, os
104 quadros, quatro recibos de partes, soquetes, anatomia e atlas. Capturas
no jogo desktop/Android foram revisadas no Terrania #160: 50/50 casos e mais
4/4 repetições após corrigir o painel que encobria o herói em paisagem. O aceite
não autoriza merge, deploy ou worker na VPS.

Os heróis novos citados pelo dono ainda não chegaram para esta revisão.
Quando recebidos, validar cada aparência montada nas oito direções, em repouso
e caminhada, verificando assento, mãos, pernas e sobreposição. O aceite atual
não certifica personagens futuros. ADR de integração das montarias: 0245;
autoria histórica equina 0242/caprina 0244 preservada byte a byte.

## Próxima prévia: Alce Imperial

Autoria em `handoffs/imperial-elk/`, com modelo, galhada ramificada, receita e
referência próprios. O workflow `terrania-mounts-elk-preview.yml` é isolado:
104 poses medidas e doze renders para revisão, mesmas câmeras, luzes e kit.
Os cinco novos testes cobrem escala/assento, galhadas conectadas e simétricas,
rejeição de medidas inválidas e comprimentos constantes das pernas.
São 47 testes puros de montarias aprovados. Na primeira submissão, o aceite
visual ainda estava pendente; nenhum teste verde substitui essa revisão.

O dono aprovou esta prévia com **“Aprovo o visual”**, após ver as duas pranchas.
Recibo `approvals/imperial-elk.preview-001.json`, preso ao run `47680691944`,
fingerprint, PNGs e comparação com herói. A receita histórica não foi alterada.
`terrania-mounts-elk-final.yml` usa os executores genéricos já testados em quatro
partes de 26 quadros, 64 amostras e 768×768, duas CPUs/1536 MiB por container,
até duas partes simultâneas. Só executa na branch de continuação; não refaz
finais históricos. Integração no jogo exige atlas íntegro e gameplay.

## Final do Alce Imperial

Run [47682521952](https://github.com/Softdown-prog/Ch_blender/actions/runs/47682521952),
fonte `64549e2c0fb93160927929649c9263ce65750b3f`: quatro partes e coletor
aprovados, 104 quadros a 64 amostras, 768×768 por render e célula final 256.
Atlas RGBA 3328×2048, **1834226 bytes PNG**, 27262976 bytes decodificados.
SHA-256 `82a1b7a77e11646e83fb2ace8499eb3a707159aebbf8a32e9445a36c74be62d5`.

O transporte foi conferido independentemente no Terrania: digest do ZIP do
GitHub, 27 insumos contra blobs fixados, quatro recibos, 104 hashes de frames,
geometria, soquetes, pixels RGBA e doze fases distintas por vista. Assento
em `[0, -51.000030517578125]`; modelo, receita e runners aceitos preservados.
O orçamento do jogo mantém PNG até 3000000 bytes e loader LRU de dois atlas;
o maior par atual (Alce+Cavalo) soma 48136192 bytes RGBA teóricos retidos.
Não é medida de RSS/GPU. Evidência de gameplay e estado da revisão em
[Terrania #160](https://github.com/Softdown-prog/Terrania/pull/160).

Atualização da integração: [Terrania #173](https://github.com/Softdown-prog/Terrania/pull/173)
parte da main `28120c50`, preservando os heróis novos e o lote do pântano do Sul.
**76/76 casos de navegador passaram**, com 118 capturas originais: três
montarias, estábulo e quatro classes × desktop/Pixel 5. Os pacotes de herói
cobrem estados a pé; durante `ride`, permanece a pose procedural sentada.
A volta ao PNG novo ao desmontar foi testada nas quatro classes. Isso não
homologa poses 3D montadas, ainda ausentes dos pacotes. Tipagem, arquitetura,
build e bundle passaram; a suíte Windows registrou 3293/3300, com as sete
falhas herdadas de portabilidade. Nenhum merge ou deploy nesta continuação.

## Próxima prévia: Leão do Fogo

[Modelo, chamas, patas e receita](handoffs/fire-lion/README.md) próprios, com
referência medida no jogo `93574a25`. Oito testes novos passaram após falharem
sem a implementação; são 55 testes puros de montarias. Workflow isolado
`terrania-mounts-lion-preview.yml`: 104 poses e doze renders para revisão.
A prévia 002 foi aceita pelo dono com “ok vamos continuar”; recibo preso aos
dois PNGs e às quatro pranchas em `approvals/fire-lion.preview-002.json`.

## Final do Leão do Fogo

Run [47723978113](https://github.com/Softdown-prog/Ch_blender/actions/runs/47723978113),
fonte `ef8a14ac2485628322b75945fbb1846c9281f680`: quatro partes e coletor
aprovados, **104 quadros a 64 amostras/672×672**, oito vistas reais, repouso
e doze fases distintas por vista. Atlas RGBA 2912×1792, **2043797 bytes PNG**,
20873216 bytes decodificados. SHA-256
`6ffbb4fbe22ed19af5d2c11c0a5ed2d671532c340cb74297a12f781a8a3d51a4`.

No Terrania, conferidos independentemente digest do ZIP, 33 insumos contra
blobs fixados, quatro recibos, 104 hashes de frames, geometria, soquetes,
pixels e fases distintas. Assento em `[0, -37.00002193450928]`. Cores,
fontes e estúdio aceitos preservados. PNG/RGBA dentro do orçamento próprio;
o maior par LRU continua com 48136192 bytes RGBA teóricos, sem medir RSS/GPU.

Integração e capturas reais em [Terrania #175](https://github.com/Softdown-prog/Terrania/pull/175),
dependente de #173; esta autoria depende do CH #12. A revisão do jogo inclui
as quatro classes, com pose procedural sentada e retorno ao PNG novo a pé
ao desmontar. Não há novas poses 3D montadas. Sem merge, deploy ou VPS.
