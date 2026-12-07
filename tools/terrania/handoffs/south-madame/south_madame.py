"""Morador south-madame (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#cdd45b","hair":"#30273b","hairStyle":"bun","hat":"scarf","hatColor":"#8bd450","height":1.1,"id":"south-madame","name":"Madame Víbora","prop":"lantern","robe":"#356a1f","skin":"#a5af80","skirt":"long","trim":"#8bd450","width":0.9}')
os.environ["NPC_ID"] = 'south-madame'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'south-madame.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
