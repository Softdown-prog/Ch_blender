"""Morador south-brutha (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#ff974a","apron":"#221a2b","belly":1.1,"hair":"#5a3a2d","hairStyle":"bald","head":0.92,"height":1.08,"id":"south-brutha","name":"Brutha Pedra-Rubra","prop":"hammer","robe":"#6e4128","skin":"#a8683e","species":"troll","trim":"#e0a24a","width":1.55}')
os.environ["NPC_ID"] = 'south-brutha'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'south-brutha.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
