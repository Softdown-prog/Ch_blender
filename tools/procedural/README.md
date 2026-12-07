# Procedural conversion — experimental V1

Goal: use existing procedural code as the source of truth, instead of requiring an agent to describe the original art manually. The adapter extracts observations; the planner proposes reusable asset roles and placement. Neither makes artistic claims nor invokes Blender.

## First adapter: Terrania terrain

Run only against a trusted, clean, committed Terrania checkout, using Node 24. The adapter imports real project code (including its dependencies); this is not a sandbox. Do not pass arbitrary untrusted repositories or scripts.

From CH Blender's root:

```sh
node tools/procedural/sample-terrania.mts /path/to/Terrania 42 0,0 1,0 > /tmp/ch-observations.json
python tools/procedural/planner.py /tmp/ch-observations.json > /tmp/ch-plan.json
python -m unittest discover -s tools/procedural -p 'test_*.py'
```

The sample uses the actual getTile function, seed, revision and 16-by-16 tile chunks. Explicit selection only, maximum 16 chunks (4096 tiles) per batch; no historical render queue, no whole-world expansion. Plan groups instances by biome and semantic role, with tile coordinates and decoration value. The hash binds the observations, not independent proof of their authenticity. The plan is candidate-only.

## Remaining stages

1. Add an importer for each procedural family (terrain, buildings, vegetation, creature painters). Capture the original visual reference, not just semantic labels. Unknown properties stay unresolved rather than invented.
2. Map semantic roles and original visual references to parametric Blender recipes; preserve source units, footprint, palette and silhouettes. Use cheap proxies and reusable instances.
3. Compare source and proxy using geometry, colors, silhouettes and in-game scale; return compact evidence and image artifacts, no Base64. Only then submit a candidate through the existing project-specific preflight and approval gates.
4. Expose read-only compact plan/report discovery through the existing CLI/MCP after validation. No arbitrary execution endpoint, no automatic publication, no new render worker on the VPS without homologation.

V1 currently extracts terrain only; buildings, heights, materials, original pixels and 3D meshes are not yet resolved. Keep City Horizon and Terrania studio contracts separate.

## Experimental preview pilot

The CI samples the same eight explicit chunks of the pinned game. Chromium calls the actual terrain painter, preserving its 512×512 textures and hashes. Blender 5.3.0 uses those textures on flat tile meshes, with linked placeholder geometry for trees, rocks and glaciers. The eight patches are arranged in a review board (not geographically adjacent), with east +X and south -Y. One top view and one oblique view are generated. The worker regenerates the plan and compares scene placement against the observations; the report is not a visual similarity score or approval. Original terrain painter omits separate entity/building/prop layers. Height, artistic prop reconstruction, materials and full game composition remain unresolved. Isolated CPU-only container, no production queue or VPS changes.

## Ground visual diagnostics

The first successful render (run 47678570915) produced 2048 ground faces, 29 props, zero placement mismatches and two PNGs, still candidate-only. The next stage records actual top camera projection bounds per chunk and independently checks file hashes, dimensions and identity before comparing ground interior samples. The visual-review.png board aligns original terrain, top render and amplified RGB difference; dark gray pixels are excluded from the metric. Props and adjacent tiles are excluded. The JSON reports absolute channel differences in 8-bit RGB, not perceptual similarity or artistic approval; shared source textures make this a projection/texture-transfer diagnostic only. No thresholds promote artwork.

## Hero and terrain context review

Use the pinned experimental hero handoff (946a1319afb3ff0b8d12fcebf8a6e9fb2a178521) for Knight V2, Mage V3 and Druid V2. The archer is not included. Verify source sheet hashes and recipe frame order, extract south idle, and use the reported 2 sheet pixels per unit as a candidate 1:1 game pixel scale on a 32 px tile. Composite identical frames at deterministic separated walkable positions on three real chunks, both the original painter and registered Blender top view. Output hero-terrain-review.png and hero-terrain-report.json with silhouette bounds and local contour luminance contrast, no arbitrary approval thresholds. This is static context, not runtime integration, terrain art redesign or proof of visual compatibility; preserve the assets and masks, and do not promote automatically. Terrain and hero revisions are intentionally recorded separately.

## Migração regional em lotes (início)

A matriz CI produz candidatos independentes para Centro, Norte, Sul, Leste e Oeste, além do piloto original: oito chunks por lote, seed 842136, 2.048 faces por lote e no máximo dois jobs simultâneos. Coordenadas são amostras, não cobertura completa da região; os biomas efetivos vêm do gerador. Cada artefato inclui referência Canvas, top/oblíquo, inventário de geometria e auditoria. O piloto conserva a comparação histórica com três heróis; a escala atual de 70 px está em validação no PR Terrania #168. Estes candidatos ainda reutilizam as texturas de origem e não são assets de produção. A integração posterior deve preservar costuras, seed, colisão, orçamento e fallback; não congelar o mundo inteiro em PNGs de uma seed. Nenhuma publicação automática.

## Native ground-only handoff (experimental)

The review boards are not game textures. The batch workflow now also exports individual 512x512 RGB PNGs from a native orthographic Blender render of the original ground painter texture, without proxy props, at the pinned Terrania revision 28120c503172584a43865b7456f079f72b25e5a1. The manifest binds each file to its seed, chunk coordinate, source PNG hash and plan digest. A separate audit rejects dimensions, provenance, source border discrepancies (max 8 channel values), overall mean RGB error above 3 and files above 512 KiB; these are proposed pilot transfer gates, not artistic approval. Each regional package retains its original references and review boards. Border comparisons are against original borders, not a claim of seamless independent relief. Only exact seed/coordinates can consume a chunk; all other seeds/chunks need procedural fallback. No runtime loader, publication or substitution is performed by this workflow. Native exports still reuse the painter texture on a plane and are not independently designed 3D terrain. Failed batches are diagnostic only.
