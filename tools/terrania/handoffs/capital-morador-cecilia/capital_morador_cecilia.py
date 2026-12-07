"""Morador capital-morador-cecilia (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#e0a73a","hair":"#7a4a2c","hairStyle":"bun","hat":"scarf","hatColor":"#f0e6cc","height":0.93,"id":"capital-morador-cecilia","name":"Dona Cecília","prop":"scales","robe":"#8a4a6a","skin":"#e6bf98","skirt":"long","trim":"#f0e6cc","width":1.0}')
os.environ["NPC_ID"] = 'capital-morador-cecilia'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'capital-morador-cecilia.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
