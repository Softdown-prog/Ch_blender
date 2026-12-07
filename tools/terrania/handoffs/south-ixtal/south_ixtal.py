"""Morador south-ixtal (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#8bd450","cloak":"#3a2f45","hair":"#36142a","hairStyle":"bald","head":1.1,"height":0.8,"id":"south-ixtal","name":"Ixtal, o Destilador","prop":"vial","robe":"#5a4a63","skin":"#946fa5","species":"imp","stoop":0.28,"trim":"#8bd450","width":0.82}')
os.environ["NPC_ID"] = 'south-ixtal'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'south-ixtal.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
