#!/bin/bash
# Roda os pedidos <id>.npc-v2.001 do branch, um por vez (o grupo de concorrência do workflow guarda só 1 em espera), publicando em terrania-bake-output.
# Uso: tools/terrania/run_npc_batch.sh <branch> [id ...]   (sem ids: os 33 do roster). Precisa de `gh` autenticado. Registra uma linha por morador.
set -u
REPO=Softdown-prog/Ch_blender
BRANCH=$1; shift
IDS=("$@")
if [ ${#IDS[@]} -eq 0 ]; then mapfile -t IDS < <(python3 -c "import json;print('\n'.join(x['id'] for x in json.load(open('tools/terrania/game-recipes/npcs/roster.json'))))"); fi
for id in "${IDS[@]}"; do
  job="$id.npc-v2.001"
  since=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  gh api -X POST repos/$REPO/actions/workflows/terrania-sheet.yml/dispatches -f ref="$BRANCH" -f "inputs[job_id]=$job" -f 'inputs[publish]=true' >/dev/null || { echo "$id DISPATCH_FAILED"; continue; }
  rid=""
  for _ in $(seq 1 30); do
    sleep 4
    rid=$(gh api "repos/$REPO/actions/workflows/terrania-sheet.yml/runs?branch=$BRANCH&event=workflow_dispatch&created=>=$since&per_page=1" --jq '.workflow_runs[0].id // empty' 2>/dev/null)
    [ -n "$rid" ] && break
  done
  [ -z "$rid" ] && { echo "$id NO_RUN"; continue; }
  for _ in $(seq 1 360); do
    r=$(gh api repos/$REPO/actions/runs/$rid --jq '[.status,.conclusion]|@tsv' 2>/dev/null)
    case "$r" in completed*) break;; esac
    sleep 10
  done
  echo "$id run=$rid $r"
done
