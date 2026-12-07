"""Morador south-hesh (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#8a3b5c","hair":"#392e29","hairStyle":"short","height":1.06,"id":"south-hesh","name":"Capitã Hesh","pauldrons":true,"prop":"dagger","robe":"#6e4128","skin":"#6c8060","species":"orc","trim":"#b97a2a","width":1.25}')
os.environ["NPC_ID"] = 'south-hesh'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'south-hesh.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
