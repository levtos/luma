# Claude bootstrap: luma

Follow the binding [working rules for agents](https://github.com/Levtos/control/blob/main/docs/workflow/working-rules.md),
the [Codex bootstrap](https://github.com/Levtos/control/blob/main/docs/workflow/codex-bootstrap.md)
and ADR 0002. The assignment is the GitHub Issue named by Benni; it states size and scope.

- Read the complete Issue, all comments and labels, then the Lastenheft sections it names (`docs/lastenheft-luma.md`) and the plan (`docs/umsetzungsplan-luma.md`).
- Luma is a Kaleido plugin: follow the Kaleido SDK (`levtos/kaleido`, `docs/plugin-sdk.md`) and principles G1–G7, K1–K22. Fixed `producer_id`: `kaleido.luma`.
- Luma only reads Prisma truths; it never writes to Prisma. A missing truth is reported on the Issue (G2), never worked around.
- Logic may be ported from `levtos/benni_light_policy` and `levtos/benni_scene_presets` (see the Übernahmematrix, Lastenheft §10). Do not change those repositories.
- Backend, code and identifiers in English; user interface in German (Du-Form).
- Never commit secrets, real entity IDs, device names, real media titles, images (except Luma's own `assets/logo.png`) or private data. Never call tools that return app options with secrets.
- Home Assistant stability comes first. Measured values are targets; gates check correctness and stability.
- Technical completion is not Live; Benni owns the Live gate. Luma is released in betas as the chain in #34 reaches them; every beta needs the run-through in `tests/e2e` to pass (plan §1).
