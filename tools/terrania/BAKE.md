# Terrania canonical bake — agent quick start

Profile `terrania` (bpy 5.3.0), not experimental `terrania_actor`.

Keep one model and recipe under `tools/terrania/handoffs/<asset-id>/`. Request a candidate via a NEW uniquely named `tools/terrania/bake_jobs/<job-id>.job.json`:

```json
{"contract":"CH_TERRANIA_BAKE_REQUEST_V1","profile":"terrania","jobId":"coral-crab.review.002","assetId":"coral-crab","kitCommit":"b14bdcdd94a40a6081cc00de6802f7dfd9397ea0"}
```

Validate before pushing: `python tools/terrania/bake_request.py --job-id coral-crab.review.002`. A push to main must add exactly one request; editing models/workflows does not launch an expensive bake. For a retry use workflow_dispatch with existing job_id. Do not enqueue historical jobs in bulk. The example is NOT a submitted job. Allowed kit commits are explicit in bake_request.py; verify a newer kit before adding its exact commit.

The generic workflow stages only the selected model, recipe, shared runner and canonical kit. It uses the existing digest, two CPU threads, 1536 MiB, no network in the render container. Full output in the artifact named after the job: PNG, 24 frames, full report, raw log, source hashes, exact image and kit reference. Success logs include only the compact summary; no Base64. Transfer real PNG bytes through artifact tooling or an explicit separate verified export (not yet generalized). Structural validation is not visual approval. No automatic promotion to the game or installation on VPS.

Historical evidence remains at [crab run 47539061672](https://github.com/Softdown-prog/Ch_blender/actions/runs/47539061672) and [serpent run 47545669786](https://github.com/Softdown-prog/Ch_blender/actions/runs/47545669786). Neither result is replaced by this refactor.

## Resultados compactos e transferência

Use a linha `CH_BAKE_RESULT` ou o resumo do workflow; contrato `CH_TERRANIA_BAKE_RESULT_V1`. Sucesso requer todas as etapas, manifesto conferido e artefato com ID e URL. Erros indicam etapa e código estável (por exemplo CH_BAKE_REQUEST_INVALID, CH_BAKE_HOST_CAPACITY, CH_BAKE_OOM, CH_BAKE_TIMEOUT, CH_BAKE_INTEGRITY, CH_BAKE_UPLOAD); cancelamento pode impedir a geração. Não confundir validação estrutural com aprovação visual. Baixe e extraia o ZIP em uma pasta nova e execute `python tools/terrania/bake_result.py check --root <pasta> --job <id> --asset <asset>` para verificar os bytes pelos hashes do relatório; o modo check confere o manifesto original sem sobrescrevê-lo; confiança na origem do artefato é necessária. Nunca publique bytes a partir de logs. O transporte verifica integridade, não autenticidade independente ou nova análise de pixels. A publicação entre repos ainda é manual.
