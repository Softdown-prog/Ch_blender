"""Morador travel-capital (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#9fb7d4","cloak":"#2f4a6e","hair":"#8a8a92","hairStyle":"short","hat":"cap","hatColor":"#2f4a6e","height":1.0,"id":"travel-capital","name":"Aurélio, Mestre das Estradas","prop":"scroll","robe":"#2f4a6e","skin":"#e0b891","trim":"#d8c47a","width":1.0}')
os.environ["NPC_ID"] = 'travel-capital'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'travel-capital.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
