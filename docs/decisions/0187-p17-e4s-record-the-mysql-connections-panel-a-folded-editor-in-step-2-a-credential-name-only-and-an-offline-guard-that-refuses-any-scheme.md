# 0187 -- `P17-E4`'s record: the MySQL connections panel -- a folded editor in step 2 that reads, edits and replaces the named-connection list, a credential NAME only, the introspection command named as the door with its limit said, and an offline guard that refuses a scheme separator

- **Status:** accepted
- **Date:** 2026-09-19
- **Block:** `P17-E4`, lane `L2`, `attended`, **not safety-critical** (`P17-E3`'s gate, carried
  as-answered: a credential NAME is a plain string, `0090` decision 5; no route opens), so
  section 6.4's latitude applies -- except that every sentence the panel serves is on the brief's
  statement list. It adds a folded panel, its CSS and its script to `backend/app/ui/`, one pin
  module (`backend/tests/test_ui_mysql.py`), four names to `test_ui_generate.py`'s innerHTML
  tuple and one assertion to `test_ui_skeleton.py`'s offline guard. **Not lane L1:** nothing
  under `backend/app/graph/` or `backend/app/routes/`. **Not an envelope row:** no route, no
  contract, no error code, no journey, no browser storage key.
- **Model:** Opus 5 (`claude-opus-5`) in every session -- Q6's answer (decision 6) -- each checked
  first, before any read or edit, and named in the session's first line. The brief was authored
  on Opus 5 as well.
- **Decided by:** the operator. Six determinations at the brief's authoring gate on 2026-09-19
  (decisions 1 to 6, with Q5 re-put once after a correction); the split question put after
  session 1's 270k stop (decision 7); and the drills-results question put by the session that
  wrote session 2a's prompt (decision 8). Every answer took the recommended option.
- **Helpers:** none. Every execution prompt forbade them -- *"Fresh process, solo: no helpers and
  no Workflow, and ultracode does not override that"* -- and the prompts governed.
- **Runs in four execution sessions** (decision 7), all LOCAL-ONLY under `0176` (no push, no
  ledger entry, no CI watch): the brief authored at `586c654`; session 1 at `438ee59` (the panel,
  its script, the twelve pins, the tuple and the assertion); the split answer forward-appended at
  `3ea93f5`; **session 2a**, the commit that carries this record (the refutation read, its two
  docstring fixes, this record and the board row); **session 2b** runs the ten drills and writes
  their results into *Mutation drills* below (decision 8); **session 3** assembles
  `docs/verification/evidence/v2-p17e4-mysql-page-control.txt` and closes. The block's opening
  commit is `OPEN=586c654cbca311bf2022fc50112635ad0405c087`.
- **Supersedes / amends:** **amends** the row's *"a confirmation naming every entry added and
  removed"* -- three lists, not two (Q2, decision 2) -- and its *about 225k* (Q5, decision 5);
  **amends Q5's shape** by the split answer: three sessions become four, 1, 2a, 2b and 3
  (decision 7). **Applies** `0177` decision 7 determination 4 (3306 a prefill, never a default),
  `0090` decision 5 (a credential NAME only), `0146` decision 3 and `0152` decision 5 (Save inert
  until a read, every save confirmed by naming what changes) and `0101` decision 7 (a new pane
  inside an existing step, nothing renumbered) as written. **Discharges** the page-control half of
  `0177`'s standing obligation 2 (*Standing obligations*, item 2, line 492 -- `0177` has no label
  spelled `SO-2`; the brief's `SO-2` names that item), the half `0186` left undischarged and gave
  to this row. **Makes true, within the reach stated under *The offline guard*,** `0186` line 799
  and `P17-E3`'s brief line 199 (its F14), without editing either.

---

## Context -- measured at session 2a's open

