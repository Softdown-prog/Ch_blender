"""Morador travel-south (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#cdd45b","cloak":"#8a3b5c","hair":"#2d1f1a","hairStyle":"long","hat":"scarf","hatColor":"#e0a24a","height":1.02,"id":"travel-south","name":"Zafira, Condutora dos Ermos","prop":"lantern","robe":"#8a3b5c","skin":"#c99a6c","skirt":"long","trim":"#e0a24a","width":0.92}')
os.environ["NPC_ID"] = 'travel-south'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'travel-south.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
