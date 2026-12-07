"""Morador south-sylrael (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#efe3c8","cloak":"#a8967a","hair":"#d3d8d7","hairStyle":"long","height":1.1,"id":"south-sylrael","name":"Sylrael, a Sem-Casa","prop":"scroll","robe":"#c9b99d","skin":"#edd3b0","species":"elf","trim":"#8f6f3f","width":0.84}')
os.environ["NPC_ID"] = 'south-sylrael'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'south-sylrael.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
