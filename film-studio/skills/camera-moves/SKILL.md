---
name: camera-moves
description: Use when writing any video generation prompt (Seedance or similar) and choosing how the camera moves; when the user asks for cinematic, dynamic or "more interesting" shots, a one-take or oner, a multi-angle take, drone or aerial shots, an orbit, push-in, pan, tracking or crane move; when clips feel static, floaty, samey or boring; or when every clip opens on the same angle.
---

# Camera moves: shots that feel filmed, not generated

Camera movement is what makes generated video feel filmed. It also goes wrong in predictable ways: floating drifts, moves the model ignores, three moves mashed into one, the same front angle in every clip. This skill turns "make it cinematic" into moves Seedance 2.5 actually performs.

## The rules

1. **Every move has a cause.** The camera moves because something happens: she stands and it rises with her; the car turns and it whips round with it; we learn something and it pushes in. Write the cause into the prompt. No cause, no move (or lock it off). **And a body:** say who holds it and how (an unseen operator on the shoulder who reframes a beat late, a dolly push that is a real move and not a zoom, a tripod pan, a car mount), and add "no camera, crew or equipment in frame". Gimbal-perfect glides nobody could hold read as generated.
2. **One move per shot.** Two moves are two shots, or a oner with a cause handing one move to the next.
3. **Write it in four parts:** where the camera **starts** (size and angle), the **move** (verb and direction), its **speed** (slow, steady, fast, snapping), where it **ends** (the framing it settles on). "Low three-quarter close-up; the camera arcs slowly to the front and pushes in, settling on her eyes."
4. **Vary angle AND distance across clips.** No two clips of a person open the same way: a close-up push-in, a wide that pulls back, a low side track, a three-quarter arc. Plan it in a table before writing prompts. Faces are THREE-QUARTER by default, never front-on, with a target for the eyes; front-on only for a presenter talking to the lens.
5. **Faces get slow moves.** Fast moves are for cars, cities, products and transitions. A generated face holds at most 4 s; the move should be finishing by then.
6. **Timestamps are honoured.** In Seedance 2.5, 1-second-precise beats with no gaps (`0-3s`, `3-6s`...). "Hard cut to" between beats gives a real cut within about 0.4 s; "Still the same take, no cut" gives a continuous move. Say the take type three times: in the style line, in each beat, in the constraints. Keep cuts on whole seconds (sub-second cut times landed up to 0.9 s off in our A/B), vary the beat lengths (even lengths read as generated), give the payoff the most time, and finish exact lengths in the edit.
7. **Name what stays still.** "The camera settles and holds for the last second" gives you an edit point. Real camera operators land their moves; models drift unless told to stop.
8. **Sound effects only.** Ask the video model for effects and room sound, never music ("strictly no music, no score, no BGM", said three times); music goes on in the mix where it can be changed.
9. **The hero action gets its own close-up** (the ribbon untying, the key turning, the lid lifting), then the wide; folded into a wide it never lands.
10. **One change of state per shot, never across a cut, and nothing moves by itself.** Add a CONTINUITY block saying what stays true after each change. Draft at 480p and check the frame either side of every cut before any final.
11. **Describe places, never name the city** (the model adds the landmark), and never ask for readable text on screens or signs.

The full list of moves, with the wording that works and what to avoid, is in `reference/moves.md`. Ready-made shot plans (presenter clips, multi-angle B-roll, the one-take brand film, product, property) are in `reference/recipes.md`.

## How to work

1. **Plan the coverage first** as a small table: clip, purpose, start framing, move, speed, end framing, cause, duration. Check it against rule 4 and show it with the prompts in one view.
2. **Write each prompt**: STYLE (the look, the take type), the subject and place, the timestamped beats (one move each), SOUND, CONSTRAINTS (take type again, no text or logos, who speaks). With a person in it, use the `seedance-directing` blocks instead: a lens, camera, action, timing, sound and lock line per beat.
3. **Critique once before generating**: does every beat have a cause, one move, an end framing? Is any face held over 4 s? Would a real crew be able to shoot it?
4. **After generating, check the moves happened**: detect the cuts (a scene-change scan), look at the first and last frame of each beat, and compare with the plan. A move that didn't happen is a note for one re-roll with the move stated more plainly, not a rewrite.

## Stills that move

Pictures in an edit get 2D camera moves in code (push, pan, parallax), not generation. The numbers live in the `motion-design` skill (`drift`, `push`). Direction follows the story: into the building, push in; along the waterfront, pan with it.

## Repeatable blocking

When a match cut repeatedly misses, try a low-detail 3D camera pass with anonymous stand-ins. Give the clip the job of framing and timing only. Test the same beat locked off. Keep the clearer version. For a portrait match cut, use a fixed seat edge or door pillar as an alignment mark.

## Studio context

Resolve handbook and asset paths from this skill directory. Run `./film` from the studio root when `film` is absent from PATH. New image and video jobs use EvoLink only.
