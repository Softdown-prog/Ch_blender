"""Morador capital-morador-clara (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#e8a0b4","apron":"#e8e0c0","hair":"#8a5a2a","hairStyle":"long","head":1.1,"height":0.88,"id":"capital-morador-clara","name":"Clara","prop":"vial","robe":"#4f8a4a","skin":"#e4ba92","skirt":"long","trim":"#f0e8c8","width":0.92}')
os.environ["NPC_ID"] = 'capital-morador-clara'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'capital-morador-clara.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
