# PNAM Player 0.5.6

## New model support

- Native playback of **Faverooo ParametricNAM v1** (`format: "pnam"`, `version: 1`) models from [ParametricNAM-Training](https://github.com/Faverooo/ParametricNAM-Training). Uses the original A1 WaveNet with per-layer linear FiLM; no conversion or retraining is required.
- Original physical control ranges, defaults and model-domain mappings are retained. The optional exported `output_trim_db` is honored in Auto output mode; Raw bypasses the trim. Controls update between audio blocks without a hypernetwork weight ramp. These models have a fixed size and do not support static NAM export.
- Native **FiLMA2 Linear and Neural** playback, including single-size and parametric Full/Lite models. Static NAM export for supported FiLMA2 models uses the shared native baking implementation.

## DSP performance and consistency

- Shared optimized A2 SIMD runtime for HyperA2 and FiLMA2, including mutable weights and sample-wise control transitions; optimized stationary and moving-control kernels and platform fallback.
- Uses the same native core as ParaNAM Trainer's Compare playback, reducing implementation differences between the trainer and player.
- Retains the existing 100 ms update and 100 ms linear smoothing behavior for supported HyperWaveNet/HyperA2 controls. Existing NAM/PNAM formats, calibration, IR processing and independent linear output-volume control remain supported.

## Fixes and verification

- Corrected static export with Linear Volume: synchronize the exported WaveNet head scale with its serialized weight stream.
- Regression coverage for FiLMA2 and static exports, HyperA2 playback, control changes, IR normalization, and native Faverooo v1 control mapping, output trim and sample-level FiLM parity.

Special thanks to **[Mihir Shrivastava](https://github.com/MihirShrivastav)**, author of [nam-runtime-x86-turbo (namturbo)](https://github.com/MihirShrivastav/nam-runtime-x86-turbo) (MIT), whose SIMD frame tiling and time-lane layout inspired the A2 optimizations in this release. Thanks also to **Faverooo** for the reference trainer and core implementation, and to **Mike Oliphant** for NeuralAudio's multi-frame convolution work.

## Packages

Windows x64 VST3 and Standalone; macOS universal (Intel and Apple Silicon) VST3, AU and Standalone; Linux x86_64 VST3 and Standalone. Windows/macOS binaries are unsigned and not notarized.

**Full changelog:** https://github.com/DLC86/NamParametricPlugin/compare/v0.5.5...v0.5.6
