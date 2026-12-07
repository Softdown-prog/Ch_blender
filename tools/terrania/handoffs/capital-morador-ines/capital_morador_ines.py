"""Morador capital-morador-ines (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#e86a8a","hair":"#2a1a14","hairStyle":"long","height":1.02,"id":"capital-morador-ines","name":"Inês","prop":"lantern","robe":"#a8523a","skin":"#e8c09a","skirt":"long","trim":"#f6e3b0","width":0.92}')
os.environ["NPC_ID"] = 'capital-morador-ines'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'capital-morador-ines.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
