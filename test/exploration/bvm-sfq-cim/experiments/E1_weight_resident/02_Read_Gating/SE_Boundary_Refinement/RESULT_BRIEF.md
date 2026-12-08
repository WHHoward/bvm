# SE boundary refinement mechanical QA

All 14 runs exited 0 without model warnings. Each has 9,999 samples and 25 signals plus time; existing res.html channels and QA are unchanged. 92.5 uA is preserved in the input and rendered stimulus in four distinct cases. No observed SFQ classification or operating interval is reported.

| Group | SE (uA) | W | WL read | Expected SFQ (oracle only) | Run | Raw SHA-256 |
|---|---:|---:|---:|---:|---|---|
| A | 85 | 1 | 1 | 1 | E1_GATING_4JJ_W1_WL1_SE1_WLA100_SEA85_A01 | 9fd7a6715e997ca658d2a4e410f947e2cd47c5513a34ceea211ea35bb8b234a1 |
| A | 87 | 1 | 1 | 1 | E1_GATING_4JJ_W1_WL1_SE1_WLA100_SEA87_A01 | 9fba1c680f5e8ce9f40606b22130572fe067021bc6078e7baad50f955121f0f5 |
| A | 88 | 1 | 1 | 1 | E1_GATING_4JJ_W1_WL1_SE1_WLA100_SEA88_A01 | 6c97adc1f2fab736fccb0e0caf194b49209449b296f1b494e8080f61f1aff6ff |
| A | 89 | 1 | 1 | 1 | E1_GATING_4JJ_W1_WL1_SE1_WLA100_SEA89_A01 | a9bef4c97a9675c3d5172026ae47dcc3dade22113e56253b6846c8d94440e5f3 |
| B | 96 | 1 | 0 | 0 | E1_GATING_4JJ_W1_WL0_SE1_WLA100_SEA96_A01 | 34eb27ac881adc61de8ae004f5e3005fd251c7dbe8742fadea9a212bed98a0b2 |
| B | 97 | 1 | 0 | 0 | E1_GATING_4JJ_W1_WL0_SE1_WLA100_SEA97_A01 | 80bca744a82f5919c6e2d2839077a1a6da7627a9463d5f5c73cf3b136a181c30 |
| B | 98 | 1 | 0 | 0 | E1_GATING_4JJ_W1_WL0_SE1_WLA100_SEA98_A01 | 77dc424d5954c467aef5859e7b189908151c3f33e4a6e07d688b62132d8886e5 |
| B | 99 | 1 | 0 | 0 | E1_GATING_4JJ_W1_WL0_SE1_WLA100_SEA99_A01 | 7f873b986950e912470662614cb15e88631a0e3b18e3bf67494601c5d7fcbf65 |
| C | 92.5 | 0 | 0 | 0 | E1_GATING_4JJ_W0_WL0_SE1_WLA100_SEA92p5_A01 | 90e9e5c7b97cf3b12c161a77a6b3b4a79c1eb64f3e248389910e279f9757f681 |
| C | 92.5 | 0 | 1 | 0 | E1_GATING_4JJ_W0_WL1_SE1_WLA100_SEA92p5_A01 | e142b70df66ba697adba428db9985870f8bb53036584bc39221ce11af0212c1d |
| C | 92.5 | 1 | 0 | 0 | E1_GATING_4JJ_W1_WL0_SE1_WLA100_SEA92p5_A01 | bd53da0f4fa1a0dbad7037ac71633517f713d389bf2e28f5748e92d8bd5ec7a7 |
| C | 92.5 | 1 | 1 | 1 | E1_GATING_4JJ_W1_WL1_SE1_WLA100_SEA92p5_A01 | 158f8c069dcded9f53d63c6126ca6ea74b2aa9de3ad06f603bdc4e321d1dfc27 |
| D | 90 | 0 | 0 | 0 | E1_GATING_4JJ_W0_WL0_SE1_WLA100_SEA90_A01 | 4dd4d41c0d9fef306fea4442504d415b15b13945917f7fcdc92e5cafadad7df0 |
| D | 95 | 0 | 0 | 0 | E1_GATING_4JJ_W0_WL0_SE1_WLA100_SEA95_A01 | 0c18e509d0f16f91f3cf3ffa322aa3c6b356f51112ba9dfe4b0ab0a33faa7ac8 |
