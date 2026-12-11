# Wireless CarPlay and Improved Android Auto

Wireless CarPlay and a steadier Android Auto.

A [NEMESIS](https://github.com/xwtk/hmg_nemesis) package (`id=projection.carplay-aa`) for the Gen5W head unit. Install it from the NEMESIS Package Store.

## Building

- Package zip: `python3 tools/make_nemesis_package.py <this folder> -o projection.carplay-aa.zip` from the NEMESIS repository.
- LivePatch packs (`files/porter/`) are made with the NEMESIS porter (`porter/`, `tools/porter.sh`). The stock head-unit
  apps they are made from belong to the manufacturer and are not published (`native/porter/` stays out of git).
- Not in git: `files/libCarPlayConverter.so`, built from `native/converter.c` by `.github/package-build.sh` (NDK r27d, API 21, then `native/livepatch/strip_gnu_dynamic.py`; CI and releases run it). Add it before packaging by hand.

## History

Moved out of [hmg_nemesis](https://github.com/xwtk/hmg_nemesis) (`NEMESIS Source/packages/projection.carplay-aa`) at commit `41ae0bc`, with its history. Older history
(before the `Sources/` to `NEMESIS Source/` move on 2026-11-15) is in that repository.

## License

AGPL-3.0: see `LICENSE` and `NOTICE.md`.
