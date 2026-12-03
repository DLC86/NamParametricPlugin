# Shared A2 playback runtime

PNAM Player main and ParaNAM Trainer Compare share this runtime and its pinned parametric NAM Core. The core provides native FiLMA2, A2 SIMD, mutable weights and sample-wise smoothing. Host calibration, switch ordering, linear output gain and the 100 ms control/ramp policy are preserved. Generic WaveNet uses the preallocated GEMM delta patch. NAM_DISABLE_A2_TURBO=1 disables SIMD dispatch, not model support. No separate Compare DSP branch is required.
