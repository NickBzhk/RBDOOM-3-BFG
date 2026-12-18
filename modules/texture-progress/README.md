# Texture compression progress

Configure with `-DRBDOOM_BATCH_TEXTURE_PROGRESS=ON` to reduce clock queries while building the image cache. The Apple Silicon package enables this option. Rebuild with it off (the default) to restore per-block progress checks. No additional libraries are required.

The scalar DXT encoder reports every 16 pixels. The engine still counts all of them, but checks whether the UI needs a refresh every 4096 pixels and at completion. This leaves the codec, quality settings, mip levels and cache format unchanged.

## Verification

Run `c++ -std=c++17 -fsyntax-only modules/texture-progress/test.cpp`. For a runtime comparison, use isolated copies of the same HD profile with empty generated image directories. Keep file lookup settings identical. Compare every relative filename and byte in the generated image trees, then reload a save. Include preload work before the map timer when evaluating a fresh install. Linux and Windows have not been tested.

## Measured on Apple Silicon

Compared two release builds on an M1 Mac with D3HDP Lite on Mars City, 960×540 windowed, Steam off and identical file lookup settings. Each run began with an empty generated image directory in an isolated profile. These single-run timings exclude the rest of application startup.

| Engine phase | Per-block checks | Batched checks |
| --- | ---: | ---: |
| Image preload before the map timer | 26.3 s | 5.4 s |
| Initial map load, including map image preload | 125.569 s | 27.375 s |

All 1,687 generated images had identical relative paths and byte contents. Both builds restored the same copied save. These results measure the cost of generating missing images. See [loose file lookup](../fast-lookup/README.md) for subsequent launches.
