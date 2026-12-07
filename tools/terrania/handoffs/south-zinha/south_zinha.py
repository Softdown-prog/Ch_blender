"""Morador south-zinha (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#e0a24a","hair":"#342922","hairStyle":"short","hat":"scarf","hatColor":"#b97a2a","head":1.2,"height":0.72,"id":"south-zinha","name":"Zinha Dedos-de-Cobre","prop":"scales","robe":"#8a3b5c","skin":"#669051","species":"goblin","trim":"#b97a2a","width":0.74}')
os.environ["NPC_ID"] = 'south-zinha'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'south-zinha.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
