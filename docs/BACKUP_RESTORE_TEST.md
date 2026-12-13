# Backup Restore Rehearsal

Backups exist (nightly cron on VPS) but were never restore-tested. Untested backups
are not backups.

Procedure (run on VPS, monthly + after any backup change):
    bash scripts/restore_test.sh /opt/backups
The script extracts the newest archive into a temp dir, parses every review JSONL,
and prints PASS/FAIL. It never writes to live paths. Record results (date, archive,
outcome) in this file's log below.

## Log
- (pending first rehearsal)
