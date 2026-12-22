# Handoff: status and open items

Written at the move from claude.ai chat to Claude Code (October 2026). Update it as things
change; delete items once they're done.

## Where things stand

Built and tested (33 tests: `test_push.py`, `test_layout.py`, `test_import.py`):

- **Push** to Intervals.icu, verified end to end on the user's watch. Section headers render
  correctly; stale-event cleanup verified (Intervals returns `external_id` when listing).
- **Importer** (prompt → stage → apply), verified with the Brooks 10K Advanced plan (converted
  by hand as `imports/brooks-10k-advanced.csv`) and the Hal Higdon Half Marathon Advanced plan
  (converted by a fresh Claude chat using the prompt). Both plans' workouts are in the user's
  Library. Higdon's conversion was judged correct, including its (3/1) long runs and tune-up races.
- **Layout engine** around the Week template, with structural suggestions. Run against the
  user's workbook with the Higdon plan and his week (long Sun, quality Tue/Fri, fixed Thu group
  run), it offered: keep the week (7 HM-pace runs unplaced), skip the Thursday group run for a
  quality day and allow the pre-long pace run (0 unplaced), or move the long run to Saturday and
  keep the group run (0 unplaced).

Live on the user's calendar: the turkey trot 10K plan (Thu Nov 26, 2026), plan_tag
`turkey-trot-10k-2026`, pushed with the earlier layout engine.

## Migration to named plans: done except the real push

Checked in the workbook on 2026-10-24 and confirmed by the user:

- Plans `turkey-trot-10k` (week ends `thu`) and `higdon_hm` (week ends `sun`). The user keeps
  these names.
- Week tab: **Sat long**; Mon, Wed, Fri quality; Thu fixed `EASY-4MI`
  (`- Press lap 80% Pace 4mi`, the group run); Tue and Sun easy. The user chose this layout
  option on purpose: making a Sunday long run fit around the Thursday group run took
  impractical schedule changes.
- Config: `plan` = `higdon_hm`, `race_date` 2027-05-02, `plan_tag` `pig-half-2027`. The old
  `long_run` and `source_week_end` rows are gone.
- Layout: 84 dated rows from Feb 8 to May 2, 2027, none unplaced or flagged.

Dry-run push on 2026-10-24 was clean: 83 events would be pushed (every Layout row except the
goal race), 0 stale deletions, no existing `pig-half-2027` events. Still to do: the real push,
when the user says so.

## Import page (built 2026-10-24, on branch `import-page`)

`streamlit run app.py`, Tailscale for other devices (ROADMAP). It covers the steps above:
- copy the prompt
- paste Claude's whole reply (only the CSV block is read)
- Check
- review the matches and choose actions in a table
- save as a plan or Library only

Saving a plan does **not** make it Config's selected plan unless the user ticks the box, so
importing a future plan doesn't wipe his hand-edited Layout (the CLI `apply` still selects).
Verified headlessly on a copy of the master workbook with the Higdon reply (84 days, 32 exact
matches). A live browser check failed because the browser automation didn't respond, so the user
hasn't seen it running yet. The user hasn't set up Tailscale yet either.

## Plan page (built 2026-10-24, branch `plan-page`)

The page has four sections:
1. Plan, race and your week: plan, race date and `plan_tag`; the Week template as one dropdown per day
   ((open) / long / quality / a fixed Library workout); the plan's rest-day fill; and the Config layout
   rules in an expander. All of it is saved with one button, and layout always reads the saved values.
2. Lay out: options appear as cards when the plan doesn't fit, and choosing one rewrites Week.
3. Calendar: a colour-coded week grid.
4. Check against Intervals (the dry run), then Push behind a confirmation checkbox.

On a copy of the master workbook it reproduces the saved Higdon Layout on all 84 days, and the
check matches the CLI dry run: 83 workouts, 0 deletions. **Nothing has been pushed for
`pig-half-2027` yet.** Tests use a fake Intervals client.

## Calendar page (built 2026-10-24, branch `master-calendar`)

It reads Intervals and shows each plan_tag with its first and last workout, race and workout
count, the gaps (7+ days with nothing planned), and a week grid. It never writes. Race dates come
from the Plans tab, whose `plan_tag`, `race_date` and `pushed` columns are filled by push.
`turkey-trot-10k` was pushed before that existed, so its row needs `turkey-trot-10k-2026` /
2026-11-26 filled in once. With real data the gaps are Nov 27, 2026 to Feb 7, 2027 (between the
plans) and from May 3, 2027 onward: these are what the gap filler (ROADMAP step 5) will fill.

## Gap filler (built 2026-10-24, branch `gap-filler`)

