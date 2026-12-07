"""Morador toren (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#ff9a4d","apron":"#3d3029","beard":"#4a3426","belly":1.15,"hair":"#3f2c20","hairStyle":"bald","height":0.86,"id":"toren","name":"Toren","prop":"hammer","robe":"#7a5a43","skin":"#c99a73","trim":"#a98859","width":1.18}')
os.environ["NPC_ID"] = 'toren'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'toren.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
