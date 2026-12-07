"""Morador south-gorrak (Terrania ADR 0256): invólucro do modelo paramétrico npc.py para o executor canônico V2."""
import json
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = json.loads('{"accent":"#e0a24a","hair":"#3a3833","hairStyle":"bald","head":0.95,"height":1.16,"id":"south-gorrak","name":"Gorrak, Senhor do Poço","pauldrons":true,"prop":"staff","robe":"#5e2440","skin":"#6a8662","species":"orc","trim":"#b97a2a","width":1.38}')
os.environ["NPC_ID"] = 'south-gorrak'
os.environ["NPC_ENTRY"] = json.dumps(ENTRY)
os.environ["NPC_RECIPE"] = os.path.join(HERE, "recipes", 'south-gorrak.recipe.json')
runpy.run_path(os.path.join(HERE, "npc.py"), run_name="__main__")
