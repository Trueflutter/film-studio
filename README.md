# Film Studio

Saqr Academy's AI Video & Content Creation kit for Codex and Claude Code. [Install](SETUP.md) or [update](UPDATE.md) from this repository. The studio keeps scripts, prompts, cast, shot lists, costs and versioned cuts together.

## First session

Run these commands at the studio root. Replace the example budget with the amount the director approved. Creating a production is local.

```sh
./film doctor
./film new "One Careful Owner" --format ad --aspect 9:16 --fps 30 --duration 38 --budget 3
./film status
./film cost --check
```

Ask the studio to test the story without the course credit. Write the performance into a prompt file. Use the [generation guide](film-studio/skills/prompt-director/SKILL.md) for a zero-spend preview. Paid calls use EvoLink. Rate each take, record why it worked and retain the source. Use the [editor](film-studio/skills/editor/SKILL.md) to cut and review, HyperFrames for graphics and optional local v2 for revision history. ElevenLabs audio and transcription are optional.

The 23 [skills](film-studio/skills) share the same [handbook](film-studio/handbook) and Python CLI. For tests, change to film-studio and run `python3 -m unittest discover -s tests -v`. The media tests require FFmpeg with libass. No API key is required for tests.
