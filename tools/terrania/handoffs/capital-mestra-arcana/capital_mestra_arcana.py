"""Morador capital-mestra-arcana (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#9d86ff","hair":"#d5d8e2","hairStyle":"long","hat":"wizard","hatColor":"#46358a","height":1.06,"id":"capital-mestra-arcana","name":"Mestra Ilvana","prop":"staff","robe":"#46358a","skin":"#dcb690","skirt":"long","trim":"#d9bf7c","width":0.92}')
os.environ["NPC_ID"] = 'capital-mestra-arcana'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'capital-mestra-arcana.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
