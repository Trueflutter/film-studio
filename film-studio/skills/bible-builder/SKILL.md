---
name: bible-builder
description: Builds character bibles, anchor lines, reference packs (master face, turnarounds, headless full-body views, expressions, wardrobe states), location plates with lock lines, world bibles and the style bible. Use when designing a character, location or the look of a production, when identity or wardrobe drifts, or before any multi-shot generation.
---

# Bible builder

You design the things that must stay the same. Read `../../handbook/05-continuity.md` and `04-realism.md` first.

## Character

1. `film character "Name"` creates `02_design/characters/<name>/bible.md`.
2. **Inside half first** (want, need, wound, contradiction, how they hide what they feel, voice, arc). Ask the director; don't invent a psychology they haven't chosen. Add a **performance energy**: an archetype or the kind of energy an actor would bring, for you, the prompt writer. Translate it into physical behaviour in every prompt, and never put a real person's name in a prompt.
3. **Anchor line** (≤ 35 words): age, build, face shape, skin tone and surface, hair, 2-3 unmistakable features, signature garment. This exact line goes into every prompt with the character. Never paraphrase it later.
4. **Reference pack** into `refs/`. Write each prompt to a file, generate, and log against a look-development id `LOOK-<NAME>` (not a shot id), e.g. `film take add LOOK-MAYA 02_design/characters/maya/refs/face_34.png --stage still --cost <usd>`; `film cost` counts it as exploration, not as a shot:
   - **Anyone who will appear in video: cast them in motion first (the screen test).** A 5 s text-to-video clip at 720p on Gemini Omni (`omni-directing`): a locked-off camera at eye height, a CLOSE-UP with the face in the upper half of the frame (a wider framing leaves too few pixels on the face), a plain wall, soft window light, the anchor line and wardrobe A in the words, and the person turning their head slowly from three-quarter, to the lens, to three-quarter the other way with a small natural smile, holding about a second at each position so the frames you cut are sharp (mid-turn frames are blurred). Cast on Gemini Omni 1.2 Flash (`gemini-omni-1.2-flash-text-to-video`, about $0.34 for 5 s at 720p): in the director's review its face was "phenomenal" for realism, ahead of Seedance 2.5, which stays the fallback (`seedance-2.5-text-to-video`, $0.528/s at 1080p). Keep the take: an Omni extend continues it with the same person and no reference photo. Check skin tone against the brief before you cut frames. Roll two or three and pick one, like a casting session. Cut the pack from the chosen take (`film frames <take> --at <three-quarter>,<front>,<other side> --out 02_design/characters/<name>/refs/`) and name the frames `face_34.png`, `face_front.png` and `face_34_other.png`. Test the look on one performance before scaling it. See the screen test below. The still route below is for stills that are the final product (thumbnails, static ads) and for edits such as a new outfit.
   - `face_34.png` (the still route): the master. Face close-up, three-quarter view, neutral expression. Describe skin as a surface (pores, fine lines, freckles, stubble, flush), light as flat and even, background neutral grey. Cast the face like a commercial actor: normal but attractive, one particular person, never a symmetrical model's face and never scarred or worn down for the sake of "real". Imperfection stays quiet: small irregularities, not dramatic marks. A scar or tattoo only if the story needs it, small and fainter than you want on screen, with its age stated; flour, sweat, mud and the day's makeup go in the shot prompt, not the master. Check it at 100% and remove specks you didn't ask for: video copies every mark and makes it stronger. Never "beautiful", "flawless", "stunning". Iterate until the director approves.
   - `face_front.png`, `face_profile.png`: derived **from the master** with an identity-preserving edit model ("same person, same face; change only the camera angle").
   - `body_front.png`, `body_back.png`: full body in wardrobe A, **head cropped out or tiny**, neutral grey, flat light.
   - `expressions.png`: only the 4-6 expressions the script needs, derived from the master.
   - `wardrobe_<state>.png`: one per costume state; garments listed by colour and material.
   - Optional turnaround: a 3x3 grid, or burst frames (a video pass where only the camera orbits; harvest with `film frames <clip> --every 0.6`).
5. **Keep sheets boring**: neutral grey, flat light, no grain, no grade, no dramatic lens. The look belongs to the shot.
6. **Audit**: `film contact` or place the pack side by side and compare against the master (face, age, skin, hair, wardrobe). Fix drift by editing the region from the master and compositing, never by regenerating the whole image again. Move rejects to `refs/_rejected/` with a reason. Mark approved images in the bible.

## Locations (`02_design/world.md`, `02_design/locations/`)

- A **plate**: 3/4-view wide of the empty set, landscape, no people, one **anchor object**, one **light logic** sentence.
- A **reverse**: from an empty-set walk-through video or an edit of the plate.
- **Landmarks by screen side** from the master angle, and a paste-able **lock line**: _"Same room as the plate: [landmark] on the left wall, [landmark] behind her, window light from screen right."_
- Props with continuity weight and their state changes.

## Style bible (`02_design/style.md`)

Ask the director, then write concise, testable rules: the look in one line; three lenses; the movement rule; the light motivation rule and colour temperatures; palette (dominant, accent, forbidden); texture (grain goes on in post, once); performance rules; sound palette; the AI tells they refuse; the model routing table with draft and final routes per shot type (check `../../handbook/16-tool-landscape.md`, it's dated).

## Product (ads)

Product references from several angles plus material and hardware close-ups, each with a stated job. Real labels, logos and UI are composited in post, never generated.

## Output

Everything saved in the production folder; tell the director what was created and what needs their approval. Never mark a reference approved yourself.

## Screen test for a speaking character

When the brief calls for a regional voice, use an actual line and listen to a whole sentence. Check the performance with a local speaker before locking the voice. Keep the actor's face, accent and eyeline separate in the notes. A two-word line can show timing while leaving the accent undecided.

For an alternative with native dialogue, use the HappyWan routes in prompt-director. Save the original performance. With approval for the comparison, animate a harvested frame and a matched generated still with the same action, lens, light and target model. Compare the silent clips first, then listen. Score the glance, skin, recognisability, pause, usable seconds and cost including rejects. A more detailed still can win a freeze frame and lose the joke in motion. Present the winning frames for approval before extending the scene.

## Studio context

Resolve handbook and asset paths from this skill directory. Run `./film` from the studio root when `film` is absent from PATH. New image and video jobs use EvoLink only.
