"""Stage the verified candidate only in a disposable Terrania checkout."""
import json
import shutil
import sys
from pathlib import Path

root, candidate, recipe_path = map(Path,sys.argv[1:])
recipe=json.loads(recipe_path.read_text())
r=recipe["registry"]
registry=root/"src/render/creatures/shared/creatureSprites.ts"
painter=root/"src/render/creatures/east/serpents/stormSerpent.ts"
source=registry.read_text()
anchor='  "coral-crab":'
if source.count(anchor)!=1 or '"storm-serpent":' in source:
    raise ValueError("Unexpected registry")
fields={"sheet":"/creatures/storm-serpent.png",**r,"layoutVersion":2}
line='  "storm-serpent": { '+", ".join(k+": "+json.dumps(v) for k,v in fields.items())+' },\n'
registry.write_text(source.replace(anchor,line+anchor))
source=painter.read_text()
anchor='import { renderRegionalFrame }'
if source.count(anchor)!=1 or "renderSpriteCreature" in source:
    raise ValueError("Unexpected painter")
source=source.replace(anchor,'import { renderSpriteCreature } from "../../shared/creatureSprites.ts";\n'+anchor)
anchor='  renderRegionalFrame(ctx,actor,sx,sy,time,CREATURE_PALETTE,'
if source.count(anchor)!=1:
    raise ValueError("Unexpected render function")
source=source.replace(anchor,'  if (renderSpriteCreature(ctx, actor, {...CREATURE_PALETTE, extra: CREATURE_PALETTE.accent}, sx, sy, time)) return;\n'+anchor)
painter.write_text(source)
shutil.copyfile(candidate,root/"public/creatures/storm-serpent.png")
