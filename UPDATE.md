# Update an existing studio

Keep a backup of your studio. Update the plugin checkout in place, then rerun the same setup command and studio path. Review the changes listed by setup. Existing files, preferences, credentials and prior productions belong to the learner. Never overwrite them, auto-edit agent memory or delete personal connections.

Compare AGENTS.md or CLAUDE.md against starter locally. Keep personal notes. Replace old image and video provider instructions with EvoLink after the owner reviews the change. If using a previous bundled connector, disable that old plugin installation in the host. Check that the launcher points at this checkout and the installed plugin shows the current version. Restart the host. Run ./film doctor and ./film status from the studio.

Check for signed links in historical takes.csv, .pending_jobs.json and .uploads.json before sharing. Keep these and .env variants private. Setup flags all ledgers and caches as private by filename. It adds productions/.gitignore when the studio has custom rules and no nested ignore file. Compare starter/.gitignore with both existing rules, including .env variants in the studio root. Ignore rules cannot protect files already tracked. Keep private records out of archives and exports. Reconcile old pending charges in their original service. Do not resubmit them.

For rollback, point the launcher at a prior checkout and reinstall the previous plugin version. Keep active jobs and media intact.
