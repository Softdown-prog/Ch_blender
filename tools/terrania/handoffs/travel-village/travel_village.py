"""Morador travel-village (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#b8863a","hair":"#5a3a22","hairStyle":"short","hat":"brim","hatColor":"#7a5a32","height":1.04,"id":"travel-village","name":"Tobias, o Carroceiro","prop":"whip","robe":"#7a5a32","skin":"#d9a97c","trim":"#d9c28a","width":1.1}')
os.environ["NPC_ID"] = 'travel-village'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'travel-village.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
