# Install the studio

Use a permanent checkout of Trueflutter/film-studio. In its root run these commands from macOS Terminal or Windows Git Bash. Codex CLI must be available for the default path.

```sh
bash setup/install.sh --dry-run
bash setup/install.sh --host codex
cd ~/Documents/my-studio
./film doctor
./film new "First scene" --aspect 9:16 --budget 5
```

If Python 3.9+, Node 22+ or FFmpeg with libass are missing, add --dependencies to install with Homebrew or winget. Use --host claude for the existing Claude Code package. Use --files-only for an offline rehearsal without host registration or dependency changes. Set --studio to a dedicated folder to change its location.

Open the studio folder in a fresh Codex session. The local launcher uses your checkout. Put EVOLINK_API_KEY in the studio .env with a local editor. ELEVENLABS_API_KEY is optional for audio. Do not paste keys into chat. Start offline with a script and a dry run. Use HyperFrames for graphics via its CLI with Node 22+. Version review with v2 is optional.
