"""Morador aela (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#8fe0a8","hair":"#b8763d","hairStyle":"long","height":1.02,"id":"aela","name":"Aela","prop":"staff","robe":"#456f4d","skin":"#e0b88f","trim":"#b9c68b","width":0.9}')
os.environ["NPC_ID"] = 'aela'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'aela.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
