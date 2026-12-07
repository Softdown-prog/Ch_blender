"""Morador south-mirage (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#8bd450","hair":"#a8a1b1","hairStyle":"long","hat":"scarf","hatColor":"#8a3b5c","head":1.12,"height":0.76,"id":"south-mirage","name":"Velha Miragem","prop":"vial","robe":"#36142a","skin":"#8367a0","skirt":"long","species":"imp","stoop":0.38,"trim":"#8a3b5c","width":0.8}')
os.environ["NPC_ID"] = 'south-mirage'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'south-mirage.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
