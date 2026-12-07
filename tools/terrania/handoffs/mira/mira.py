"""Morador mira (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#e9d9a4","cloak":"#3d5a66","hair":"#2f2a3a","hairStyle":"short","height":0.97,"id":"mira","name":"Mira","prop":"scroll","robe":"#4f7c8a","skin":"#d9ae86","trim":"#d8c58e","width":0.92}')
os.environ["NPC_ID"] = 'mira'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'mira.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
