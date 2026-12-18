# Loose file lookup

Configure with `-DRBDOOM_FAST_LOOKUP=ON` on macOS or Linux. The Apple Silicon package enables it. The source default is off. Windows keeps the existing Win32 path. The module uses system headers only. Set `fs_fastLookup 0` to use the original lookup and length checks, or rebuild with the option off to remove them.

A missing texture can cause probes for several extensions in each search path. Previously, a miss could request metadata for every sibling before comparing file names. The new read path checks the containing directory's case sensitivity when available. If the result is unknown or case-sensitive, it compares names first and checks only matching files. It follows regular-file symlinks and keeps exact matches first. It caches no directory contents. Newly opened regular files use their descriptor's size instead of seeking to the end and back. Archive priority and source timestamp validation remain unchanged.

## Verification

Use an isolated profile. Compare two separate launches on the same map with the same HD pack and an existing generated image cache. Use `+set fs_fastLookup 0` and `+set fs_fastLookup 1`. Compare the initial map timing, image counts, warnings and a same-map save restore. On a case-sensitive volume, test a mixed-case filename, an exact match alongside another case variant, a symlink to a regular file, a directory and a missing file. Linux and Windows have not been tested.

## Measured on Apple Silicon

On an M1 Mac, two launches of the same packaged build loaded Mars City with D3HDP Lite and an existing disk cache. The engine measured 11.034 seconds with fast lookup and 38.442 seconds without it (960×540 windowed, Steam off, one run per setting). Both processed 2,180 manifest images, loaded 4,257 images in the final stage and restored a copied save. A separate vanilla run took 4.152 seconds. The case-sensitive checks above passed on a temporary HFSX volume. For an empty cache, see [texture compression progress](../texture-progress/README.md).
