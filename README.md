# PROJECT 500C — Magic Lantern 500D Cinema Edition

Experimental Canon EOS 500D (firmware 1.1.1) cinema-oriented software enhancement. Goals: reliable RAW acquisition, cinematic monitoring and color matching with BMPCC4K in DaVinci Resolve.

**Status: research only. No validated camera binaries. Do not install experimental builds.**

### Where to start

Review the pinned upstream revision and the synthetic CI results first. Synthetic timing measurements cannot establish camera compatibility. Keep experiments off camera hardware.
[Selected changes](./docs/project-tour/changes.md)

## Baseline
Upstream: https://github.com/reticulatedpines/magiclantern_simplified
Pinned revision: `142472e95054d73640f50789ac0fd66325499d82`.
Target: `platform/500D.111` (ARMv5TE).

Run `bash scripts/fetch-upstream.sh` to obtain the exact source revision with Git history. Follow upstream CONTRIBUTING.md and developer guide for build prerequisites, then run `make -C upstream/platform/500D.111`.

## Licensing
Independent original host tools and documentation: Apache-2.0. Magic Lantern and derivative firmware retain upstream GPLv2 terms and notices. No proprietary BRAW encoder is included.

See [roadmap](docs/ROADMAP.md).
