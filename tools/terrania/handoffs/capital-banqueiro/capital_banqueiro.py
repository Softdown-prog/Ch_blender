"""Morador capital-banqueiro (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#e0b84a","beard":"#9b9a98","belly":1.25,"hair":"#9b9a98","hairStyle":"short","hat":"cap","hatColor":"#2f4a55","height":0.95,"id":"capital-banqueiro","name":"Mestre Aurélio","prop":"scales","robe":"#2f4a55","skin":"#d9b48c","trim":"#e0b84a","width":1.0}')
os.environ["NPC_ID"] = 'capital-banqueiro'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'capital-banqueiro.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
