# 16 · Tool landscape (as of 26 Sep 2026)

AI tools change monthly: between June and September 2026 the leaderboard top three turned over, Seedance 2.5 gained a draft mode and Sora's API closed. This is the one dated page in the handbook: every other chapter teaches the capability and workflow and points here for names, routes and prices. Re-verify it before each cohort with the 30-minute checklist at the end.

**Tags.** (verified Sep 2026): confirmed in the course research from code, repos, official docs or cross-checked figures. (studio-tested): our own productions. (reported): vendor, reseller or third-party claim. (verify before cohort): uncertain. Tables carry the tag in the last column.

## First choices

Use Codex for development, shot planning, audio and motion review. Use EvoLink for stills, edits and video generation. The current model catalogue and operation determine input roles and price. Use an approved screen test for cast and an image model for controlled look development. The following model comparisons are background, not additional subscriptions to install.

## 3. Character consistency

| Approach | Use when | Tools | Notes | Confidence |
|---|---|---|---|---|
| Reference pack + multi-reference (**default**) | Fictional characters in a short or an ad | 3-image sheet (3/4 face close-up, headless full body front, full body back) plus a text descriptor; GPT Image 2/2.5, Nano Banana, Seedream 5 | Field routing, Aug 2026: faces to Nano Banana 2, wardrobe to GPT Image 2, creatures to Seedream 5, locations to Higgsfield Soul Cinema | reported |
| Higgsfield Soul ID | A recurring face across many stills in Higgsfield | Trains from 5-20 face photos in minutes, paid plan | Held identity through Kling multishot; drifted on wardrobe against GPT Image 2 (May 2026) | verified Sep 2026; studio-tested |
| Higgsfield Elements | Reusable @Character, @Location, @Prop | Cinema Studio 3.0: 9 images, 3 videos, 3 audio, 12 files max | | reported |
| LoRA or custom model | A consenting real face across hundreds of images; a very unusual design; an open pipeline | ai-toolkit on FLUX.2 [klein] 4B or Qwen-Image; fal and Replicate trainers; Firefly Custom Models | Dataset curation is the real cost. Check the base model's licence | verified Sep 2026 (licences) |

## 4. Video generation

### Routing matrix by job

| Job | First choice | Alternatives | Why | Confidence |
|---|---|---|---|---|
| Performance test | HappyWan 1.0 or Gemini Omni 1.2 Flash via EvoLink | Judge dialogue and continuity in motion | Test per production |
| Photoreal close-ups | Seedance 2.5 at 1080p via Draft → Final | Seedance 2.0 4K; Veo 3.1 Standard; Gemini Omni 1.1 1080p; MiniMax H3 2K | Faces expose the 720p ceiling; Kling close-ups show eye flicker (studio-tested) | reported: A/B on day 1 |
| Dialogue, lip sync | Seedance 2.0/2.5 with the voice track as an audio reference | MiniMax H3 (audio refs, 11 languages incl. Arabic, claimed); Kling 3.0 (max 12-15 words per 5 s); Gemini Omni (no audio reference) | Your cast voice drives the mouth | studio-tested |
| Action, physics | Kling 3.0 Pro/4K with motion control | Gemini Omni 1.1; Wan 3.0; Veo 3.1 | Seedance 2.5 blurs in fast motion | reported |
| Product, ad shots | Veo 3.1 Standard, or Seedance 2.5 with product references and a localised edit | Kling 3.0 4K; Luma Ray 3.2 keyframes | Composite real logos and packshots in post | reported |
| Stylised, animation | Kling 3.0 or Seedance with style references | Midjourney video; LTX-2.5 or Wan 2.2 with a LoRA | Open models win for a trained house style | verify before cohort |
| Cheapest drafting | Seedance 2.5 Draft (480p, predicts the 1080p final) | H3 Max Turbo, then Regenerate to 2K; Veo 3.1 Lite; Omni 1.1 at 360p plus upscale; Ray 3.2 at 360p | Only Seedance Draft, H3 Regenerate and upscales carry a chosen take forward | verified Sep 2026 |
| Restyle real footage | Runway Aleph 2 | Luma Ray 3.2 Edit and Reframe; Seedance 2.5 edit; Kling 3.0 Omni V2V; Wan-Animate-2 (open) | Pick by how much of the plate must survive | verified Sep 2026 |
| Camera control | Kling 3.0 (camera control, 6-shot storyboard, motion control to 30 s) | Seedance 2.5 with a moving grey-box video reference; Cinema Studio presets; Ray 3.2 keyframes; first/last frame on Veo or Omni | A static floor plan is ignored; a moving blockout works (studio-tested) | reported |

### Per-engine notes

