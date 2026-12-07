"""Morador south-khemet (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#b97a2a","cloak":"#2f2a45","hair":"#b97a2a","hairStyle":"bald","hat":"turban","hatColor":"#e0a24a","height":1.12,"id":"south-khemet","name":"Sumo-Sacerdote Khemet","prop":"staff","robe":"#221a2b","skin":"#d3c3a0","skirt":"long","trim":"#e0a24a","width":1.1}')
os.environ["NPC_ID"] = 'south-khemet'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'south-khemet.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
