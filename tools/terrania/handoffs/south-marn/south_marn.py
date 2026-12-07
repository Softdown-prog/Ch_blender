"""Morador south-marn (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#efe3c8","hair":"#4d473f","hairStyle":"bald","hat":"cap","hatColor":"#3a2f45","height":0.9,"id":"south-marn","name":"Coletor Marn","prop":"scales","robe":"#3a2f45","skin":"#d1be9e","stoop":0.22,"trim":"#d3c3a0","width":0.88}')
os.environ["NPC_ID"] = 'south-marn'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'south-marn.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
