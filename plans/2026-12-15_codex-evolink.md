# Film Studio for Codex and EvoLink

## Intent
none

## Objective
A learner installs Film Studio in Codex, starts a portrait story, tests a performance, harvests a frame, generates a follow-up through EvoLink and checks the edit without copying prompts between apps. The upgrade leaves prior productions usable. Base is Trueflutter/film-studio 1d4cb28 (1.6.9), 23 skills.

## Approach
Keep one Python filmkit, the existing 23 skill names and the Claude package for compatibility. Add a portable Codex manifest per [OpenAI packaging](https://developers.openai.com/plugins/build/plugins). Restrict new image and video requests to EvoLink. Preserve manual imports, legacy records and optional ElevenLabs audio. No new general writing or analysis skills. Keep HyperFrames for graphics, optional local v2 for revisions. No automatic upload of projects or sharing.

## Files
New unless marked existing. Paths below are relative to repository root.

- .gitignore and starter/.gitignore (existing starter) protect .env variants except .env.example, cached upload URLs, job links and bytecode.
- .agents/plugins/marketplace.json and film-studio/plugin.json expose the existing skills to Codex. Keep existing Claude manifests compatible.
- README.md, SETUP.md, UPDATE.md, setup/install.sh (existing) describe the two hosts, explicit installation, dry runs, update and recovery. No implicit global Claude changes on the Codex path.
- starter/AGENTS.md plus existing starter/{CLAUDE.md,README.md,.env.example} and film-studio/templates/studio-rules.md use one studio contract with host-specific discovery. Remove existing film-studio/.mcp.json Aristotto registration. Do not delete personal connectors.
- Existing film-studio/filmkit/{cli.py,gen.py,log.py,core.py,rates.json,__init__.py} provide defaults, route-specific request validation, jobs, costing, diagnostics and host-neutral help.
- Existing film-studio/skills/*/SKILL.md (all 23) resolve files relative to the installed skill, align routing and remove stale host assumptions. Retire existing image-prompt/scripts/images.py and image-prompt/reference/setup-chatgpt.md after replacing their calls. Update existing image-prompt/reference/repairs.md and seedance-directing/references/tested-example.md in the same skills tree.
- Existing film-studio/handbook/{01-story-engine,04-realism,06-generation-craft,07-performance-and-dialogue,09-editing-and-finishing,10-planning-and-previs,11-hybrid-filmmaking,13-economics,15-rights-and-ethics,16-tool-landscape}.md align practice, limits and costs.
- Existing film-studio/templates/production/{01_story/concept.md,03_board/generation_plan.md,04_shots/_prompt_template.md} record story turns and reference roles.
- Existing film-studio/tests/test_filmkit.py plus new film-studio/tests/test_codex_install.py and test_evolink.py in that folder cover migration, packaging and provider contracts.

## Steps
1. Protect secrets and package a host-neutral installation. Install with a separate Codex path, with a stable executable location, with no reliance on a Claude PATH injection. Generate AGENTS.md only if absent. On upgrade show a diff of owner-managed files, leave untouched, preserve .env, notes, memory, production trees and custom settings. Emit migration instructions for incompatible legacy settings. Verify host discovery with an isolated Codex install. If root plugin.json is unsupported, use new film-studio/.codex-plugin/plugin.json as its compatibility overlay.
2. Limit creation and uploads to EvoLink. Make omitted --via and explicit evolink identical. Fail other routes before any upload. Retain legacy decoding and cost history, refuse automatic resubmission of non-EvoLink jobs. Remove obsolete sign-in paths from the bundled plugin. Keep tests for historical credit conversion. Pin authenticated create and poll URLs to the exact HTTPS api.evolink.ai origin and validated task paths derived from IDs, uploads to files-api.evolink.ai. Reject environment overrides, cross-origin redirects and persisted arbitrary poll URLs. Never forward credentials to media downloads. Store transient links only in a per-studio private cache outside git, including for upgrades. Store stable IDs in new take rows for both imports and generations. Detect sensitive legacy ledgers, warn without printing or changing them, and exclude them from sharing.
3. Validate HappyWan 1.0 text, image and reference video separately against [EvoLink](https://evolink.ai/happy-wan). Map start and end to image_start and image_end, and typed reference arrays on the reference route. Reject unsupported combinations including 4K. Preserve verified Gemini Omni, Kling 4 and Seedance payloads. Explicitly reject unsupported draft promotion. Show cost estimate or unknown before generation, enforce remaining approved cap including count, fail closed on unknown prices without a director-approved ceiling. Never invent live IDs. Price and submit one validated object. Allowlist extension fields, rejecting overrides of model, size, count, cost and reference inputs. Charge unknowns against an explicit per-job reservation or block. Under a cross-platform per-production exclusive lock, atomically reserve the batch against completed plus pending spend before sending. Persist the reservation through ambiguous failures without POST retries. Deduplicate completion by task ID, then close the reservation. A crash before POST acknowledgement requires manual reconciliation.
4. Update studio, story, casting, voice, camera, editing and review guidance. Require a story that stands without its pitch, an audible pause before the tag, a moving screen test, frame harvest and comparison to a still. Assign roles to setting, identity and voice. Use the existing camera skill for optional blocking. Use native timed audio and motion review when available plus deterministic join checks, record gaps otherwise.
5. Run isolated installation and upgrade rehearsals, baseline comparison, mocked provider tests and a zero-spend portrait walkthrough. Document the verified OS and host combinations and leave the release in a draft PR.

## Acceptance criteria
1. A local Codex marketplace install in a temporary home discovers exactly 23 skills and runs film doctor and film new without Claude tools. No active studio instructions require a Claude-only variable. No tracked secret or URL cache.
2. Two upgrades leave byte-identical keys, notes, external settings and previous productions. No bundled Aristotto sign-in, no memory or style rewrites. Old logged cost and imported files still readable.
3. Fixture payloads use one gateway, correct HappyWan fields and duration, audio and reference roles. Unsupported route, overspend, malformed inputs and dry runs cause zero network calls. Pending EvoLink jobs resume without duplicate creation. Legacy jobs cannot be resubmitted.
4. No regression in existing supported CLI, media, caption or cost tests. A new 9:16 fixture walks through story, frame extraction, review, cut and export locally. Each review lists video and audio coverage or explicit limitations.
5. The handbook and all installed skills have resolvable links and consistent guidance, and course setup does not install another image or video provider.

## Test plan
- Baseline and final in film-studio with python3 -m unittest discover -s tests -v. Preserve tests for supported behavior. For superseded provider creation verify the new explicit rejection before revising expectations.
- Criteria 1 and 2 via bash -n setup/install.sh, dry run and temporary HOME and CODEX_HOME with a local marketplace and a copy of a 1.6.9 studio containing sentinel files and no real credentials. Compare checksums, ignored paths and manifests. Test Windows Git Bash in a Windows environment before claiming parity.
- Criterion 3 via mocked HTTP and upload transports, golden request bodies, preflight and failed polling tests. Test two simultaneous commands against one remaining slot, a timeout followed by a new request, a crash after saving a take but before removing the job, poisoned poll URL, redirects, environment and --param overrides, and signed URL fixtures for imported and generated takes. Assert only one create, one charge, no untrusted authenticated requests, and no transient links in the tracked tree. No live credentials.
- Criteria 4 and 5 via synthetic ffmpeg media, staged review notes, ffprobe, local link and active guidance scan, excluding archived alumni announcements and explicit historical examples.

## Risks
An installer rewriting learner work and duplicate paid jobs have the greatest impact. Prefer side-by-side rehearsal and strict provider validation to replacing studio directories or retrying POST requests. Avoid blanket string replacements that corrupt historical cost records. No automatic release, merge or global installs during testing.

## Risk tier
STANDARD. No .claude/high-risk-paths file at 1d4cb28, no matching glob.

## Deviations

- Steps 2 and 3 share one commit because payload validation must precede uploads and reservations. A nonblocking production lock serializes the entire batch including polling. This trades concurrency within a production for straightforward recovery.
- The Claude manifest version follows the portable version. Updated two brief templates, the continuity template and motion-design/reference/plan-and-spec.md to avoid host-specific directions and old quotes. The installer reports differing learner files and their local comparison paths instead of printing private diffs.
- The CLI stores only upload links outside the project. New finished takes retain stable job IDs and local media. A later reference uploads the file on demand. Old take links remain readable.

## Verification

- Codex CLI installed the local marketplace into temporary CODEX_HOME on macOS. All 23 skills appeared in its 1.7.0 cache. Doctor found Node 22, Python 3.15 and FFmpeg with libass. No credentials were used in the installer tests.
- bash -n setup/install.sh, compileall, git diff --check and unittest discovery passed. Baseline had 26 tests. The first integrated run passed 34. New coverage includes repeat setup, role validation, interruption and duplicate finish, lock contention, no-network failures and a scan of active skill references.
- A 9:16 production dry run included the correct HappyWan text request. The synthetic source was logged, a frame extracted, a deliberate jump cut flagged in film review, and a 30-frame 1080 × 1920 master verified at 30 fps.
- Windows Git Bash, actual Claude installation, and live paid calls using the new CLI remain unverified. Trial casting used a separate production runner. The local budget is a reservation against estimated spend, not a provider billing limit.
- Final review added local file containment, private ledger warnings in setup and doctor, precise rate lookup, failure isolation and redirect tests. The final 40 tests passed. A second isolated Codex installation discovered 23 skills and created a portrait project. Six seconds of HappyWan 720p in a dry run reserved an estimated $0.57.
- All take ledgers and transient caches are treated as private. On an upgrade, existing ignore rules are preserved. A nested productions/.gitignore is added only where absent and needed. Setup warns the owner to inspect already tracked files and custom exclusions. No existing ledger is rewritten by installation.
