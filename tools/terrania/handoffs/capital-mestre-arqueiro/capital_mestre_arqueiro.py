"""Morador capital-mestre-arqueiro (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#a8482a","beard":"#9a968a","cloak":"#3f5a34","hair":"#8d8a82","hairStyle":"short","height":1.08,"id":"capital-mestre-arqueiro","name":"Mestre Orlan","prop":"dagger","robe":"#3f5a34","skin":"#d2a77f","trim":"#c9a24e","width":0.98}')
os.environ["NPC_ID"] = 'capital-mestre-arqueiro'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'capital-mestre-arqueiro.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