At `SESSION_OPEN=3ea93f59c3b596fab34ac4e7887bd3461a4cc622`, 2026-09-19T17:21:57Z: tree clean,
`main` ahead 53 of the local `origin/main` ref (`734c10a`), three worktrees; two commits since
the block's OPEN (`438ee59`, `3ea93f5`); highest record `0186`, no `0187-*` (count 0, exit 1);
LOCAL-ONLY marker at `docs/verification/GITHUB_PAUSED.md` line 3; no evidence file (`ls` exit 2);
board PASS 245 rows; the row at `PROGRESS.md` 556 (`todo`, spec set, `proof:-`); the trial log
`data/p17-r4-trials.log` (gitignored, `.gitignore:38`) 47 records, 0 `"passed":false` (exit 1).
`brief_check.py validate` VALID, facts=27 exit=19 write_set=9 forbidden=81. `precheck.py` 19 OK,
8 DRIFT -- F2, F3, F4, F5, F6, F8, F11, F24, each a fact whose rederive reads a file session 1
changed -- exit 1, output sha256 `b9a9f09a82cfd81aeed8925415423e1c9619c2c2233f94304f43c7e266d4d8df`,
`cmp` against the prompt probe's capture exit 0, and against session 1's `24-precheck-code.txt`
exactly lines 204-205 differ (Findings (j)). The five code files at `3ea93f5`: `index.html`
`739ab67`, `app.js` `c80ad75`, `test_ui_mysql.py` `37251f5`, `test_ui_generate.py` `cd4ce00`,
`test_ui_skeleton.py` `1743c08`; the fifteen suites of E16, 388 passed, exit 0.

What shipped, at session 1's commit: the panel at `index.html` 1543 (its comment from 1523), directly
after `<p id="ingest-findings" role="status"></p>` and inside `<section id="workspace">`; its CSS
from 1346; `CONFIG_MYSQL_URL` at `app.js` 73; the panel's block from 8499 (22 functions); its
wiring inside `start()` (8958) directly after the ingest button's.

## Decision 1 -- Q1: where the panel goes

**Answered: *"Step 2, Ingest a project (Recommended)"*.** Put by the authoring session at the
brief's gate, 2026-09-19. Declined: *"Step 4, beside the AI provider panel"* and *"Step 1,
Connect"*. As applied: `<details id="mysql-panel">`, folded, at `index.html` 1543, after the ingest
findings paragraph and before step 2's closing tag; the six sections are served in their existing
order and nothing is renumbered (`0101` decision 7). Pinned by test 1.

## Decision 2 -- Q2: what the save confirmation lists

