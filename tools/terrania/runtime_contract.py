"""Validate explicit V1 (8x3) or V2 candidate (8x4) runtime sheets, not experimental CH atlases."""
import hashlib
import math
from pathlib import Path
# Published Terrania's ADR 0237 kept V1 recipe/studio IDs, but changed the atlas.
# Layout is therefore explicit, never inferred from PNG dimensions or recipe ID.
VIEWS_V1 = ("front", "back", "side")
VIEWS_V2 = ("front", "back", "side", "west")
V1_MAX_BYTES = 250000
V2_MAX_BYTES = 350000  # provisional candidate budget; not permission to publish


def sheet_layout(version):
    if type(version) is not int or version not in (1, 2):
        raise ValueError("Unsupported explicit layout version")
    return (VIEWS_V1,V1_MAX_BYTES) if version==1 else (VIEWS_V2,V2_MAX_BYTES)


def validate_recipe(recipe):
    if recipe.get('contract') != 'TERRANIA_CREATURE_RECIPE_V1' or recipe.get('studioPreset') != 'TERRANIA_CREATURE_STUDIO_V1':
        raise ValueError('Wrong Terrania recipe/studio')
    reg = recipe['registry']
    cell, ppu = reg['cell'], reg['pxPerUnit']
    if type(cell) is not int or not 64 <= cell <= 256 or not 0 < ppu <= 4:
        raise ValueError('Invalid runtime scale')
    box, z = recipe['stage']['box'], recipe['stage']['targetZ']
    if not math.isfinite(box) or box <= 0 or not math.isfinite(z):
        raise ValueError('Invalid camera stage')
    if (reg['footX'], reg['footY']) != (round(cell / 2), round(cell * (.5 + z * math.cos(math.radians(28)) / box))):
        raise ValueError('Pivot differs from canonical camera')
    if not cell / 2 < reg['footY'] < cell or not -reg['footY'] / ppu <= reg['barY'] < -20 or not 6 <= reg['shadowRadius'] <= 40:
        raise ValueError('Invalid registry geometry')
    if recipe['render']['resolution'] != 3 * cell or recipe['render']['samples'] < 32:
        raise ValueError('Invalid production resolution/samples')
    if abs(recipe['scale']['growth'] - cell / ppu / (box * 10)) >= .01:
        raise ValueError('Growth mismatch')
    return reg


def check(recipe, sheet, layout_version=1):
    from PIL import Image
    views,budget = sheet_layout(layout_version)
    rows = len(views)
    cell = validate_recipe(recipe)['cell']
    path = Path(sheet)
    if path.stat().st_size > budget:
        raise ValueError('Sheet exceeds studio budget')
    raw = path.read_bytes()
    if len(raw) > budget:
        raise ValueError('Sheet exceeds studio budget')
    with Image.open(path) as image:
        if image.format != 'PNG' or image.mode != 'RGBA' or image.size != (8 * cell, rows * cell):
            raise ValueError(f'Expected RGBA PNG, 8 columns by {rows} rows')
        for row in range(rows):
            for col in range(8):
                alpha = image.crop((col*cell,row*cell,(col+1)*cell,(row+1)*cell)).getchannel('A')
                bounds = alpha.getbbox()
                if not bounds or bounds[0] == 0 or bounds[1] == 0 or bounds[2] == cell or bounds[3] == cell:
                    raise ValueError(f'Empty or cropped cell {row}:{col}')
    result = {'status':'candidate', 'bytes':len(raw), 'sha256':hashlib.sha256(raw).hexdigest(), 'size':[8*cell,rows*cell], 'poses':8*rows}
    if layout_version == 2:
        result.update(layoutVersion=2, rows=rows, maxBytes=budget, budgetStatus='provisional', views=list(views))
    return result
