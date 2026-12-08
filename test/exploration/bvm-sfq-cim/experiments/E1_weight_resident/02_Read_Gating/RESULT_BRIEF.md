# E1.02 run and artifact QA

All 16 JoSIM cases exited 0 with no model warning. Each reports 9,999 samples; every regenerated raw CSV matches the independent local preview byte-for-byte. The 4JJ and 5JJ variants record 25 and 30 signals respectively, plus time. Raw and HTML mechanical QA passed; no functional pulse-count or storage-integrity conclusion is asserted.

| Run | Expected SFQ (oracle) | Mechanical QA | Raw SHA-256 |
|---|---:|---|---|
| `E1_GATING_4JJ_W0_WL0_SE0_A01` | 0 | PASS | `f25b3fb2100ed1f4985c94e443f31f1814f986a9df6825b1c80b6411442bf01a` |
| `E1_GATING_4JJ_W0_WL0_SE1_A01` | 0 | PASS | `f3979b00f0c30a15b4e8f396d3e872cbcac175cf4ee6a4d75f84b7ef68bfe2be` |
| `E1_GATING_4JJ_W0_WL1_SE0_A01` | 0 | PASS | `28e00b85671902e470a8d1f16b3f5762162c514223bd38a4330152edacb57b0f` |
| `E1_GATING_4JJ_W0_WL1_SE1_A01` | 0 | PASS | `59723ba758e49b6e5c1bb9fa87b7af20082badea6ef10951dc7fa0129c6cc15b` |
| `E1_GATING_4JJ_W1_WL0_SE0_A01` | 0 | PASS | `8cb8325f579eaef97551fde6c6327355e256ee7c23aa7a8cb4a9481655e60b97` |
| `E1_GATING_4JJ_W1_WL0_SE1_A01` | 0 | PASS | `a13ace3a7d65676866d6c4c643f1479721ae62a0854edcbdab51b56bfc414b05` |
| `E1_GATING_4JJ_W1_WL1_SE0_A01` | 0 | PASS | `a7242c2610e64a0f85d4d14b9d7daa026f7b91a25cd239ba8219a2958e0390e3` |
| `E1_GATING_4JJ_W1_WL1_SE1_A01` | 1 | PASS | `4618435b068dc02d40acb66f8a220f49e75cc1dde38c9bc6c8371f7024b4606e` |
| `E1_GATING_5JJ_W0_WL0_SE0_A01` | 0 | PASS | `84992fa16043f3a9827abb8578fdb1c3aa2d538be7611e8b105c48b6d0c7459c` |
| `E1_GATING_5JJ_W0_WL0_SE1_A01` | 0 | PASS | `0b7f11d8e54319c5344a5eba1239503a623790729aac8d6f7542c99294030712` |
| `E1_GATING_5JJ_W0_WL1_SE0_A01` | 0 | PASS | `a3530e307aacdb1c239b14ba516ebf6ffbc26912baee5930cbd29a080b62f08f` |
| `E1_GATING_5JJ_W0_WL1_SE1_A01` | 0 | PASS | `ede12cedc370f861ad24261730345489640c1ac30a16cf58d44b7ba2e925ab86` |
| `E1_GATING_5JJ_W1_WL0_SE0_A01` | 0 | PASS | `0eda587a4ae4ffb3d74ed99d3d070495a9b20c697b15661bb082c2e07e712367` |
| `E1_GATING_5JJ_W1_WL0_SE1_A01` | 0 | PASS | `6b8dffcd12872df01b6429c334b5db2b9c912db9093f608c502c0d6530472bb8` |
| `E1_GATING_5JJ_W1_WL1_SE0_A01` | 0 | PASS | `7619af76e97edd8f0bcc3e5528c3029f037cf3b933f876b692624b15b834f2c5` |
| `E1_GATING_5JJ_W1_WL1_SE1_A01` | 1 | PASS | `c8f94aa137b281bedfda4ab470421b45164e21ff7f2d1053e1d6cf08f721647f` |
