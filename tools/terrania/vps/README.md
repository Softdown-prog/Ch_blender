# CH Blender — prova de capacidade da VPS (candidato)

Escopo: teste descartável, não implantação do worker de produção. A fila do Painel em `operations/workspace_build.py` (main `84b95c31834322e5182bf6571fac63765234e3e1`) só aceita perfis cadastrados de LHS/Terrania. Não reutilizar o executor para comandos arbitrários, não alterar broker/política e não instalar na VPS por meios alternativos. Nenhuma alteração no Painel.

O Terrania usa bpy 5.3.0 / Python 3.13. A roda Linux x86-64 publicada no [PyPI](https://pypi.org/project/bpy/5.3.0/) tem 427,5 MB e SHA-256 conferido no Dockerfile. O requisito geral de [Blender](https://www.blender.org/download/requirements/) é 8 GB RAM e CPU SSE4.2: os 4 GB da VPS não garantem funcionamento. A imagem é candidata, a base Docker e as dependências transitivas ainda não estão fixadas por digest/lock.

## Teste pelo operador autorizado

A partir da raiz do checkout revisado, no host Linux (ou pela função autorizada equivalente do Painel), verificar que não há builds/render ativos e executar a checagem somente leitura:
```sh
python3 tools/terrania/vps/host_check.py --docker-root "$(docker info --format '{{.DockerRootDir}}')"
```
Bloquear se MemAvailable < 2304 MiB, espaço livre no filesystem Docker < 5 GiB, arquitetura diferente de x86-64 ou falta de SSE4.2. Esta é uma fotografia, não reserva de capacidade: reavaliar antes de cada execução, verificar pressão de disco e serviços em paralelo. Não reduzir limiares para passar.

Construir a imagem fora da VPS preferencialmente (CI/host de build autorizado); importar no Painel apenas por mecanismo aprovado e digest revisado. Se houver capacidade e autorização para build local, a operação explícita de referência é:
```sh
docker build -t ch-blender-terrania-probe:5.3.0 tools/terrania/vps
```
O build tem rede para obter dependências e NÃO recebe os limites do container de execução; não executar build na VPS durante carga. A imagem não publica portas.

Com imagem já instalada, checagem de capacidade aprovada novamente e serviços ociosos:
```sh
docker compose -f tools/terrania/vps/compose.yaml --profile probe up --abort-on-container-exit --exit-code-from ch-blender-worker
```
Uma execução, nome exclusivo (não iniciar uma segunda sessão), 2 vCPUs, 1536 MiB RAM e sem swap adicional, 128 PIDs, /tmp 128 MiB, raiz somente leitura, usuário 61110, nenhuma rede, montagem de host, socket Docker, senha ou porta. Limite de tempo 600 s (+15 s de encerramento). Sem restart. Após recolher logs, remover apenas o container deste Compose com `docker compose -f tools/terrania/vps/compose.yaml --profile probe down`. Sem prune global.

O teste renderiza uma esfera sintética de 480×480, oito amostras, CPU e OIDN; valida PNG RGBA e bordas. O log `CH_SMOKE_RESULT` inclui versão, duração, pico RSS do processo e pico do cgroup se disponível, hash PNG. O PNG fica em /tmp, descartado ao remover o container; não é sprite para o jogo. Um sucesso não comprova viabilidade de uma criatura completa com 64 amostras, nem equivalência artística do kit. Após aprovação do teste, repetir com um modelo real usando o kit oficial, monitorar saúde dos serviços, RSS e OOM, e só então propor integração de fila com o Painel. Não usar o worker 4.2.3 como substituto de 5.3.0 sem comprovação.

## Validação da entrega

Cinco testes unitários de admissão passaram em Python 3.13.5, e host_check.py/smoke.py compilaram sintaticamente. Docker e bpy não disponíveis no ambiente da conversa: imagem não construída, Compose não validado pelo Docker, nenhum acesso ao host, nenhuma medição real, nenhuma implantação ou alteração de produção. Não abrir portas nem registrar runner adicional automaticamente.

## CI de homologação isolada

O workflow `.github/workflows/terrania-cpu-probe.yml` roda em Ubuntu hospedado pelo GitHub (não no runner da VPS ou no PC). Constrói a imagem, valida Compose e executa o probe com os mesmos limites de CPU/RAM/rede. Exige saída limpa, sem OOM, relatório único, métricas válidas e pico cgroup v2 dentro de 1536 MiB. Guarda logs e estado por 7 dias. O workflow não publica imagens nem instala na VPS; sucesso nesse runner é apenas evidência de viabilidade sob limites, não de capacidade real da VPS.

O importador do Painel (main 84b95c31834322e5182bf6571fac63765234e3e1, docs/ghcr-import-and-recovery.md e server/image-import.ts) está voltado a releases de aplicações com HEALTHCHECK. O probe é descartável e termina por design, portanto não publicar como aplicação saudável nem criar healthcheck fictício. Próxima fase: definir operação restrita de importação e execução one-shot por digest, com admissão e auditoria no Painel, após resultado real do CI. Não alterar política atual para aceitar exec arbitrário.

Validação local adicional: 10 testes de admissão e verificação de resultado passaram; CI e VPS não presumidos aprovados.

## Resultado real e publicação candidata — 2026-12-05

O [run 47535772093](https://github.com/Softdown-prog/Ch_blender/actions/runs/47535772093) do commit `a5c4ee8a3ac1ec3427eda401ce689b48aa4e1cf0` concluiu todos os passos, incluindo dez testes, build, Compose, render e validação. Resultado transcrito dos logs em `evidence/hosted-probe-47535772093.json`: 2,576 s, RSS máximo do processo 648,74 MiB e pico de cgroup 364773376 bytes (~347,88 MiB). São métricas distintas, não uma estimativa de consumo total da VPS. Sem OOM; esfera sintética em 8 samples, não criatura em 64. Imagem base agora fixada no digest observado nesse build; dependências transitivas continuam sem lock completo.

O workflow passa a publicar **somente** a imagem efetivamente executada e validada, no pacote separado `ghcr.io/softdown-prog/ch_blender-terrania-probe` (tag sha-commit). Na branch de homologação e na main, o workflow publica a imagem testada com tag sha-commit, sem tag flutuante. A autenticação usa o GITHUB_TOKEN de Actions, sem credenciais da VPS. Uma alteração no GitHub ainda não atualiza o container na VPS. O manifest é verificado por digest e `image.json` registra digest, SHA e ID da imagem testada. Não alterar visibilidade do pacote. A publicação da nova revisão ainda depende de CI e permissão GHCR; não reutilizar o digest de uma revisão anterior. O pacote não é uma aplicação HTTP nem está preparado para o fluxo de releases do Painel. A importação e execução one-shot no Painel permanecem pendentes; não publicar revisão por engano. Nenhuma implantação ou alteração da VPS.

## Atualização restrita do worker sob demanda

O timer local é opcional: não abre porta nem precisa dar acesso Docker ou Shell ao GitHub.
A consulta só aceita a revisão atual da main após a etapa de publicar por digest concluir
com sucesso no workflow autorizado. O atualizador confere pacote, SHA e digest, não inicia
render, não interrompe um job e preserva o mesmo volume de trabalhos e um container anterior
para recuperação. Se a main avançar sem disparar o workflow, rode o workflow manualmente nessa
revisão; o worker não troca para uma imagem sem evidência. A instalação do timer é uma ação
administrativa explícita; o CI não instala serviço no host. A validação local do código não prova
que o acesso público ao GHCR ou ao GitHub está disponível na VPS.
