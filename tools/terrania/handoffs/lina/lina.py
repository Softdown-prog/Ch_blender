"""Morador lina (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#ffd37a","apron":"#eadfc2","hair":"#6c3d2c","hairStyle":"bun","height":0.97,"id":"lina","name":"Lina","prop":"lantern","robe":"#9a6c66","skin":"#e3bb94","skirt":"long","trim":"#ecdcb9","width":0.98}')
os.environ["NPC_ID"] = 'lina'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'lina.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
