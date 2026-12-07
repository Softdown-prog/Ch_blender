"""Morador capital-hospedeira (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#e0a73a","apron":"#f0e6cc","belly":1.2,"hair":"#6a3f2c","hairStyle":"bun","height":0.95,"id":"capital-hospedeira","name":"Dona Brígida","prop":"lantern","robe":"#a8523a","skin":"#e6bf98","skirt":"long","trim":"#f0e6cc","width":1.08}')
os.environ["NPC_ID"] = 'capital-hospedeira'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'capital-hospedeira.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
