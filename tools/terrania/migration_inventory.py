"""Read-only inventory of a pinned Terrania checkout. Published sheets are not full-bake evidence."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from PIL import Image

GAME_SHEET_BYTES = 250 * 1024
GAME_TOTAL_BYTES = 12 * 1024 * 1024
CH_CANDIDATE_BYTES = 350000
CH_CANDIDATE_TOTAL_BYTES = 16 * 1024 * 1024


def inventory(root):
    pngs = {p.stem: p for p in (root / "public/creatures").glob("*.png")}
    recipes = {p.name.removesuffix(".recipe.json"): p for p in
               (root / "scripts/sprites3d/recipes").glob("*.recipe.json")}
    source = (root / "src/render/creatures/shared/creatureSprites.ts").read_text()
    registered = set(re.findall(r'^\s*"([a-z0-9-]+)":\s*\{\s*sheet:', source, re.M))
    if not pngs or set(pngs) != set(recipes) or set(pngs) != registered:
        raise ValueError("Published sheets, recipes and registry differ")
    entries = []
    for asset, path in sorted(pngs.items()):
        recipe = json.loads(recipes[asset].read_text())
        if recipe["assetId"] != asset:
            raise ValueError("Recipe ID mismatch: " + asset)
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        cell = recipe["registry"]["cell"]
        stamp = recipe["outputs"]
        with Image.open(path) as im:
            im.load()
            if (im.format != "PNG" or im.size != (8*cell,4*cell)
                    or stamp["sha256"] != digest or stamp["bytes"] != len(raw)
                    or [stamp["width"],stamp["height"]] != list(im.size)
                    or stamp["sheet"] != f"public/creatures/{asset}.png"):
                raise ValueError("Invalid published layout or stamp: " + asset)
            alpha = im.convert("RGBA").getchannel("A")
            issues = []
            for row in range(4):
                for col in range(8):
                    box = alpha.crop((col*cell,row*cell,(col+1)*cell,(row+1)*cell)).getbbox()
                    if not box or 0 in box[:2] or cell in box[2:]:
                        issues.append([row,col])
            entries.append({"assetId":asset,"region":recipe["region"],"cell":cell,
                "bytes":len(raw),"sha256":digest,"mode":im.mode,"rgbaDecodedBytes":128*cell*cell,
                "cellsWithEmptyOrEdgeAlpha":issues,"legacyModel":recipe["model"].get("legacy",False),
                "withinGameSheetBudget":len(raw)<=GAME_SHEET_BYTES,
                "fullBakeEvidence":"not-established-by-published-sheet"})
    total = sum(e["bytes"] for e in entries)
    return {"contract":"CH_TERRANIA_MIGRATION_INVENTORY_V1","publishedCount":len(entries),
        "publishedBytes":total,"decodedRGBABytes":sum(e["rgbaDecodedBytes"] for e in entries),
        "largestPublished":max(entries,key=lambda e:e["bytes"])["assetId"],
        "gameLimits":{"sheetBytes":GAME_SHEET_BYTES,"totalBytes":GAME_TOTAL_BYTES},
        "candidateProposal":{"sheetBytes":CH_CANDIDATE_BYTES,"totalBytes":CH_CANDIDATE_TOTAL_BYTES,
            "worstCaseExistingCountBytes":len(entries)*CH_CANDIDATE_BYTES,"status":"provisional"},
        "withinGameTotalBudget":total<=GAME_TOTAL_BYTES,"entries":entries,
        "promotion":"candidate-not-approved"}


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    result=inventory(a.root)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2)+"\n")
    print("CH_V2_INVENTORY "+json.dumps({k:v for k,v in result.items() if k!="entries"},separators=(",",":")))
