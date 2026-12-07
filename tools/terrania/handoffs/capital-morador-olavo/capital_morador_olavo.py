"""Morador capital-morador-olavo (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#9ab0d0","beard":"#e8e8ee","cloak":"#6a6a7a","hair":"#e8e8ee","hairStyle":"short","height":0.97,"id":"capital-morador-olavo","name":"Olavo","prop":"staff","robe":"#6a6a7a","skin":"#dcb48e","stoop":0.2,"trim":"#e0e0e8","width":0.95}')
os.environ["NPC_ID"] = 'capital-morador-olavo'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'capital-morador-olavo.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
