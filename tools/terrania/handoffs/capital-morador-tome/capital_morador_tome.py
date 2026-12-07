"""Morador capital-morador-tome (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#c08a3a","apron":"#a8794a","belly":1.1,"hair":"#4a3524","hairStyle":"short","height":0.94,"id":"capital-morador-tome","name":"Tomé","prop":"hammer","robe":"#7a5a3a","skin":"#dfb48a","trim":"#d9c9a0","width":1.12}')
os.environ["NPC_ID"] = 'capital-morador-tome'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'capital-morador-tome.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
