# 🐛 Bugs

Tracked bugs with stable IDs. Once assigned, an ID never changes or gets reused.

| Status | Meaning |
|--------|---------|
| `open` | Not yet planned |
| `planned` | Pulled into an active feature |
| `shipped` | Fixed and deployed |
| `wont-fix` | Intentionally declined |

---

### B-001 — Toast notification z-order and auto-dismiss on small terminals
**Status:** open
**Area:** TUI / ToastWidget

On small terminals (e.g., 21 rows), toast notifications like "on the case" don't auto-dismiss cleanly and can get buried behind content. If the user returns to the input immediately, the toast lingers behind the commands/main screen and takes longer to dismiss.

**Expected:** Returning to input should immediately dismiss the toast.

---

### B-002 — title_plain shown to user instead of themed title
**Status:** open
**Area:** TUI / Mission outro, Toast notifications

When `file report` completes and shows the mission outro screen, newly unlocked mission titles are displayed using `title_plain` values instead of `title` (themed) values. Also appears in the break-in toast when missions unlock.

**Known locations:**
- Mission outro screen (unlocked mission list)
- Break-in toast notification

**Fix needed:** Audit the app to ensure `title_plain` is never displayed to the user. Themed `title` should always be used in user-facing text.

---

### B-003 — Quit confirmation modal not showing consistently; text truncated
**Status:** open
**Area:** TUI / Quit flow

Multiple issues with the quit confirmation modal:
- Modal only appears when there's an active lead, but should appear every time the user quits (distinction isn't obvious)
- Modal text is cut off: "You have an active lead. Quit anyway? Your progress is"
- Quitting via "q", "quit", or thematic alias should all trigger the confirmation modal consistently

---

### B-004 — mutmut 3.x "0 files mutated" despite scanning 85 files
**Status:** open
**Area:** Testing / Mutation testing

mutmut 3.x scans all source files but finds nothing to mutate:
```
0 files mutated, 0 ignored, 85 unmodified
```

**Investigation done:**
- Verified mutatable functions exist in source (e.g., `calculate_complexity`)
- Checked installed deps: libcst 1.8.6, parso 0.8.6
- Reviewed GitHub issues — no recent reports matching this
- Last mutmut release was Jan 2025 (not a recent regression)
- Hypothesis compatibility fix already in place (`suppress_health_check=[HealthCheck.differing_executors]`)
- No Python version or dependency changes since last successful run

**Version compatibility issue:**
- Config in `pyproject.toml` uses list format for `tests_dir` (3.x style)
- mutmut entered project at >=3.0 and worked previously

**Possible causes:**
- libcst version incompatibility with mutmut's parser expectations
- Code structure changes confusing libcst's AST traversal
- Corrupted mutmut cache (though `mutants/` deletion didn't help)

**Next steps:**
- Try pinning specific libcst version
- Test with minimal example to isolate
- Consider filing issue on mutmut repo

---

### B-005 — Orphaned campaign directories in ~/.unfamiliar/campaigns
**Status:** open
**Area:** Campaign management

Extra "repo-[hash]" directories are being created alongside legitimate campaign folders. Currently 7 orphaned directories vs 3 real repos.

**When it happens:** Possibly during close/reopen campaign workflow (not during normal quit).

**Investigation needed:**
- Trace campaign directory creation logic
- Check if close/reopen is creating duplicates instead of reusing
