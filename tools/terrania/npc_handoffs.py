"""Gera os 33 invólucros (handoffs) dos moradores do Terrania para o executor canônico V2.

Cada morador vira um "ativo" comum: `handoffs/<id>/<id_com_sublinhado>.py` + `<id>.recipe.json`. O corpo é UM modelo paramétrico
(`npc.py` do kit do Terrania, copiado pelo workflow do commit fixado); o invólucro só entrega a ficha do morador (NPC_ENTRY) e a receita (NPC_RECIPE).
Fonte: `game-recipes/npcs/roster.json` (cópia do jogo). Uso: `python tools/terrania/npc_handoffs.py write` | `check` | `write-jobs` | `check-jobs`.
Os 33 pedidos (`<id>.npc-v2.001.job.json`) existem só no branch do lote: um push na main com mais de um pedido novo viola a regra de um pedido por push.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROSTER = HERE / "game-recipes" / "npcs" / "roster.json"
BASE = HERE / "game-recipes" / "npcs" / "npc.recipe.json"
OUT = HERE / "handoffs"
VILLAGE = {"aela", "mira", "toren", "lina"}


def region(npc_id):
    return "south" if npc_id.startswith(("south-", "travel-south")) else "center"


def recipe(npc_id, base):
    reg, cell, ppu = base["registry"], base["registry"]["cell"], base["registry"]["pxPerUnit"]
    box = base["stage"]["box"]
    area = region(npc_id)
    return {
        "contract": "TERRANIA_CREATURE_RECIPE_V1",
        "assetId": npc_id,
        "region": area,
        "adr": base["adr"],
        "studioPreset": "TERRANIA_CREATURE_STUDIO_V1",
        "model": {"script": f"scripts/sprites3d/{area}/{npc_id.replace('-', '_')}.py", "facing": "-Y", "rootScale": 1,
                  "gait": "walk", "pose": base["model"]["pose"]},
        "stage": dict(base["stage"]),
        "render": {"resolution": base["render"]["resolution"], "samples": 64},
        "registry": dict(reg),
        "scale": {"oldDrawingHeightUnits": base["scale"]["oldDrawingHeightUnits"], "growth": cell / ppu / (box * 10),
                  "rule": base["scale"]["rule"]},
    }


def wrapper(entry):
    npc_id = entry["id"]
    ficha = json.dumps(entry, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return f'''"""Morador {npc_id} (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads({ficha!r})
os.environ["NPC_ID"] = {npc_id!r}
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", {npc_id + ".recipe.json"!r})
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
'''


JOB_SUFFIX = "npc-v2.001"
KIT = "16b52ce197953571ef7747f1d4272014e7c3f46e"


def job(npc_id):
    return json.dumps({"contract": "CH_TERRANIA_BAKE_REQUEST_V2", "profile": "terrania", "jobId": f"{npc_id}.{JOB_SUFFIX}",
                       "assetId": npc_id, "kitCommit": KIT}, indent=2) + "\n"


def expected():
    base = json.loads(BASE.read_text(encoding="utf-8"))
    files = {}
    for entry in json.loads(ROSTER.read_text(encoding="utf-8")):
        npc_id = entry["id"]
        folder = OUT / npc_id
        files[folder / (npc_id.replace("-", "_") + ".py")] = wrapper(entry)
        files[folder / f"{npc_id}.recipe.json"] = json.dumps(recipe(npc_id, base), indent=2, ensure_ascii=False) + "\n"
    return files


def jobs():
    return {HERE / "bake_jobs" / f"{e['id']}.{JOB_SUFFIX}.job.json": job(e["id"])
            for e in json.loads(ROSTER.read_text(encoding="utf-8"))}


def main(argv):
    mode = argv[1] if len(argv) > 1 else "check"
    files = jobs() if mode in ("write-jobs", "check-jobs") else expected()
    mode = {"write-jobs": "write", "check-jobs": "check"}.get(mode, mode)
    bad = []
    for path, text in files.items():
        if mode == "write":
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        elif not path.is_file() or path.read_text(encoding="utf-8") != text:
            bad.append(str(path.relative_to(HERE)))
    if bad:
        print("DIVERGENTE:", *bad[:5], sep="\n  ")
        return 1
    print(f"ok {len(files)} arquivos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