| Engine | What to know | Confidence |
|---|---|---|
| **Seedance 2.5** | 4-30 s; 480/720/1080p (no API 4K); up to 30 image, 10 video, 10 audio references; T2V, I2V, reference, edit, extend; always outputs audio. **Draft Mode (22 Sep 2026):** a 480p draft, then a 1080p final from the draft's task id, reusing prompt, references, seed, duration and ratio. Camera, blocking and motion carry; text, hands and crowd faces can change, so re-check them. Draft ids last 7 days. Weak on fast motion, two-hand work, and voice casting without an audio reference (reported) | verified Sep 2026 |
| **Seedance 2.0** | 4-15 s; the only Seedance 4K tier; up to 12 references; proven audio-reference dialogue; no draft mode | verified Sep 2026; studio-tested |
| **Kling 4** (EvoLink `kling-v4-*`) | 3-30 s; 720p, 1080p; text-, image- and reference-to-video; no sound; prompts up to 2,500 characters; in our screen-test comparison it followed a slow head turn and the casting brief closely and gave the sharpest face, but the scene cast from it looked polished next to Seedance's: Seedance 2.5 stays the casting default | verified Oct 2026 |
| **Kling 3.0 / Omni / Turbo** | 3-15 s; 720p, 1080p, 4K; multishot up to 6 shots per generation; native audio; motion control to 30 s; no seed, so every run is a re-roll | verified Sep 2026 |
| **Veo 3.1 / Fast / Lite** | 4-8 s; up to 4K (not Lite); 16:9 and 9:16. Fast and Lite are separate models: re-rolls, not drafts. Lip sync fades late in clips (studio-tested) | verified Sep 2026 |
| **Gemini Omni 1.1 Flash** (27 Aug 2026) | 3-10 s per call, chains to 40 s; 360p to 4K; first/last frame; edit, extend; no audio reference; 16:9 and 9:16 only; SynthID; non-deterministic | verified Sep 2026 |
| **MiniMax H3 / H3 Max** | H3: open weights (local use excluded in the US, EU, UK and South Korea), native 2K, stereo audio; Regenerate to 2K re-renders a chosen 768p take. H3 Max: fal's post-trained variant (1 Sep 2026), 480/768p, about 3 s to render 5 s, reads Blender playblasts as motion reference | verified Sep 2026 (specs); reported (quality) |
| **Wan 3.0** | API-only beta (Aug 2026); 2-30 s up to 1080p; top of the no-audio arena; weak lip sync and text; not open weights | reported |
| **LTX-2.3 / 2.5** | Open weights; 2.5 up to 4K with audio and LoRA training; LTX-2.3 3DREAL render-to-real LoRA (26 Jun 2026) | verified Sep 2026 |
| **Runway Aleph 2 / Gen-4.5 / Act-Two** | Aleph 2 (21 May 2026): restyle, relight, add or remove, new angle on 2-30 s of real footage. Gen-4.5 generates. Act-Two drives a character image from a performance video. Runway also hosts third-party models | verified Sep 2026 |
| **Luma Ray 3.2** | 5 or 10 s; up to 1080p; 21:9; keyframes (16 per clip per Luma's launch post, 2-64 in the API node: verify before cohort); Edit, Reframe, Extend; no native audio | verified Sep 2026 |

**Gone:** the Sora API closed on 24 Sep 2026; strip it from any skill or workflow that still names it. Veo 2 and 3.0 were deprecated in ComfyUI on 26 Aug 2026 (both verified Sep 2026). No evidence "Veo 4" exists. Midjourney video and Moonvalley Marey (verify before cohort).

### Leaderboards: taste signal only

Artificial Analysis Video Arena, text-to-video, snapshot from after 26 Aug, retrieved 26 Sep 2026 (reported):

| Rank | Without audio (Elo) | With audio (Elo) |
|---|---|---|
| 1 | Wan 3.0, 1335 | Gemini Omni Flash, 1233 |
| 2 | Gemini Omni Flash, 1332 | Wan 3.0, 1229 |
| 3 | MiniMax H3, 1302 | MiniMax H3 Max (fal), 1227 |
| 4 | HappyHorse 1.0, 1286 | MiniMax H3, 1220 |
| 5 | HappyHorse 1.1, 1272 | Seedance 2.0 720p, 1210 |

The top three sit within 33 Elo: a tie. Arena votes judge first impressions of short clips, not identity lock or lip sync.

## 5. Generation gateway

EvoLink is the only image and video gateway. Verify names, limits and prices before committing funds. Read prompt-director for HappyWan and the model-specific guides for Seedance and Omni. Keep the reference files and a local copy of every approved take.

## 6. Voice, lip sync, music, SFX

Workflows: handbook 07 (performance and dialogue) and 08 (sound). Rights: handbook 15.

| Need | Recommended | Alternatives | Notes | Confidence |
|---|---|---|---|---|
| Voices, dialogue | ElevenLabs Creator ($22/month, $11 first month): Eleven v3 audio tags, Voice Design, Text to Dialogue | Runway TTS | Starter ($6) is the commercial minimum; professional cloning from Creator; API WAV needs Pro | verified Sep 2026 |
| Re-voice, keep timing | ElevenLabs speech-to-speech | Runway speech-to-speech | Timing preserved 1:1, so lip sync holds | studio-tested |
| Lip-sync fix, localisation | sync-3 | LatentSync (open) | About $0.04-0.133/s by API; free tier | verified Sep 2026 |
| Performance capture | Runway Act-Two | Luma Ray 3.2 Modify; Wan-Animate-2 (open) | 3-30 s driving video | verified Sep 2026 |
| Music, client-safe | Library music; Adobe Firefly Generate Music (GA 20 Aug 2026); ElevenLabs Music v2.5 (11 Sep 2026; self-serve excludes film and TV) | Stable Audio 2.5/3.0; Lyria 3.5 (4 Sep 2026, ~$0.08 a song, SynthID) | | reported |
| Music, creative and social | Suno v6 (9 Sep 2026): Pro $10 (20 downloads a month), Premier $30 (60) | | New terms 3 Sep 2026; UMG and Sony complaint 18 Sep 2026 | verified Sep 2026 (terms); reported (prices, lawsuit) |
| SFX, ambience | ElevenLabs SFX v2 (0.5-30 s, seamless loops) | Firefly sound effects; libraries | MMAudio and ThinkSound are non-commercial | verified Sep 2026 |
| Transcripts | ElevenLabs Scribe | WhisperX (local, free) | | verified Sep 2026 |

## 7. Edit and finish

| Job | Recommended | Alternatives | Notes | Confidence |
|---|---|---|---|---|
| Rough cut, mix, captions, QC, delivery | `film` | | Frame-exact assembly from `06_edit/cut.txt` | studio-tested |
| Edit and grade | DaVinci Resolve (free or Studio) | Premiere Pro (Runway plugins for Adobe, 17 Sep 2026); CapCut | We run Resolve 20.x; whether 21 has shipped (verify before cohort) | reported |
| Titles, cards, animated text | HyperFrames (the `graphics` skill; Apache 2.0, Claude Code plugin `hyperframes@hyperframes`) | Remotion (official skills; Claude Code plugin since 16 Jul 2026; free up to three employees, then a paid company licence); editor titles | Text never lives in the generation. Transparent MOV renders go on each shape with `film overlay` | verified Sep 2026 (HyperFrames 0.8.81); studio-tested (Remotion) |
| Upscale locked clips | Topaz via Higgsfield `upscale_video` (about 4 credits a clip) or fal (~$0.08/s at 1080p) | Magnific (stills) | Desktop Topaz is subscription-only since Oct 2025 | studio-tested |
| Frame rate | Runway Enhance Frame Rate (17 Sep 2026) | Topaz | Interpolate only after picture lock | reported |

## 8. Previs

| Job | Recommended | Alternatives | Notes | Confidence |
|---|---|---|---|---|
| Boards | Nano Banana 3x3 grid | Cinema Studio grids; LTX Studio; Midjourney for mood | Panels are low-res: isolate and upscale | reported |
| 3D blocking | Blender 5.2 LTS with pre-built scenes, or driven by Claude through Blender MCP | Previs Pro; Unreal | A 24 fps playblast becomes the motion reference | verified Sep 2026 |
| Render-to-real | LTX-2.3 3DREAL (fal endpoint, open weights) | H3 / H3 Max reference-to-video; Seedance 2.5 with the playblast as video reference | Weeks old: re-test 7-10 days before the cohort. A controlled test showed H3 reads the blockout, unwanted foot shuffle included | reported |
| Virtual scouting | World Labs Marble; Tencent HY-World 2.0 (open, strong GPU) | | | verify before cohort |

## 9. Working in Codex

Use ./film from the studio. Keep .env private. Dry run first. Check the active model list and quote each batch. For credits and captions use editable layers. Use HyperFrames for graphics and local v2 for optional revision review. No media sharing without explicit permission.

## Drills

1. **Price your capstone (15 min).** From `03_board/generation_plan.md`, price every shot on two routes with the price table. Which route wins per shot, and why?
2. **Route five shots (15 min).** For five shots from your shot list, write the job, first choice, fallback and a one-line reason in the "strong" format above.
3. **Re-verify one row (10 min).** Pick one fact on this page, find the live source, and update the value, date and tag.
