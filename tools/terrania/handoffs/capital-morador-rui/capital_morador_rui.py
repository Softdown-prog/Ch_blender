"""Morador capital-morador-rui (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#8fd0e8","hair":"#2f2a24","hairStyle":"short","hat":"cap","hatColor":"#3f6a8a","head":1.12,"height":0.82,"id":"capital-morador-rui","name":"Rui","prop":"scroll","robe":"#3f6a8a","skin":"#e2b78e","trim":"#cfe0ec","width":0.88}')
os.environ["NPC_ID"] = 'capital-morador-rui'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'capital-morador-rui.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
