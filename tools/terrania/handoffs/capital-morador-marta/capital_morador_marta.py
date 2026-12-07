"""Morador capital-morador-marta (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#d8b04a","hair":"#5a3a28","hairStyle":"short","hat":"cap","hatColor":"#2f5fa8","height":1.0,"id":"capital-morador-marta","name":"Marta","prop":"dagger","robe":"#2f5fa8","skin":"#d9ab84","trim":"#d8d8de","width":1.04}')
os.environ["NPC_ID"] = 'capital-morador-marta'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'capital-morador-marta.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
