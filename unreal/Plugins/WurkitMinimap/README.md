# WurkitMinimap plugin

Max's corner minimap and quick-jump, as a runtime plugin so it drops into Bridget's project without
editing her `.umap`, `.uasset` or project files. Hook surface and behaviour: see
`../../Content/Minimap/README.md`.

Files:

- `Public/WurkitMinimapTypes.h` — the contract payloads and typed errors.
- `Public/WurkitMinimapJson.h` — parses `GET /v1/floor` and office/room objects.
- `Public/WurkitMinimapProjection.h` — world-to-map maths, north up, shape kept.
- `Public/WurkitMinimapSubsystem.h` — state, actor lookup, floor picking, jump requests.
- `Public/WurkitMinimapWidget.h`, `Public/WurkitMinimapPainter.h` — the corner UI.

Enable the plugin in the project's `.uproject`, then bind `OnJumpRequested` on
`UWurkitMinimapSubsystem` and call `OpenMinimap()`.
