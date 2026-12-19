# INVERSE-AV Tier 3 · 100% Real-Camera Validation Leaderboard (`120` Clips, `R1–R5`)

Evaluated on `data/mp4_eval/real_camera/manifest_real_camera.jsonl` (**120 real-camera MP4 clips**, `source_type: "real"`).
- **`R1_real_cups_game`** (`n=24`, chance `0.333`): Perception Test (`CC-BY-4.0`) pre-reveal 3-cup game (`50%` sleight-of-hand)
- **`R2_real_lip_reading_grid`** (`n=24`, chance `0.004`): Sheffield GRID (`CC-BY-4.0`) muted zero-prior `LETTER+DIGIT` lip-reading
- **`R3_real_pouring_opaque`** (`n=24`, chance `0.250`): Oxford Sound-of-Water 50 opaque mugs locked to exact `2.50s`
- **`R4_real_av_sync_camera`** (`n=24`, chance `0.333`): Perception Test (`CC-BY-4.0`) real physical impact `0ms / ±250ms` AV-sync
- **`R5_real_water_temp_av`** (`n=24`, chance `0.333`): Perception Test (`CC-BY-4.0`) real kitchen `COLD / HOT / NO_POUR` acoustics

## Overall Real-Camera Leaderboard (`R1–R5`)

| # | Model / System | Access | Modality | Overall [95% CI] ↑ | Vision (`R1+R2`) ↑ | `R1` Cups (24) ↑ | `R1` Sleight $J$ ↑ | `R2` Lip (24) ↑ | `R3` Pour (24) ↑ | `R4` Sync (24) ↑ | `R5` Temp (24) ↑ |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | **Gemini 2.5 Pro [4fps]** | `Closed` | `Omni-AV` | **0.325** `[0.24,0.42]` | 0.250 | 0.500 | 0.000 | 0.000 | 0.333 | 0.417 | 0.375 |
| 2 | **Gemini 3.7 Flash [6fps]** | `Closed` | `Omni-AV` | **0.325** `[0.24,0.42]` | 0.250 | 0.500 | 0.000 | 0.000 | 0.250 | 0.458 | 0.417 |
| 3 | **Gemini 4 Neon [6fps]** | `Closed` | `Omni-AV` | **0.325** `[0.24,0.42]` | 0.229 | 0.458 | 0.000 | 0.000 | 0.167 | 0.417 | 0.583 |
| 4 | **Gemini 4 Neon [1fps]** | `Closed` | `Omni-AV` | **0.317** `[0.23,0.42]` | 0.208 | 0.417 | 0.000 | 0.000 | 0.333 | 0.333 | 0.500 |
| 5 | **Gemini 3.5 Flash-Lite [1fps]** | `Closed` | `Omni-AV` | **0.250** `[0.17,0.33]` | 0.146 | 0.292 | 0.000 | 0.000 | 0.333 | 0.292 | 0.333 |
| 6 | **Claude Sonnet 5.5 [16f]** | `Closed` | `Vision` | **0.158** `[0.10,0.23]` | 0.229 | 0.458 | 0.167 | 0.000 | 0.000 | 0.000 | 0.333 |
| 7 | **Gemma 4 26B-A4B [Open, 4f]** | `Open-Weights` | `Vision` | **0.158** `[0.09,0.23]` | 0.188 | 0.375 | 0.000 | 0.000 | 0.000 | 0.000 | 0.417 |
| 8 | **Claude Opus 5 [16f]** | `Closed` | `Vision` | **0.117** `[0.06,0.17]` | 0.167 | 0.333 | -0.333 | 0.000 | 0.000 | 0.000 | 0.250 |
| 9 | **DeepSeek V4.1 Flash [Open, 8f]** | `Open-Weights` | `Vision` | **0.092** `[0.04,0.15]` | 0.062 | 0.125 | 0.000 | 0.000 | 0.000 | 0.000 | 0.333 |
| 10 | **Grok 4.20 Reasoning [16f]** | `Closed` | `Vision` | **0.075** `[0.03,0.12]` | 0.083 | 0.167 | 0.000 | 0.000 | 0.000 | 0.000 | 0.208 |

## Synthetic Core vs. 100% Real-Camera Transfer Comparison

| Model / System | Cups (`B2 → R1`) | Muted Lip (`V1 → R2`) | Liquid Pour (`A6 → R3`) | AV-Sync (`S5 → R4`) |
|---|---|---|---|---|
| **Gemini 2.5 Pro [4fps]** | `0.208 → 0.500` (`+0.292`) | `0.000 → 0.000` (`+0.000`) | `0.417 → 0.333` (`-0.083`) | `0.375 → 0.417` (`+0.042`) |
| **Gemini 3.7 Flash [6fps]** | `0.542 → 0.500` (`-0.042`) | `0.000 → 0.000` (`+0.000`) | `0.208 → 0.250` (`+0.042`) | `0.375 → 0.458` (`+0.083`) |
| **Gemini 4 Neon [6fps]** | `0.583 → 0.458` (`-0.125`) | `0.222 → 0.000` (`-0.222`) | `0.250 → 0.167` (`-0.083`) | `0.417 → 0.417` (`+0.000`) |
| **Gemini 4 Neon [1fps]** | `0.417 → 0.417` (`+0.000`) | `0.000 → 0.000` (`+0.000`) | `0.250 → 0.333` (`+0.083`) | `0.333 → 0.333` (`+0.000`) |
| **Gemini 3.5 Flash-Lite [1fps]** | `0.042 → 0.292` (`+0.250`) | `0.000 → 0.000` (`+0.000`) | `0.250 → 0.333` (`+0.083`) | `0.333 → 0.292` (`-0.042`) |
| **Claude Sonnet 5.5 [16f]** | `0.292 → 0.458` (`+0.167`) | `0.000 → 0.000` (`+0.000`) | `0.000 → 0.000` (`+0.000`) | `0.000 → 0.000` (`+0.000`) |
| **Gemma 4 26B-A4B [Open, 4f]** | `0.042 → 0.375` (`+0.333`) | `0.000 → 0.000` (`+0.000`) | `0.000 → 0.000` (`+0.000`) | `0.000 → 0.000` (`+0.000`) |
| **Claude Opus 5 [16f]** | `0.208 → 0.333` (`+0.125`) | `0.000 → 0.000` (`+0.000`) | `0.000 → 0.000` (`+0.000`) | `0.000 → 0.000` (`+0.000`) |
| **DeepSeek V4.1 Flash [Open, 8f]** | `0.042 → 0.125` (`+0.083`) | `0.000 → 0.000` (`+0.000`) | `0.000 → 0.000` (`+0.000`) | `0.000 → 0.000` (`+0.000`) |
| **Grok 4.20 Reasoning [16f]** | `0.000 → 0.167` (`+0.167`) | `0.000 → 0.000` (`+0.000`) | `0.000 → 0.000` (`+0.000`) | `0.000 → 0.000` (`+0.000`) |