**Answered: *"Added, removed and changed (Recommended)"*.** Put at the gate, 2026-09-19. Declined:
*"Added and removed only, as the row says"*. As applied: three lists on the target editor's shape
(`showMysqlConfirm`, against `mysqlRegistered` by name); a connection is *changed* when its name
stays and its line of five fields -- host, port, database, user, credential name, joined by
`mysqlAddress` -- differs (Findings (c) states that line's one blind spot). Amends the row's words.
Pinned by tests 3 and 6.

## Decision 3 -- Q3: how the never-print-the-address rule is kept

**Answered: *"Words only; widen the offline test (Recommended)"*.** Put at the gate, 2026-09-19.
Declined: *"Words only; a check for this panel alone"* and *"Print the address on the page"*. As
applied: S3 describes the file key in words; no served byte of `index.html` or `app.js` spells a
scheme separator (both count 0); the offline guard gains one assertion (*The offline guard*).

## Decision 4 -- Q4: what the panel says about the commands

**Answered: *"Name both commands and say the limit (Recommended)"*.** Put at the gate, 2026-09-19.
Declined: *"Name both commands only"* and *"Name no command"*. As applied: S1, S2, S4 and S11.
The sentence goes stale when a later row gives the installed product a door; `P17-E5` owns it.

## Decision 5 -- Q5: the size and the split

**Answered: *"Three sessions: ~230k, ~220k, ~180k (Recommended)"*;** re-put the same day after a
correction (the first put said the last three rows had been priced closer to the line than this,
which was false) and answered **"Keep three sessions (Recommended)"**. Declined: *"Two sessions:
~285k, then ~205k"* and *"As the row says: ~310k, then ~180k"*; at the re-put, four sessions and two
sessions. Amends the row's *about 225k*. Its shape is amended in turn by decision 7.

## Decision 6 -- Q6: the executing model

**Answered: *"Opus 5 (Recommended)"*.** Put at the gate, 2026-09-19. Declined: *"Fable 5.1"*. As
applied: sessions 1 and 2a ran on Opus 5, named first; 2b and 3 are owed the same.

## Decision 7 -- the split after session 1's 270k stop

Put by session 1 after its commit `438ee59`, alone, because its meter read 280935 after the green
Method 7 (the brief's *Size* halt condition). **Answered 2026-09-19: *"Split session 2 in two
(Recommended)"*.** Declined: *"Keep three sessions as the brief says"* and *"Keep three, read with
Bash windows"*. The option as put: *2a: record 0187, the text review and the board row, then commit.
2b: the ten drills, then commit. Session 3 is unchanged.* Recorded in the brief at `3ea93f5`. It
amends Q5's shape: four sessions, 1, 2a, 2b and 3.

## Decision 8 -- where 2b's drill results are written

Put by the session that wrote session 2a's prompt, 2026-09-19, because decision 7's answer left it
open. Question, verbatim: *"Session 2a writes record 0187 but does not run the ten mutation drills
(2b does). Where should the drill results end up?"* **Answered: *"2b adds them to 0187
(Recommended)"*.** Declined: *"Results in 2b's hand-off only"*. As applied: this record carries the
drills as a plan, marked *run in session 2b* (*Mutation drills*); session 2b fills in each result
here and commits the record with its hand-off.

## The offline guard

**What it refused before, verbatim (brief F5's claim, after its label):** *"test_ui_skeleton.py 213's strict branch asserts
exactly four absences: http:// (254), https:// (255), a double quote then // (258) and a single
quote then // (259). It does NOT refuse mysql:// or any other scheme. The strictly scanned files
hold no scheme separator at all -- index.html, app.js and both fixtures each count 0 (grep exit 1,
the passing absence) -- while the two vendored files are digest-checked, not scanned
(test_ui_graphview.py 69, 72). So one added assertion refusing the separator passes today and
cannot fail until a byte spells one"*.

**The assertion added** (session 1, `test_ui_skeleton.py` line 272 at this commit):
`assert "://" not in body, url`, after the four, in the strict branch of
`test_no_served_asset_reaches_a_network_origin`, with one docstring paragraph. It was green before
any markup existed, as F5 predicts; its watched failure is drill 6.

**The three sentences (brief F6), none edited:** `0186` line 799 (*Forwards*: *"refuses any URL
scheme in a served asset"*); `P17-E3`'s brief line 199 (its F14, the same words); and the
provider panel's comment, `index.html` line 2001 at this commit (*"refuses any scheme in a served
asset"*). **The reach they now have is narrower than their words** (Findings (a)): true for every
scheme written with the separator, in every file the guard scans strictly. A scheme written
without it (`mailto:`, `data:`) passes, and the two vendored files are proven by digest, not
scanned -- `cytoscape.min.js` carries four `http://`, as the test's own docstring says. The brief's
*"the added assertion makes all three true"* is corrected to that.

## The statement list -- as served, with each source as the refutation read opened it

Served in six `<p class="help">` paragraphs (S1-S3, S4, S5-S6, S7-S8, S11, S12), the two
empty-list paragraphs (S9, S10) and one confirmation lede (S13); test 10 compares each whole.

| Id | Where served | Source, as opened at `3ea93f5` |
|---|---|---|
| S1 | help 1 | `0186` decision 1 (103-110): the console command, no route, no job |
| S2 | help 1 | `backend/app/mysql/__main__.py` 44, the usage line `introspect <name>` |
| S3 | help 1 | `0186` *The allowlist* (581-596: six SELECTs on `information_schema` and `VERSION()`), decision 2 (112-120: project = the connection's name, file key from name and database), `__main__.py` 91-92 (the four counts) |
| S4 | help 2 | `docs/runbooks/target-machine-setup.md` 111-112 and 118-120; `0186` *The door* (621, 639-640) |
| S5 | help 3 | `backend/app/mysql/driver.py` 101 (`ssl=ssl.create_default_context()`); `0186` decision 18 (307) |
| S6 | help 3 | `BLUEPRINT_V2_5.md` line 170 (*"introspection uses a read-only account (recommended and documented)"*) |
| S7 | help 4 | `config_store.py` 546-549 (`MysqlConnectionList`, no minimum length: an empty list is allowed); `POST` replaces whole; `0186` decision 20 (iii) |
| S8 | help 4 | `0186` decision 2 (118-120) and *Forwards* (809-810) |
| S9 | `#mysql-registered-empty` | `0186` decision 20 (ii), `__main__.py` 57; the target editor's empty sentence, `index.html` 2386-2387 |
| S10 | `#mysql-editor-empty` | the folder editor's empty sentence, `index.html` 2548-2549 |
| S11 | help 5, under the credential box | `0090` decision 5 (200-206); the provider sentence, `index.html` 2027-2031; `credentials.py` 279 (*"API key (input hidden): "*) and 321 (`{set|delete} <name>`); `introspect.py` 75 |
| S12 | help 6 | the target editor's add sentence, `index.html` 2439-2440, *row* made *connection* and *written* made *saved* |
| S13 | `.confirm-lede` | the target confirmation's lede, `index.html` 2451-2452, verbatim |

**The script's texts**, set by `textContent`, each as the brief lists it: *Reading the registered
connections...*; *This is what is registered now. Editing below changes nothing until you save.*;
*Not loaded.* with `refusalMessage(result, "The backend refused to read the registered
connections")` or *Could not reach the backend to read the registered connections. Nothing has
been changed.*; the token sentence; the sender's guard and the confirmation's guard (each opening
*Nothing has been sent.*); *Saving the list...*; *Saved. This is what is registered now.*; *Not
saved. The registered list is unchanged.* with `refusalMessage(result, "The backend refused the
list")` or *Could not reach the backend to save the registered connections.*; the two confirmation
statuses; *Cancelled. Nothing was sent and the registered list is unchanged.*; *Added to the list
below. Nothing is saved until you press Save.*; the change lines in the command's own `list` form
(`0186` decision 20 (i)); *nothing* for an empty list. **The two guards set *Not saved.* on its
own** -- ruled on the list (Findings (d)).

## The pins

Twelve in `backend/tests/test_ui_mysql.py`, each red against the page before the panel existed
(session 1, capture `11-red-mysql.txt`, `a4566087...`: 12 failed, no collection error) and green
after (`17-green-mysql.txt`, `5859ec36...`): (1)
`test_the_panel_is_folded_inside_step_two_below_the_ingest_controls`; (2)
`test_every_element_the_panel_names_is_served_exactly_once`; (3)
`test_the_registered_table_and_the_editor_carry_every_field_of_the_entry`; (4)
`test_save_is_inert_until_a_read_has_succeeded`; (5) `test_the_list_is_sent_whole_from_one_place`;
(6) `test_a_confirmed_save_names_what_is_added_removed_and_changed`; (7)
`test_3306_is_a_markup_prefill_and_never_a_page_constant`; (8)
`test_the_panel_takes_a_credential_name_and_never_a_password`; (9)
`test_the_panel_names_the_door_and_says_what_it_needs`; (10)
`test_the_panel_says_the_statement_list_and_nothing_else`; (11)
`test_the_panel_follows_no_job_and_calls_no_journey_helper`; (12)
`test_the_panel_cannot_render_as_an_empty_box`.

**Extended, nothing removed:** `test_ui_generate.py`'s innerHTML tuple gains
`renderMysqlRegistered`, `renderMysqlEditor`, `appendMysqlEditorRow` and `appendMysqlChanges`
under a one-line comment -- red first on *"app.js declares no function renderMysqlRegistered"*
(`13-red-tuple.txt`, `b2f85271...`); and `test_ui_skeleton.py`'s assertion above, **green first,
as F5 predicts** (`14-green-guard.txt`, `f529a66d...`), whose watched failure is drill 6.

## Mutation drills -- ten, each against the committed blob

Run by session 2b (decision 8), in the commit that carries this section, from `drills_2b.py`
(sha256 `86081a2be67c648cc81b466893371975bb3e8f5349613e25f1c877f34bda00a6`, kept outside the
repository beside the captures). Each mutation was one byte-level substitution of an anchor that
the helper's `--check` found exactly once at the run's own HEAD; each catching pin's module ran on
its own (drills 6 and 7 by `-k`); each file was restored by writing its saved bytes back whole --
never `git checkout --`. The blobs drilled are the committed ones at session 2a's commit
`caba562`: `index.html` `739ab67800c0d1966ee8394f6709501498825876` and `app.js`
`c80ad757fef22ac776a8baa3e1f771e7b005c7b9`. After every drill the restored working copy's sha256
equalled the saved bytes' (a working-copy digest, machine-local, used for that comparison only)
and `git hash-object` of the working copy equalled `git ls-files -s`; after all ten
porcelain-lines-after=0, the CR and LF counts of both working copies equalled the counts at open
(`index.html` CR=3024 LF=3024, `app.js` CR=0 LF=9472), and the fifteen suites of E16 ran 388
passed, exit 0. A drill counts as caught only when pytest exited 1 and named the drill's test on a
`FAILED` line (an exit of 2 to 5 reads INVALID, never caught); drills-result=ALL-CAUGHT
not-caught=0. Each line below is the anchor's first line at `caba562`. The captures, outside the
repository under `p17e4-session2b/cap/`, by sha256:

- `drill01.txt` `cf68f2bdbd1d36db47e6e40c5cc9754b9c4b19269495f0746460fbdecfa8d519`
- `drill02.txt` `dc44eb7293b315dbc248b2259105135c391f30f52ba86e92ea5be1ecef28a54e`
- `drill03.txt` `fdf0ebaad06a2d8b9361b6ea32e9c989844aaf6e491f0abfdb22e3271bf94009`
- `drill04.txt` `bc47b5a79d9eabe83441dda93fd473f82184a068a08a501a5f85c5e3b4849b53`
- `drill05.txt` `d6d00a58245c8275c931966622d6129177ddcb13df3eed2c1c3206bb905c7a70`
- `drill06.txt` `18bd6836d04e8ed6370c074ba4df1fdc0d68c313e9e4ce0cacbb8caf16a14ce2`
- `drill07.txt` `a1b595a2675fd3765bfdb82060ca1ca915039835222b5c2a090a2c95aebf8e1b`
- `drill08.txt` `7f8eeaa760ce872a668997842b183118d7232ec59475462e44114f1771c42b2c`
- `drill09.txt` `ce66f36d364a0bd965e21b1001b74a0331c1c53b65d61eef4a2332d2cc54e7f6`
- `drill10.txt` `eb3c05d3896bd5fcbe9c66b9f59e817cd5a35b6b80fc475fd4d4bff9642bb01e`
- `drills-summary.txt` `a568e5f43d590cc59ff321266df1735f043abd46665b1045de08b6f4084e528e`

1. **Save served enabled.** `index.html` 1578: `<button id="mysql-save" type="button" disabled>`
   lost `disabled` (mutated blob `b6d04a0`). `test_save_is_inert_until_a_read_has_succeeded`
   failed at `assert '<button id="mysql-save" type="button" disabled>' in served`; `1 failed, 11
   passed`, exit 1; no other test failed. Restored `739ab67`.
2. **The sender's null guard removed.** `app.js` 8788: `postMysqlConnections`'s
   `if (mysqlRegistered === null) { ... return; }` block (8789-8798) removed, the function's own
   line kept (`f11fe16`). `test_save_is_inert_until_a_read_has_succeeded` failed at
   `assert "mysqlRegistered === null" in sender, (`; `1 failed, 11 passed`, exit 1; no other test
   failed. Restored `c80ad75`.
3. **The changed list dropped.** `app.js` 8896: `appendMysqlChanges("mysql-confirm-changed",
   changed);` removed from `showMysqlConfirm` (`f66d95b`).
   `test_a_confirmed_save_names_what_is_added_removed_and_changed` failed at
   `assert f'appendMysqlChanges("{list_id}", {lines});' in confirm, list_id`; `1 failed, 11
   passed`, exit 1; no other test failed. Restored `c80ad75`.
4. **3306 copied into the script.** `app.js` 8929-8931, the tail of `addMysqlConnection` (8920):
   `el("mysql-new-port").value = "3306";` added after its `syncMysqlEditorEmptiness();` (8931)
   (`6bd5997`). `test_3306_is_a_markup_prefill_and_never_a_page_constant` failed at
   `assert "3306" not in script, "app.js holds a copy of the port prefill"`; `1 failed, 11
   passed`, exit 1; no other test failed. Restored `c80ad75`.
5. **A password field.** `index.html` 1644: `<input id="mysql-new-credential" type="text"` became
   `type="password"` (`2095328`). `test_the_panel_takes_a_credential_name_and_never_a_password`
   failed at `assert '<input id="mysql-new-credential" type="text"' in panel`; `1 failed, 11
   passed`, exit 1; no other test failed. Restored `739ab67`.
6. **The address printed -- the watched failure of Q3's assertion.** `index.html` 1551, S3's
   line: `filed under the` became `filed as mysql://&lt;name&gt;/&lt;database&gt; under the`
   (`491b686`). Run as `test_ui_skeleton.py -k network_origin`:
   `test_no_served_asset_reaches_a_network_origin` failed with pytest's `>` marker on
   `assert "://" not in body, url` -- the assertion session 1 added (decision 3) -- and the run
   printed no other `>` line, so the failure is that assertion's and no earlier one's; `1 failed,
   9 deselected`, exit 1. The verdict required that marker. Collateral, recorded and not judged:
   `test_ui_mysql.py` whole, `1 failed, 11 passed`, exit 1 --
   `test_the_panel_says_the_statement_list_and_nothing_else` at
   `assert helps == list(HELP_PARAGRAPHS), helps`, the whole-paragraph comparison seeing the
   reworded S3. Restored `739ab67`.
7. **innerHTML in a renderer.** `app.js` 8607 in `renderMysqlRegistered` (8599): `clear(body);`
   became `body.innerHTML = "";` (`4ae837b`). Run as `test_ui_generate.py -k inner_html`:
   `test_no_new_view_uses_inner_html` failed at
   `assert "innerHTML" not in _function_body(script, view), view`; `1 failed, 49 deselected`,
   exit 1. Collateral, recorded and not judged: `test_ui_mysql.py` whole, `1 failed, 11 passed`,
   exit 1 -- `test_the_registered_table_and_the_editor_carry_every_field_of_the_entry` at
   `assert "innerHTML" not in render`. Restored `c80ad75`.
8. **The error box put in a boxed list.** `index.html` 186: `#browse-error, #job-error,
   #generate-error,` became `#browse-error, #mysql-error, #job-error, #generate-error,`
   (`e4f8587`). `test_the_panel_cannot_render_as_an_empty_box` failed at
   `assert f"#{element_id}" not in selector_list, element_id`; `1 failed, 11 passed`, exit 1; no
   other test failed. Restored `739ab67`.
9. **The credential name not read back.** `app.js` 8709-8710 in `readMysqlEditor` (8691):
   `user: String(inputs[4].value).trim(),` and `credential_name: String(inputs[5].value).trim()`
   became `user: String(inputs[4].value).trim()` (`4bc8e1e`).
   `test_the_registered_table_and_the_editor_carry_every_field_of_the_entry` failed at
   `assert re.search(rf"\b{field}:", reader), (`; `1 failed, 11 passed`, exit 1; no other test
   failed. Restored `c80ad75`.
10. **A second sender.** `app.js` 8898 in `showMysqlConfirm` (8856):
    `postJson(CONFIG_MYSQL_URL, readToken(), { connections: wanted });` added after
    `pendingMysqlConnections = wanted;` (`6636980`). `test_the_list_is_sent_whole_from_one_place`
    failed at `assert script.count("postJson(CONFIG_MYSQL_URL") == 1, (`; the same run also failed
    `test_the_panel_takes_a_credential_name_and_never_a_password` at
    `assert callers == ["loadMysqlConnections", "postMysqlConnections"], callers`, the URL
    constant now named in a third function; `2 failed, 10 passed`, exit 1. Restored `c80ad75`.

No drill escaped and none read INVALID; no pin was edited and no drill was run twice.

## Choices made in flight -- session 1, under section 6.4

Each reversible and adding no contract, each pinned:

- Test 10 compares each help paragraph, both empty-list paragraphs and the lede WHOLE
  (whitespace-normalised), not by phrase: the brief's *"and nothing else"*. Test 8 asserts that
  exactly `loadMysqlConnections` and `postMysqlConnections` name a URL constant and that no panel
  function quotes a path.
- The panel's functions are derived by name (`MYSQL_FUNCTION`, 22 found, floor 20) and the element
  set likewise (20 found, the brief's floor), never hand-listed.
- The table and cell CSS copies `#sitl-roots-*`'s values; `.mysql-heading` copies `.sitl-heading`.
- The panel's comment says *the port box's prefill* without the digits, so `index.html` holds 3306
  exactly once (test 7). `addMysqlConnection` clears the five boxes through five `el("mysql-...")`
  literals, so test 2's derivation sees each id.

## Findings -- the refutation read, session 2a

Every source in the table above was opened at `3ea93f5`; each statement and each script text was
read as served (`index.html` 1523-1683, `app.js` 69-73, 8499-9009), and so were the three
docstring surfaces. **Two prose defects were fixed, both in test docstrings; no served byte and no
assertion changed.**

- **(a) Fixed.** `test_ui_skeleton.py`'s added paragraph said the assertion made the three F6
  sentences true. It makes them true only within its reach (*The offline guard*). The paragraph
  now says so and names this section; 378 -> 381 lines, CR=LF both before and after, 0
  non-ASCII.
- **(b) Fixed.** Test 5's docstring said *"Exactly one call posts to the path"*; the assertion
  counts `postJson(CONFIG_MYSQL_URL`. Now *"Exactly one `postJson` to the path"*. The reach: a
  raw `fetch` POST inside a function whose name lacks *mysql*, or inside `loadMysqlConnections` or
  `postMysqlConnections` themselves, would pass tests 5 and 8; inside any other panel function,
  test 8 catches it.
- **(c) Not fixed -- under *Not decided here*.** The confirmation compares the five fields through
  `mysqlAddress`, which joins them with spaces. Two entries whose fields differ can join to the
  same line when a field holds a space followed by a later field's key and `=` -- for example
  database `d user=u` with user `x`, against database `d` with user `u user=x`. Such a change would
  be named in none of the three lists. `database` and `user` carry lengths and no character
  pattern (`config_store.py` 494, 497; `0177` standing obligation 2 says the entry carries none),
  so both entries are ones the backend accepts. The target editor has the same shape
  (`sitlAddress`, `app.js` 5498), as does the command's own `list` line. Not fixed here: the brief
  fixes the comparison through `mysqlAddress` (test 6 pins that line) and fixing one editor would
  part it from its template.
- **(d) The *Not saved.* ruling.** The two guards (`app.js` 8790 and 8860) set *Not saved.* alone.
  It is the first sentence of the listed text *Not saved. The registered list is unchanged.*,
  word for word, and the statement list's unit is the sentence. It is also true where it is
  said: the guard returns before `postJson`. **Ruled on the list; no change.**
- **(e) Read, not changed.** *Added to the list below* (the status) and S12's *on the list above*
  (the help under the add row) are each true from where they are served: the status paragraph
  sits above the two tables, the S12 paragraph below the editor.
- **(f) Read, not changed.** S11's *a credential the tool already holds* is true when the name is
  used: `introspect.py` 75 loads it when the command runs, and nothing on the page or at Save
  looks it up (`0090` decision 5). The provider's sentence says the same. Not wider than its source.
- **(g) Recorded, not marked on the page.** S5 rests on `driver.py` 101 and `0186` decision 18. A
  real server's certificate refusal is owed to the live smoke (`0186` finding (g), `SO-1`), and
  the page cannot mark it without an off-list sentence.
- **(h) Read, not changed.** S4 names necessary conditions, not all of them. The runbook also
  names `python.exe` allowed by the site's application control (120), and the dependencies must be
  installed. So S4 says less than its source, not more.
- **(i) Read, not changed.** S8 says what renaming does (`0186` decision 2). Rows that disappear
  later, by a store rebuild or by introspecting the old name again, disappear through another
  action.
- **(j) The precheck-before-staging correction.** Session 1's hand-off said a byte-identical body
  against its `24-precheck-code.txt` (`b6610e91...`) is session 2's check. It cannot be: session
  1 ran precheck before `git add`, while `test_ui_mysql.py` was untracked, so F11's second command
  read `0` / `module-exit=1` then and reads `1` / `module-exit=0` now (lines 204-205, the only
  difference). The check is the session-2a prompt probe's capture, `cmp` exit 0.
- **(k) Read, not changed.** The code comments *"What the engineer typed, verbatim"* (`app.js`
  8552, 8921) sit over code that trims. They are the target editor's own words (5095, 5539). The
  statement list governs served prose, not comments.

After the fixes: the twelve pins 12 passed; `-k inner_html` 1 passed; `-k network_origin` 1
passed; the fifteen suites 388 passed, exit 0; ruff exit 0; mypy exit 0 (234 source files); the
ten drill lines re-derived, unchanged (`diff` against the probe's, exit 0).

## Traps met

- **Session 1 passed 270k.** `get_usage` read 96128 after Method 1, 216125 after Method 3, 280935
  after the green Method 7 and 303267 at `438ee59`, against about 230k priced. The Read tool's
  results carried the claude-mem plugin's past-observation blocks; reading windows through Bash
  did not. The cause is inferred from the meter, not proven. Session 2a read in Bash windows only:
  98331 after its open, 151908 after reading the brief and the form, 207643 after the refutation
  read's reading.
- **A precheck taken before staging is not a later session's baseline** (Findings (j)).

## Not decided here

The brief's Left-off table, with one row added by Findings (c):

| Left off | Owner |
|---|---|
| A Run control that introspects from the page; a route, a job | the candidate route row, `P17-E5`, which also owns rewriting S1, S2 and S4 |
| Checking on the page that a credential name exists in the store | -- (declined by record, `0090` decision 5) |
| Checking a connection's fields before Save | -- (the backend's `422` judges; a page check would be a second judge) |
| A per-connection CA or any TLS setting on the page | a later row with the certificate question (`0186` *Forwards*) |
| Showing which connections have been introspected, or their counts | a later row if wanted |
| The stale *"the FOURTH and last path under this prefix"* comment above `CONFIG_REPLAY_URL` | a candidate cleanup |
| Running the command with the backend stopped | `P17-E5` |
| A comparison that cannot be fooled by a field holding a space and a later key (Findings (c)), in both editors at once | a candidate row; until then the three lists compare the joined line |

## Consequences

- An engineer registers a MySQL connection on the page instead of posting JSON by hand. Nothing on
  the page connects to a database.
- `test_ui_skeleton.py`'s strict branch refuses `://` in every file it scans strictly, so a later
  row that wants an address on the page has to argue past it under a record.
- Session 2b fills in *Mutation drills*; session 3 reads E1 to E19 against `OPEN=586c654`.
