"""Morador capital-morador-bento (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#b8a050","beard":"#3a2a1a","belly":1.3,"hair":"#3a2a1a","hairStyle":"bald","height":1.0,"id":"capital-morador-bento","name":"Bento","prop":"vial","robe":"#6a7a4a","skin":"#d6a982","trim":"#d8d0b0","width":1.12}')
os.environ["NPC_ID"] = 'capital-morador-bento'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'capital-morador-bento.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
