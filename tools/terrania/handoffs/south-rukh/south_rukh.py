"""Morador south-rukh (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#b97a2a","hair":"#64452a","hairStyle":"short","hat":"brim","hatColor":"#8f6f3f","height":1.0,"id":"south-rukh","name":"Domador Rukh","prop":"whip","robe":"#8f6f3f","skin":"#ba8f64","trim":"#d3c3a0","width":1.08}')
os.environ["NPC_ID"] = 'south-rukh'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'south-rukh.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
