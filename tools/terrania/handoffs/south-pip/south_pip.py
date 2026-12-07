"""Morador south-pip (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#e3c58a","hair":"#534236","hairStyle":"short","hat":"cap","hatColor":"#8f6f3f","head":1.22,"height":0.7,"id":"south-pip","name":"Pip Olhos-de-Areia","prop":"scroll","robe":"#c9a468","skin":"#ddb58a","trim":"#8f6f3f","width":0.75}')
os.environ["NPC_ID"] = 'south-pip'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'south-pip.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
