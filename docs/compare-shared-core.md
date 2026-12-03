# Compare playback runtime

This branch is based on the Trainer's previous pinned playback runtime. It uses the same parametric A2 SIMD core revision as NeuralAudio PNAM, with native FiLMA2, mutable A2 weights and sample-wise smoothing. The original host calibration, switch ordering, output gain and 100 ms control/ramp policy are preserved. No architecture-specific source duplication. The generic WaveNet GEMM delta patch remains a build-time fallback. `NAM_DISABLE_A2_TURBO=1` disables SIMD dispatch, not model support.