**Fill gaps page:** pick a gap, adjust the training rules (they apply to the preview straight away,
and "Save rules" makes them the defaults), preview the weeks and the projected fitness, fatigue and
form, then push behind a confirmation. Each gap's workouts are tagged `fill-<first day>`. Re-planning
a gap reuses its tag, so the old fill is replaced, and the Fill tab records what was pushed. Easy and
long runs are sized to the load. They reuse Library workouts with the same category and text and
otherwise add new ones (never overwriting).

**Plan page:** a race-distance dropdown, and the check now projects race-day form and warns when
it's short of the target.

On the user's data, the Nov 27 to Feb 7 gap builds fitness from about 41 to 64: weekly load from
about 300 to 590, 5 to 9 hours. That's above Higdon's week-1 level (about 44), and the page says
so. Higdon's projected race-day form is +1 (grey).

**Not done yet:** the master workbook needs `setup_workbook.py` for the `race_distance` column (merged to main 2026-10-25).
Nothing has been pushed from this page.

## Plans and filler on one calendar (built 2026-10-25, branch `plan-overlap`)

- **Plan page check:** filler in the plan's dates is listed and replaced on push, with a reminder to
  refill the gaps around the plan. An overlapping plan gets a keep / replace choice; Push stays off
  until it's made. Events added by hand are listed and left alone. The race-day projection leaves out
  the filler being replaced. CLI: `push.py --overlap keep|replace`.
- **Fill gaps page:** each gap says whether it's filled, filled to a date, or out of date (filler
  pushed before a plan landed in it). Refilling a gap deletes all filler in it, whatever its tag. A
  gap with no plan after it fills at most 90 days ahead; one starting later says when it can be filled.
- On the user's calendar today: no overlaps (Higdon dry run: 83 to send, 0 to delete), gaps
  "Nov 27 to Feb 7: not filled" and "May 3 onward: fills from Feb 2".

## Threshold pace (built 2026-10-25, branch `threshold`)

Plan page, "Threshold pace": enter Garmin's 10K prediction (finish time or pace), Calculate shows
threshold = 10K speed ÷ 103% (the Paces tab's 10K) and what Intervals has now (read-only). Behind a
checkbox, a button sets it on Intervals and in Config `threshold_pace`. A 41:42 prediction gives
6:55/mi, matching his current setting.

## Refresh (built 2026-12-22, branch `refresh`)

Fill gaps page, for a gap under way (filler already pushed and running):
- **How it's tracking:** actual fitness, fatigue and form from Intervals' wellness (last 120 days) beside
  the forecast on the Fill tab, as numbers and a chart, plus a suggestion line (rules in CLAUDE.md).
- **Rest of the gap:** a 70-130% setting that scales the rest of the gap's build and lighter weeks; the
  preview's "Fitness at the end" shows its effect. Recorded in the Fill tab's new `adjust` column.

Tested headlessly with a fake Intervals (9 new tests). Not yet run against the user's real calendar;
the comparison needs a gap pushed from the Fill gaps page, which writes the forecast it compares with.

## Unverified or open

- **The threshold update on Intervals hasn't been run for real.** It uses the documented
  `PUT /sport-settings/Run` and re-reads afterwards, so if Intervals ignores it the page says so.

- **Rest-day fill rule** replaces the user's hand edits to the Layout. On a copy of the master
  workbook, rerunning layout reproduces his hand-edited Higdon Layout on all 84 days (after
  `setup_workbook.py` adds the Plans columns). His master workbook still needs that setup run.
- **Hill steps with no pace target** (`- Uphill hard 90s`): not yet seen on the watch. Push one
  hill workout and have the user check it before relying on the format.
- **The user's older Library entries use pre-convention paces** (tempo 95%, threshold 105%,
  10K-pace intervals 100%, long 85%; see DECISIONS). Whether to update them is his call.
- **Brooks conversion ambiguities** chosen by hand: "hard" reps as I/R, "moderate" as M,
  "equal rest" on 12x600 as 2 min, "6x800 then 250 faster" as a 250 after every 800, ladder
  paces as T-15s to T-30s then I and R. A fresh round-trip conversion of the Brooks PDF may
  disagree; the user decides which reading is right.
- **The prompt hasn't been tested on the user's own Excel plans** (dated calendars with mileage
  and short notes, e.g. `10k_Training.xlsx`). They're a different shape from PDF grids.
- The user's master Library has a block of blank rows (an old append bug, now fixed). Harmless;
  he can delete them in his spreadsheet app.

## Backlog (the user sets priorities; don't start these unprompted)

- **Triathlon plans** (the user has `Tri_Training_Sched.xlsx`). Needs a sport per workout
  (Intervals takes Swim/Ride/Run), more than one workout per day (touches Schedule, Layout,
  and the one-hard-day-per-date assumptions in layout), and cross-sport spacing rules.
- **More suggestion kinds** in layout, e.g. fold HM-pace work into the long run as a fast
  finish (the user considered this for Higdon).
- The goal race isn't pushed; Intervals has race event categories that could be used.
