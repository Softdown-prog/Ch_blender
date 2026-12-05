"""Render individual material reference spheres using the pinned Terrania studio."""
import hashlib
import json
import resource
import time
from pathlib import Path

import bpy
import kit
from PIL import Image, ImageDraw
from material_library import catalog, describe
from measure_swatches import measure, SIZE

OUT = Path("/out")


def main():
    start = time.monotonic()
    if bpy.app.version != (5, 3, 0):
        raise RuntimeError("Unexpected Blender version")
    entries = catalog()["entries"]
    if len(entries) != 18:
        raise ValueError("Expected 18 reference materials for calibration V1")
    sheet = Image.new("RGB", (6*SIZE, 3*(SIZE+44)), (38,38,38))
    draw = ImageDraw.Draw(sheet)
    results = []
    for i, entry in enumerate(entries):
        item = describe(entry["id"])
        kit.reset()
        material = kit.materials({"materials": {"sample": item["spec"]}})["sample"]
        kit.sphere("sample", (0,0,1), (1,1,1), material, sub=5)
        kit.stage(3.2, 1.0)
        scene = kit.sc
        scene.render.threads_mode = "FIXED"
        scene.render.threads = 2
        scene.cycles.seed = kit.STUDIO["render"]["randomSeed"]
        scene.cycles.samples = 32
        scene.render.resolution_x = scene.render.resolution_y = SIZE
        scene.render.resolution_percentage = 100
        scene.view_settings.view_transform = kit.STUDIO["render"]["viewTransform"]
        if scene.view_settings.view_transform != "AgX" or not scene.cycles.use_denoising or scene.cycles.denoiser != "OPENIMAGEDENOISE":
            raise RuntimeError("Canonical color pipeline unavailable")
        file = OUT / (item["id"] + ".png")
        scene.render.filepath = str(file)
        bpy.ops.render.render(write_still=True)
        metrics = measure(file)
        results.append({"id": item["id"], "kind": item["spec"]["kind"], "status": item["status"],
                        "inputSwatchSRGB": item["inputSwatchSRGB"], "measured": metrics})
        x, y = (i%6)*SIZE, (i//6)*(SIZE+44)
        with Image.open(file) as png:
            sheet.paste(png, (x,y), png)
        draw.text((x+8,y+SIZE+2), item["id"], fill="white")
        draw.text((x+8,y+SIZE+19), "median " + metrics["medianRGB"], fill="white")
    sheet.save(OUT / "comparison.png")
    report = {"contract":"CH_TERRANIA_MATERIAL_CALIBRATION_V1","status":"pass",
              "profile":"terrania","blender":bpy.app.version_string,"studio":kit.STUDIO["id"],
              "geometry":"unit ico sphere, center z=1, ortho box 3.2",
              "resolution":[SIZE,SIZE],"samples":32,"threads":2,"viewTransform":"AgX",
              "measurement":"encoded PNG RGB, alpha >=250; not inverse AgX or target albedo",
              "materials":results,"seconds":round(time.monotonic()-start,3),
              "processPeakRSSMiB":round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,2),
              "comparisonSha256":hashlib.sha256((OUT/"comparison.png").read_bytes()).hexdigest(),
              "promotion":"reference-only"}
    (OUT/"calibration.json").write_text(json.dumps(report,indent=2)+"\n")
    print("CH_MATERIAL_CALIBRATION "+json.dumps({"status":"pass","count":len(results),
          "seconds":report["seconds"],"rssMiB":report["processPeakRSSMiB"],
          "colors":{m["id"]:m["measured"]["medianRGB"] for m in results}},separators=(",",":")),flush=True)


if __name__ == "__main__":
    main()
