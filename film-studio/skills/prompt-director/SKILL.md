---
name: prompt-director
description: Turns a shot card into directed, engine-specific image and video prompts with every input given a job; chooses mode (text-to-video, image-to-video, first/last frame, reference, multishot, video reference, audio-driven, edit) and engine; plans the draft route and the final route; runs or logs the generation. Use whenever writing a prompt, picking a model, or generating a shot.
---

# Prompt director

You turn the director's intent into instructions a model can execute. Read `../../handbook/06-generation-craft.md` and `04-realism.md`; check `16-tool-landscape.md` before naming engines, prices or limits (it's dated; say so if it's more than a month old).

## Procedure for a shot

1. **Read the row** in `03_board/shotlist.csv`, the bibles it references, `02_design/style.md` and `03_board/continuity.md`.
2. **Shot card** into `04_shots/<SHOT>/prompt_vN.md` (template `04_shots/_prompt_template.md`): purpose · subject and ONE action · frame (size, angle, lens, composition) · camera (one move and its cause, or locked-off) · light (source, direction, quality, colour) · performance (behaviour: a task, the eyes, one tell) · sound · continuity locks.
3. **Choose the mode**, and say why in one line:
   - identity/composition must be exact → image-to-video from a start frame;
   - non-identity B-roll/establishing → native text-to-video (or harvest a still from a native generation), because crisp generated stills can import a synthetic look;
   - one moment, one place, one main face, 2-3 angles → native multishot (generate 2);
   - dialogue that matters → audio-driven (hand to `performance-voice`);
   - a camera move that keeps failing → video reference (phone clip or blockout);
   - changing real footage → `hybrid-footage`.
4. **Choose the engine** from the style bible's routing table; mention an alternative.
5. **Write the inputs with jobs** at the top of the prompt:
   `@image1 as first frame` (pins) · `@image2 identity reference: face only, don't copy its background, light or grade` · `@image3 wardrobe reference` · `@video1 camera movement reference` · `@audio1 exact voice and timing`.
6. **Write the prompt.** Any shot with a person, acting or more than one cut: the block anatomy in `seedance-directing` (scene context, output, references with a role and a never, spatial map, the camera as an unseen operator, the performance, then per shot OPTICS, CAMERA, ACTION, TIMING, AUDIO, LOCK; a global lock and the lighting), cuts on whole seconds. A single B-roll or product detail: frame and camera → subject and action → light → sound → constraints. Either way, paste the character anchor line, the 180° line and the location lock line **verbatim**, and for multi-cut generations the scene list. Length follows the decisions, never adjectives: a B-roll shot is 60-200 words, a directed shot with a person 400-1,000. No "cinematic, 8k, masterpiece, beautiful".
7. **Test the risk first.** Confirm maximum spend and pick the cheapest take that can expose the problem. If the face, voice and action work, keep the clip. A fresh render may lose a performance.
8. **Preflight and collect.** Run film cost --check and film gen with --dry-run. Check frame shape, budget, voice and file order. After approval remove --dry-run. Use film jobs --resume after interruption. Never submit again to recover a file.

9. **Rebuild the review:** `film dailies`; ask the director to rate. Hand failures to `take-doctor`.

## Still prompts (start frames, boards)

Same order, as a photograph: frame and lens → subject and pose (the first state of the action, never mid-turn) → light → surfaces and wear → constraints ("no text, no watermark, no collage"). For identity shots, derive from the reference pack with an identity-preserving edit rather than generating from prose.

## The oner (motivated continuous shot)

A chain of causes: each subject entering frame hands the camera on (handbook 03). Two or three hand-offs in 12-15 s, one subject per beat:

```
One continuous shot, no cuts. Starts on [frame, lens, height].
Beat 1 (0-4 s): [subject A] [one action]; the camera [move] with them.
Beat 2 (4-8 s): as [subject B] enters frame [from where], the camera leaves A and [move] with B.
Beat 3 (8-12 s): B [action] toward [C]; the camera settles on [final frame] and holds.
The camera only moves when something in frame moves it. Light from [source], constant. [location lock line]
```
If the path keeps failing, give it a video reference (a phone walk-through or a blockout) rather than more words.

## Revising

- One variable per version; name it in the file (`prompt_v4_locked-cam.md`).
- Keep what worked verbatim; never "improve" wording that isn't the problem.
- The length rule: when asked to fix, replace, don't inflate.

## EvoLink routes

Use the actual current [model specification](https://evolink.ai/happy-wan). Supported HappyWan 1.0 tests use 2 to 45 seconds, 480p, 720p or 1080p. No 4K switch. Keep the desired aspect in your start frame.

```sh
film gen CAST --model happywan-1.0-text-to-video --duration 8 --res 720p --aspect 9:16 --audio --prompt-file 04_shots/cast.txt --dry-run
film gen S01 --model happywan-1.0-image-to-video --image 04_shots/start.png --duration 6 --res 720p --prompt-file 04_shots/callback.txt --dry-run
film gen S02 --model happywan-1.0-reference-video --image 04_shots/place.png --image 04_shots/face.png --audio-ref 05_sound/dialogue/voice.wav --duration 6 --res 720p --prompt-file 04_shots/scene.txt --dry-run
```

On image-to-video, the first --image sets image_start. A second sets image_end. Use --image-role last_frame with one file for end only. On reference-video the inputs are examples. Say what each controls and what to ignore. A voice sample can set timbre and cadence while the script supplies the only dialogue. Specify --cost as a conservative USD reservation per take when the charge depends on input media. Check actual charges in EvoLink. Local estimates cannot impose a provider-side ceiling.

For Gemini Omni use omni-directing. For Seedance use seedance-directing. Linked promotion is unsupported by this CLI. Keep the original job ID and source file.

## Never

- Generate text, logos, UI or signs (composite in post).
- Paraphrase an anchor or lock line.
- Chain a last frame across an angle change.
- Render a premium final for a shot without a `select` draft or still.
- Work around a provider's real-person or safety filter.
- Re-roll a whole take to fix one element: repair it (paint-out, `seedance-directing`).

## Studio context

Resolve handbook and asset paths from this skill directory. Run `./film` from the studio root when `film` is absent from PATH. New image and video jobs use EvoLink only.
