---
description: Check whether today's scheduled water digest run fired and completed
---

Read-only health check — do NOT run build_digest.py or modify anything.

If an argument is given naming a date (YYYY-MM-DD), assess that date; otherwise assess today.

Steps:
1. **Is the job even scheduled?** Check `launchctl list | grep -i waterdigest` and whether
   `~/Library/LaunchAgents/com.marc.waterdigest.plist` exists. If not loaded, say so loudly —
   that alone means it will never fire regardless of anything else below.
2. **Did it fire?** Read `~/Library/Logs/water_digest.log` and `water_digest_error.log` (paths
   from `~/water_digest/com.marc.waterdigest.plist`'s `StandardOutPath`/`StandardErrorPath`).
   Look for a "digest run starting" line matching today's date. Note the scheduled fire time
   (read `StartCalendarInterval` from the plist) and compare to current time — if it's not
   passed yet today, say "not due yet" rather than "missing."
3. **Did it complete?** Check for `digests/digest_<date>.md` with today's date and a recent
   mtime. Compare item count / fetch errors by grepping the log for "Wrote ... items" or
   tracebacks.
4. **Deploy status**: check whether `deploy.sh` ran as part of `run_digest.sh` (grep the log)
   and whether it succeeded (Cloudflare Pages deploy URL) or was skipped (missing
   CLOUDFLARE_API_TOKEN/ACCOUNT_ID).
5. **Feed health**: if the digest file exists, skim it for the per-feed fetch lines
   (`> Source name: ...`) the script prints, and flag any feed that appears to have silently
   returned zero items compared to recent days.

Report concisely:
- **Scheduled?** loaded/not loaded in launchd.
- **Ran?** fired / not due yet / missing (with the scheduled time for context).
- **Completed?** item count, any errors/tracebacks.
- **Deployed?** yes (URL) / skipped (reason) / failed.
- **Needs attention**: concrete issues only, or "nothing — clean run."
