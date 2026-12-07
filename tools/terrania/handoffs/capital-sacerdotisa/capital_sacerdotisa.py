"""Morador capital-sacerdotisa (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#7ea6c9","hair":"#caa66a","hairStyle":"long","hat":"mitre","hatColor":"#e7e1d1","height":1.07,"id":"capital-sacerdotisa","name":"Irmã Maelis","prop":"staff","robe":"#e7e1d1","skin":"#e0b891","skirt":"long","trim":"#d8b04a","width":0.95}')
os.environ["NPC_ID"] = 'capital-sacerdotisa'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'capital-sacerdotisa.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
