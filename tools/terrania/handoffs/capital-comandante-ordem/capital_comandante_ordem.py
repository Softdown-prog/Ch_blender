"""Morador capital-comandante-ordem (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#b04a3a","beard":"#6b5a48","cloak":"#b04a3a","hair":"#6b5a48","hairStyle":"short","height":1.12,"id":"capital-comandante-ordem","name":"Comandante Aldren","pauldrons":true,"prop":"scales","robe":"#4f6b78","skin":"#d6ab84","trim":"#d4ddd1","width":1.12}')
os.environ["NPC_ID"] = 'capital-comandante-ordem'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'capital-comandante-ordem.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
