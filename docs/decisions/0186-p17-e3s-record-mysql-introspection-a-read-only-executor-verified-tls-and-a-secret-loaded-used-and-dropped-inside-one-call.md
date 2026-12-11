# 0186 -- `P17-E3`'s record: MySQL introspection, the driver and the credential path -- a read-only executor that cannot leave `information_schema`, verified TLS by the operator's answer, and a secret loaded, used and dropped inside one call

- **Status:** accepted
- **Date:** 2026-09-19
- **Block:** `P17-E3`, lane `L2`, `attended`, **safety-critical** (`0184` decision 3, carried
  as-answered): the credential path, the read-only executor and the door, with no section-6.4
  latitude on any of the three. It adds one package, `backend/app/mysql/` (five modules), the
  dependency pair and its two regenerated locks, the recording fake and five pin modules, and
  one line of `mypy.ini` (decision 12). **Not lane L1:** nothing under `backend/app/graph/` or
  `backend/app/routes/` is in the block diff and no store method is added -- the producer
  calls the existing `GraphStore.index_file` (brief F9, E8, E9). **Not an envelope row:** no
  route, no contract, the operations count stays 50 (brief F11, E10).
- **Model:** Opus 5 (`claude-opus-5`) in every execution session -- Q3's answer -- each checked
  first, before any read or edit, and named in the session's first line. The brief was authored
  on Fable 5.1 (`claude-fable-5-1`).
- **Decided by:** the operator. Five determinations at the brief's authoring gate on 2026-09-18
  (decisions 1 to 5); four answers carried as-answered from `P17-E`'s gate (decision 6); eleven
  questions put in flight by session 1 (decisions 7 to 17); the network question 8a and a split
  put by session 2a (decisions 18 and 19); the door, the census and a split put by session 2b
  (decisions 20 to 22); a split put by each of sessions 2c, 2d and 2e (decisions 23 to 25);
  and the commit question session 2e put after its split (decision 26).
  Every answer put in this row took the recommended option (S1-Q9's first two puts were
  answered with questions, decision 15); of the four carried, *"PyMySQL plus cryptography"*
  did not (decision 6). Four producer choices were made in flight under section 6.4, off the
  three surfaces -- two pinned by session 2a, two by session 2b -- and are listed under
  *Choices made in flight*; nothing on the three surfaces was decided in flight.
- **Helpers:** none. Every execution prompt forbade them -- *"Fresh process, solo: no helpers
  and no Workflow, and ultracode does not override that"* -- and the prompts governed.
- **Runs in eight sessions**, all LOCAL-ONLY under `0176` (no push, no ledger entry, no CI
  watch): session 1, committed at `05dbd05` (the dependency, the locks, the driver, the fake,
  the executor, the credential path and their pins); session 2a at `3f0e35a` (verified TLS, the
  producer, the command and their pins); session 2b at `2b3ce37` (the door pins, the producer
  pins, the read of the code texts, the seven drills); session 2c at `b9dcde1` (this record
  alone); session 2d at `caf962c` (the board row and the obligation line); session 2e at
  `c1be803` (the fixes from the record's refutation read, and decisions 23 to 25); session 2f,
  the commit that carries this amendment (decision 26, the checks and the targeted suites, and
  the pin sentence under *Context* rewritten from its own run); session 3 assembles
  `docs/verification/evidence/v2-p17e3-mysql-introspection.txt` and closes. The block's opening
  commit is `OPEN=419aa20dd9110b63cf9794a3f7868faf5e629fe3`.
- **Supersedes / amends:** **amends `0184` decision 5** -- the page control moves from `P17-E3`
  to `P17-E4` by Q4's answer (decision 4) -- **and `0177` decision 8**, the same move one row
  further. **Applies** `0029` decision 1 (the console command as the door), `0184` decision 2
  (PyMySQL plus cryptography) and `0184` decision 3 (the credential path is safety-critical) as
  written. **Of `0177` SO-2's three obligations, discharges two**: the page control is **not**
  discharged here -- it is `P17-E4`'s by Q4, and that row owes it; the read-only session is
  discharged by the preamble (*The allowlist*; a real server's acceptance of it is owed to
  SO-1); the parameterised queries are discharged by the
  schema bound beside the text, with finding (b): PyMySQL interpolates client-side with its own
  escaping, so "bound" is not a server-side prepared statement. **Amends the brief's shape where
  an answer or a measurement changed it**, by brief line: 66 (the write_set gains `mypy.ini`,
  S1-Q6); 250 (E3: `pymysql.__version__` prints `2.2.8` -- a measurement in session 1, not an
  answer; corrected under *Traps met*); 253 and 545 (seven
  arguments become eight, 8a); 289 and 689 (*"over a plain connection"* becomes over verified
  TLS, 8a); 448-449 (`ConnectionParams` gains `name` and `credential_name`, S1-Q7); 453-455
  (*"No TLS argument"* superseded, 8a); 473-478 (a failed preamble closes and refuses, and `run`
  on an executor that is not open raises, S1-Q8); 481-484 (no `from`: the error is raised
  outside the `except`, S1-Q2); 489-494 (any load failure, not only the two errors, S1-Q10);
  535-541 (the fake records a digest of the password, S1-Q3); 553-555 (a counting stand-in and a
  wiring pin, not `store_api_key` under a tmp data dir, S1-Q9); 617 (the Left-off TLS row moves
  in, 8a); 759 (*"No triggers, events, TLS, foreign-key edges, view columns, row caps"*: TLS
  moves in, 8a). **S1-Q1, S1-Q4, S1-Q5 and S1-Q11 changed no brief line**: S1-Q1 added the
  blanking in the driver, S1-Q4 added `repr=False`, S1-Q5 moved five pins to session 2, S1-Q11
  added the gate that became 8a. The second session's five splits (decisions 19 and 22 to 25)
  are the brief's own *Size* halt condition (741-743) at work, not an amendment of it.

---

## Context -- measured at session 2c's open

- **State:** `HEAD 2b3ce37` (session 2b's commit), tree clean, `main` ahead 44 of `origin/main`
  (`734c10a`; `git ls-remote` agrees), three worktrees. Board PASS at 245 rows; `P17-E3` at
  `PROGRESS.md` 555 (`todo`, `proof:-`), `P17-E4` at 556; the Standing obligations heading at
  633 with 23 bullets, the last at 988; Candidates at 1011. Highest record `0185`. The LOCAL-ONLY
  marker at `GITHUB_PAUSED.md` line 3. `PROGRESS.md` 727037 bytes, 2262 LF, CR 0, 5242
  non-ASCII; the brief 1530 lines, 147498 bytes, LF, 0 non-ASCII.
- **Precheck:** `brief_check.py validate` -- `VALID`, 24 facts, 16 exits, 21 `write_set`, 73
  `forbidden`. `precheck.py` -- 20 OK, 4 DRIFT (F1, F10, F21, F24), exit 1; its worktree parent
  `C:/Users/maddv/Projects/precheck-tmp-p17e3s2c` was removed after. Every OK fact's live output
  was read against its claim's own numbers; all hold, and F2 still prints one lock's line 2 (the
  one-stream `sed`, *Traps met*). Each drift is this row's own deliverable: **F1** -- `pymysql`
  named in 11 tracked files under `backend/` (`__main__.py` names `PyMysqlDriver`, a name and
  not an import; E4's import count is 1), `mysql` 1 in the five dependency files and 0 in the
  build list and its lock, `cryptography` 1, 1, 1, 2, 2, the build lock's `fastapi` 0; **F10** --
  two callers of `index_file`, `project_walk.py:479` and `backend/app/mysql/introspect.py:300`,
  the second the one the claim itself says this row adds; **F21** -- the five session-1 blobs
  `ba87247`, `c3387a2`, `72a2a52`, `309b639`, `e61a628`; **F24** -- five package paths and five
  new test modules beside `test_mysql_config_route.py`.
- **The trial log** (`data/p17-r4-trials.log`, gitignored): 45 records, `"passed":false` 0
  (exit 1), 45 true. `P17-R4` stays blocked.
- **No MySQL server on this machine**, re-measured at 2026-09-19T12:47:45Z: `netstat` `:3306`
  exit 1; `where.exe mysql` and `mysqld` exit 1; no `docker`; `sc.exe` 304 services, one
  alternation `mysql\|maria` exit 1. **No session of this row reached a live server, and
  nothing in this record claims one did.**
- **The package at `2b3ce37`:** five modules, 738 lines. **The targeted suites were run by
  session 2f** at `HEAD c1be803`, nothing under `backend/` having moved since `2b3ce37`
  (`git diff --quiet 2b3ce37 -- backend` and its `--cached` form, exit 0 each, just before the
  run): the five new mysql modules and E15's nine in one `pytest -q` call printed
  `366 passed in 15.28s`, exit 0. Pins per module, counted by session 2f with
  `pytest --collect-only -q`: driver 9, executor 21, credential path 28, introspect 18,
  command 15. Session 2b's run at `2b3ce37` (its capture 16) had printed 366 passed;
  sessions 2c, 2d and 2e ran no suite.

## Decision 1 -- Q1: the door

**Answered: *"A console command first, on 0029 D1's precedent (Recommended)"*.** As applied:
`python -m backend.app.mysql list` and `python -m backend.app.mysql introspect <name>`, on
`credentials.py`'s no-`argparse` shape; no route, no contract, no job; the envelope stays at 50
operations. The cost stated at the gate stands and is under *The door*: the installed product
has no door. **Declined:** *"A user-gated route and a Run control on the page"* and *"Both, in
order: the command here, the route as a later row"*.

## Decision 2 -- Q2: an introspected node's project and file

**Answered: *"The connection's name is the project; the file is mysql://<name>/<database>
(Recommended)"*.** As applied: `file_key` (`introspect.py` 97) returns
`mysql://<name>/<database>`; the command writes with the connection's name as the project
(`__main__.py` 85); the key passes `_check_repository_relative` (brief F9) and the round trip
reads the rows back by it. The cons accepted at the gate stand: a project with no directory;
renaming a connection re-keys every node and the old rows stay until the old name is
introspected again or the store is rebuilt; the source window refuses these nodes.
**Declined:** *"A workspace project named on the command"* and *"Put it back to me after the
executor exists"*.

## Decision 3 -- Q3: the executing model

**Answered: *"Opus 5 (Recommended)"*.** As applied: every execution session on `claude-opus-5`,
checked first. **Declined:** *"Fable 5.1"*.

## Decision 4 -- Q4: the size and the split

**Answered: *"Two rows: P17-E3 in three sessions (about 235k, 230k, 105k); P17-E4 the page
control, dep P17-E3, about 225k (Recommended)"*.** As applied: `P17-E4` holds the
`/config/mysql` page control, which amends `0184` decision 5 and `0177` decision 8; the second
session was split five times by the operator's answers (decisions 19, 22, 23, 24 and 25), so
the row runs in eight sessions -- 1, 2a, 2b, 2c, 2d, 2e, 2f and 3. **Declined:** *"One row, three sessions (about 235k,
285k, 105k): the page control stays here"* and *"One row, split at the evidence as the row
says: about 365k in session 1"*.

## Decision 5 -- Q5: where the live-smoke obligation is recorded

**Answered: *"A line under PROGRESS.md's Standing obligations and in record 0186
(Recommended)"*.** As applied: *Standing obligations* below, and one line added as the last
bullet of `PROGRESS.md`'s Standing obligations in session 2d's commit, `caf962c`; both say the smoke runs
over verified TLS (decision 18). **Declined:** *"Its own board row, blocked until a server
exists, on P17-R4's shape"* and *"Both"*.

## Decision 6 -- the four answers carried from `P17-E`'s gate, as-answered and not re-put

*"Three rows (Recommended)"* (`0184` decision 4); *"PyMySQL plus cryptography"* (`0184`
decision 2 -- **not** the recommended PyMySQL alone; applied as `PyMySQL==1.2.3` and
`cryptography==50.0.1`, the release current on PyPI when session 1 read it at
2026-09-18T23:15:56Z); *"Yes, the credential path is (Recommended)"* (`0184` decision 3; applied
as this record, `attended`, the frontier floor, no section-6.4 latitude on the three surfaces);
*"With the introspection row, P17-E3 (Recommended)"* (`0184` decision 5) -- re-shaped by Q4's
answer at this row's gate, by the operator's own choice: the page control is `P17-E4`'s.

## Decision 7 -- S1-Q1: the password PyMySQL keeps

Session 1 put eleven questions in six calls. **Each question below is quoted from session 1's
transcript**, extracted read-only by session 2c into `p17e3-session2c/cap/06-s1-questions-full.txt`
(sha256 `b1ca92331ea5a84377a9036f6280be9fe7c95966c5482aee7c8926c76131ff37`; 13 questions,
because S1-Q9 was put three times); the answers are quoted from the same extraction and agree
with session 1's capture 21 (`7c35a8e3...`). Options are named in the order put, the recommended
first; their descriptions are whole in the extraction.

Question: *"PyMySQL keeps the MySQL password inside its own connection object for as long as the
connection is open (it re-uses it to reconnect). The brief assumed the password is gone once
connect_named returns. What should the driver do?"* Options: *"Blank it after connect
(Recommended)"*, *"Record it, change no code"*, *"Stop the row, re-gate it"*. **Answer: *"Blank it
after connect (Recommended)"*.** As applied: `driver.py` 103 sets `connection.password = b""`
once `pymysql.connect` returns (PyMySQL 1.2.3 keeps it as latin-1 bytes, `connections.py`
312-314). The option's stated con -- that no pin against the real library could see the
blanking without a server -- was overtaken in session 1: a real never-connected PyMySQL
`Connection` (`defer_connect=True`) pins the attribute
(`test_a_real_pymysql_connection_keeps_the_password_where_the_driver_blanks_it`), beside
`test_pymysql_copy_of_the_password_is_blanked_once_connect_returns`. The option's other stated
cons were accepted with the answer, and no pin holds them: *"reconnect is disabled, which we
never use"*, and the bytes may sit in memory until garbage collection.

## Decision 8 -- S1-Q2: the error chain

Question: *"The brief says the error type chains the driver's exception ('from'), but also pins
that the chained cause never contains the password, while the fake deliberately puts the
password in its error text. Both cannot hold. Which way?"* Options: *"Drop the driver error
(Recommended)"*, *"Keep type and error number"*, *"Keep 'from', drop the pin"*. **Answer: *"Drop
the driver error (Recommended)"*.** As applied: `MysqlIntrospectionError` is raised outside the
`except` at every stage (`executor.py` 174, 182, 189, 192, 199; `introspect.py` 78-79), so it
carries no `__cause__` and no `__context__`. The con accepted: a wrong password and an
unreachable host read the same to the engineer.

## Decision 9 -- S1-Q3: what the fake records

Question: *"The credential pin must prove the password reached the fake driver AND that no object
(the fake driver included) still holds it afterwards. How should the fake record what it
received?"* Options: *"Digest, not the value (Recommended)"*, *"Keep params, census skips
fake"*. **Answer: *"Digest, not the value (Recommended)"*.** As applied: the fake keeps a SHA-256
of the password it was handed, and
`test_the_secret_is_loaded_once_by_name_and_reaches_the_driver` compares it with the sentinel's
digest; the attribute census then covers the fake too.

## Decision 10 -- S1-Q4: the params repr

Question: *"ConnectionParams is a frozen dataclass holding the password; by default its printed
form (repr) includes every field, so any log or traceback that prints the object would print the
password. Hide it?"* Options: *"Hide password in repr (Recommended)"*, *"Leave as the brief
lists"*. **Answer: *"Hide password in repr (Recommended)"*.** As applied: `driver.py` 48,
`password: str = field(repr=False)`; `test_connection_params_never_print_the_password`.

## Decision 11 -- S1-Q5: when the producer's and the command's credential pins are written

Question: *"Some credential pins in your step 6 (the password absent from the producer's nodes and
warnings, from logs over a whole introspection, and from both output streams of the command) need
code that is session 2's: introspect() is a stub now and the command does not exist. Where should
those pins go?"* Options: *"Session 2 writes them (Recommended)"*, *"Write all now, commit
red"*. **Answer: *"Session 2 writes them (Recommended)"*.** As applied: session 2a wrote them
first in `test_mysql_credential_path.py` and watched them fail on the stubs and on the missing
command module before the code existed (committed at `3f0e35a`; *The credential path*, items 8
to 10).

## Decision 12 -- S1-Q6: mypy and PyMySQL

Question: *"PyMySQL ships no type information, so mypy fails on 'import pymysql' (measured:
import-untyped, exit 1). The brief needs both the import and a passing mypy. The repo already
exempts two such libraries in mypy.ini, but mypy.ini is not in this row's write list. Which
way?"* Options: *"Exempt it in mypy.ini (Recommended)"*, *"Add the type stubs package"*,
*"Import it dynamically"*. **Answer: *"Exempt it in mypy.ini (Recommended)"*.** As applied:
`[mypy-pymysql.*]` with `ignore_missing_imports = True` (`mypy.ini` 43), on the `jsonschema` and
`sqlite_vec` precedent. **The write_set widened by one path, `mypy.ini`** (brief line 66;
`validate` VALID at `write_set` 21); a CRLF working copy edited at byte level, CR 39 to 46. The
con accepted: PyMySQL's calls in `driver.py` go unchecked by mypy.

## Decision 13 -- S1-Q7: the error's fields

Question: *"The error type must name the connection, and the brief's pin says its message holds
'the six fields and the stage', naming the credential NAME at the credential stage. But the
executor is only handed host, port, user, password and database; it never learns the
connection's name or credential name. How should it know them?"* Options: *"Params carry the two
labels (Recommended)"*, *"Re-wrap with the name"*. **Answer: *"Params carry the two labels
(Recommended)"*.** As applied: `ConnectionParams` gains `name` and `credential_name`
(`driver.py` 43-44); the error's fields come from `_Where`, the six non-secret fields (`executor.py`
116); the message reads `<stage> failed for MySQL connection '<name>' (<user>@<host>:<port>/<database>,
credential '<credential name>')` (`executor.py` 109-112). The option's words *"only the seven
arguments E4 pins"* were overtaken by 8a: eight.

## Decision 14 -- S1-Q8: a failed preamble

Question: *"If the READ ONLY preamble fails (or open was never called), nothing in the brief stops
a later query running on that connection. Guard it?"* Options: *"Close and refuse
(Recommended)"*, *"As the brief says, no guard"*. **Answer: *"Close and refuse
(Recommended)"*.** As applied: `open` closes the connection and raises at stage `preamble`
(`executor.py` 176-182); `run` on an executor that is not open raises before the driver (192);
`close` drops a driver error and is idempotent (202). Pins:
`test_a_failed_preamble_closes_the_connection_and_refuses_every_query`,
`test_run_on_an_executor_that_is_not_open_raises_before_the_driver`,
`test_close_drops_a_driver_error_and_is_idempotent`.

## Decision 15 -- S1-Q9: the stored sentinel, put three times

**First put.** Question: *"The credential pins need a stored sentinel password. The brief says
store it with the real Windows credential store (DPAPI) 'as test_llm_provider.py 526 does', but
that test is guarded to skip off-Windows, and CI also runs the backend tests on Linux. A skip guard
trips the row's own no-skip check; no guard fails on the Linux runner. Which way?"* Options:
*"Counting stand-in (Recommended)"*, *"Real DPAPI, Windows guard"*, *"Real DPAPI, no guard"*. The
operator answered with a question: *"Which of these would be the state of the art solution, or
should a better solution be developed?"*

**Second put.** Question: *"Given that, which way for the credential pins' stored sentinel?"*
Options: *"Stand-in plus wiring pin (Recommended)"*, *"Add one real-DPAPI test too"*,
*"Injectable loader instead"*. The operator answered with a second question: *"1. now followed
literally, would it still pass a security audit?"*

**Third put.** Question: *"The credential pins' stored sentinel: go with the layered
approach?"* Options: *"Stand-in plus wiring pin (Recommended)"*, *"Add one real-DPAPI test
too"*. **Answer: *"Stand-in plus wiring pin (Recommended)"*.**

The options changed between the puts: the wiring pin first appears in the second, and the answer
is to the third's two options. Session 1's capture 21 records the three answers on one line and
does not show that. As applied: the behaviour pins replace `introspect.load_api_key` with a
counting stand-in that returns the sentinel for the connection's credential NAME and raises the
real `CredentialNotFoundError` for any other name; `test_the_package_binds_the_real_credential_store`
asserts `introspect.load_api_key is credentials.load_api_key`; no skip guard, so every new pin
runs wherever pytest runs (session 1 measured CI running it on `ubuntu-latest` as well,
`ci.yml` 46-47). **A deviation from the brief's words at 553-555, taken by this answer**; the DPAPI
round trip itself stays pinned by `test_llm_provider.py` 526, on Windows.

## Decision 16 -- S1-Q10: which load failures become the credential error

Question: *"Finding 4: which failures from loading the credential should become the clean
'credential' error with no driver/store text attached?"* Options: *"Any failure
(Recommended)"*, *"Only CredentialError (brief)"*. **Answer: *"Any failure (Recommended)"*.** As
applied: `connect_named` turns any exception from `load_api_key` into `MysqlIntrospectionError`
at stage `credential`, naming the credential NAME, raised outside the `except` (`introspect.py`
74-79); a `UnicodeDecodeError` from the store's decode would otherwise carry decrypted bytes.
Pins: `test_a_missing_credential_is_a_credential_stage_error_naming_the_name`,
`test_any_load_failure_is_a_clean_credential_stage_error`. The con accepted: a programming error
in the store is reported as a credential failure.

## Decision 17 -- S1-Q11: the network, gated before the command

Question: *"Finding 1 (no TLS: an active man-in-the-middle can obtain the password during
caching_sha2 full auth). Session 1 builds no door, so nothing it commits connects to a real
server. What now?"* Options: *"Gate before session 2 (Recommended)"*, *"Halt the row now"*,
*"Record as accepted risk"*. **Answer: *"Gate before session 2 (Recommended)"*.** As applied:
session 1's driver passed no TLS argument, as the brief then said; the gate became 8a
(decision 18), put by session 2a before the command existed.

## Decision 18 -- 8a: verified TLS

Put by session 2a before Method 10, after measuring the installed PyMySQL 1.2.3 source; nothing
was run against a server. Session 2a found the exposure wider than session 1 had: with no `ssl`
argument PyMySQL is in PREFERRED mode (finding (f)). Question, verbatim (the brief's 2a hand-off,
from `p17e3-session2/cap/07-8a-answer.txt`, `48691d7d...`): *"How should the MySQL password be
protected on the network before I build the command? I read the installed PyMySQL 1.2.3 source;
nothing was run against a server. As driver.py stands it passes no TLS setting, and that has two
effects. PyMySQL tries TLS but does not check the server's certificate (connections.py 301-305,
395-398). It also carries on without TLS if the other end offers none (941). So anyone who can
sit between this PC and the database server and interfere with the traffic can get the password
in three ways. (1) Answer with their own TLS certificate: PyMySQL accepts it and sends the plain
password inside that TLS (_auth.py 253-256). (2) Hide TLS and hand over their own RSA key: PyMySQL
encrypts the password to that key. This is the gap session 1 found (_auth.py 258-269). (3) Hide
TLS and ask PyMySQL to switch to the clear-text login method: PyMySQL sends the password as-is
(connections.py 1031-1049, 1103-1105). Someone who can only listen, without interfering, gets
nothing usable from the default MySQL 8 login. Which protection do you want?"* Options:
*"Verified TLS, Windows trust (Recommended)"*, *"Pin the server's public key"*, *"Refuse
unprotected password"*, *"Accept the risk, with an owner"*. **Answer: *"Verified TLS, Windows
trust (Recommended)"*.**

**What it changed.** `PyMysqlDriver.connect` passes an **eighth** argument,
`ssl=ssl.create_default_context()`, fresh per connect (`driver.py` 101): `CERT_REQUIRED`,
`check_hostname` on, the operating system's trust store -- the Windows certificate store on
Windows, which is Python's documented behaviour, pinned here by the context's settings and not by
a handshake. Handed a context, PyMySQL sets `_ssl_required` and refuses a peer that offers no TLS
before the login is sent (`connections.py` 293-299, 935-939). **E4 moves from seven arguments to
eight** (`test_pymysql_receives_exactly_the_eight_arguments`), a record edit on a
safety-critical surface, recorded here. **Two pins added**, watched failing first in session 2a:
`test_with_the_drivers_context_pymysql_requires_tls` (a real never-connected PyMySQL `Connection`
built with the driver's context has `_ssl_required` true and holds that context) and
`test_a_peer_offering_no_tls_is_refused_before_the_login_is_sent` (a loopback socket plays a
server whose greeting offers no TLS: `OperationalError` *"SSL is required"*, and the peer
receives zero bytes). **Consequences:** by MySQL's documentation -- not measured here, and owed to the live smoke --
the certificate a MySQL 8 server generates for itself at first start is signed by a CA the
server also generates, and its common name is not a host name, so it fails this check -- the command refuses to connect until the server carries
a certificate for its host name from a CA this machine trusts; a `host` written as an IP literal
needs an IP subject-alternative-name; the live smoke needs a server set up that way. The brief's
*"No TLS argument"* (455), its Left-off row *"TLS to the server"* (617), and E16's and Method 14's
*"over a plain connection"* (289, 689) are superseded. Findings (e), (f) and (g) follow from it.

## Decision 19 -- session 2a's split

Put alone after Method 10, verbatim (the brief's 2a hand-off, capture 07): *"This session is at
about 268k tokens, with steps 8 to 10 done and green: the TLS change, the producer, the command
and their pins. What remains is step 11's frozen-surface diffs, record 0186, the refutation read,
the seven drills, the board row and obligation line, and the commit and hand-off. That is roughly
85k more, about 355k at the commit, which passes the 300k ceiling (0161 D18). Where should the
session split?"* Options: *"Split here, after step 10 (Recommended)"*, *"Split after step 12"*,
*"No split: finish here"*. **Answer: *"Split here, after step 10 (Recommended)"*.**

## Decision 20 -- the door's texts (session 2b)

Session 2a chose the command's own texts without asking; the door is a safety-critical surface,
so session 2b put them before this record recorded them. Question, verbatim
(`p17e3-session2b/cap/06-door-question.txt`, `b54702aa...`): *"Session 2a chose five things
about the command's own text and behaviour without asking you, on a safety-critical surface (the
door). None of them prints or accepts the password. Do you accept them? (i) 'list' prints one
line per connection, e.g. "PLANT host=db.plant.local port=3306 database=mes user=reader
credential=plant-mysql" -- the credential's NAME, never its value. (ii) With nothing registered
it prints "No MySQL connections are registered on /config/mysql". (iii) An unknown name prints
"error: no MySQL connection named 'plant-db'; known: PLANT, HISTORIAN" ("known: (none)" when the
list is empty), exits 1 and connects nothing. (iv) Names match exactly, case included: 'plant'
does not find 'PLANT'. (v) 'help', no verb, or any other verb or word count prints the two-line
usage on stderr and exits 2, as the credential command does."* Options: *"Keep all five as built
(Recommended)"*, *"Match names ignoring case"*, *"'list' prints names only"*. **Answer: *"Keep
all five as built (Recommended)"*.** No text changed. The option named two missing pins, added
by session 2b (*The pins session 2b added*).

## Decision 21 -- the census (session 2b)

Question, verbatim (`p17e3-session2b/cap/10-census-question.txt`, `2f7926aa...`): *"The
refutation read found a gap in the query census (the import-time check in executor.py that the
brief fixes at four checks). It would pass a text a reader would not call read-only: 'SELECT ...
INTO OUTFILE' (writes a file on the database server), '... FOR UPDATE' or '... LOCK IN SHARE
MODE' (take locks), 'SELECT SLEEP(...)' or 'LOAD_FILE(...)'. None of the six shipped texts
contains any of these, and a pin holds all six word for word (test_mysql_executor.py 74), so any
edit to them fails that pin and needs a record. The READ ONLY session setting stops writes to
tables but not INTO OUTFILE, which needs the FILE privilege a read-only account should not have.
What should I do?"* Options: *"Record it; census unchanged (Recommended)"*, *"Also refuse INTO,
FOR UPDATE, LOCK IN"*. **Answer: *"Record it; census unchanged (Recommended)"*.** As applied:
the census keeps the brief's four checks and the count of six; this record says it is a floor
(finding (i), *The allowlist*); a tighter census is under *Not decided here*.

## Decision 22 -- session 2b's split

Put alone at step 4's boundary, verbatim (`p17e3-session2b/cap/13-split-question.txt`,
`8c0ab957...`): *"This session is at about 260k tokens, with steps 1 to 4 done and green: the
door question (kept as built; two pins added), the two producer pins, and the read of the code
texts (four docstrings corrected, your census answer, two more pins). What remains is step 5's
seven drills (about 10k), then record 0186 (about 25k), the board row and obligation line (about
6k), the read of the record (about 8k), and the checks, commit and hand-off (about 15k). That is
about 325k at the commit, past the 300k ceiling (0161 D18). Where should the session split?"*
Options: *"Split after step 5, the drills (Recommended)"*, *"Split here, after step 4"*, *"No
split: finish here"*. **Answer: *"Split after step 5, the drills (Recommended)"*.**

## Decision 23 -- session 2c's split

Put alone at step 3's boundary, after this record was written, verbatim
(`p17e3-session2c/cap/08-split-question.txt`, `7f4d52f0...`): *"This session is at about 286k
tokens. Steps 1 to 3 are done: the open (every fact as the hand-offs said), the sources (13
questions extracted from session 1's transcript, every digest matching), and record 0186 written
(55149 bytes, plain ASCII, every heading E1 checks for). What remains is step 4, the board row and
obligation line (about 5k); step 5, the refutation read of the record and the board line (about
10k); and step 6, the checks, commit, hand-off and backup (about 20k). That is about 320k at the
commit, past the 300k ceiling (0161 D18). Where should the session split?"* Options: *"Split here,
after step 3 (Recommended)"*, *"Split after step 4, the board"*, *"No split: finish here"*.
**Answer: *"Split here, after step 3 (Recommended)"*.** As applied: this record committed alone
at `b9dcde1`; the board row, the obligation line and the record's refutation read moved to
session 2d.

## Decision 24 -- session 2d's split

Put alone at step 2's boundary, verbatim (`p17e3-session2d/cap/09-split-question.txt`,
`a9f31ec3...`): *"This session is at about 257k tokens. Steps 1 and 2 are done: the open (every
fact as 2c's hand-off said: 19 OK, 5 drifts, no MySQL server), and the board row and the
obligation line (written, non-ASCII count unchanged, E13's greps pass). I have read record 0186
once, whole, and found what it needs: the six known defects, plus four more of my own (brief line
759 missing from the Supersedes line, an 'only _Where' claim that is wider than the code, the
MySQL auto-generated certificate described as 'self-signed', and a 'discharges three' sentence
that then discharges two). What remains is the quote check, checking the cited code lines, the
record's fixes with Decision 23, the checks and test suites, the hand-off and the commit. That is
about 50k more, so about 305k at the commit, past the 300k ceiling (0161 D18). Where should the
session split?"* Options: *"Split here, after step 2 (Recommended)"*, *"Split after the record
fixes"*, *"No split: finish here"*. **Answer: *"Split here, after step 2 (Recommended)"*.** As
applied: the board row and the obligation line committed alone at `caf962c`, with session 2d's
findings in its hand-off; the record's fixes moved to session 2e. The question's `_Where` finding
was stated before its command ran; checked right after the answer, it held (the capture's note).

## Decision 25 -- session 2e's split

Put alone at step 2's boundary, verbatim (`p17e3-session2e/cap/08-split-question.txt`,
`f096fad3...`): *"This session is at about 260k tokens. Steps 1 and 2 are done: the open (every
fact as 2d's hand-off said: 19 OK, 5 drifts, no MySQL server) and the read of record 0186. The
quote check is built and proven able to fail: 112 quotes, 0 misses. The cited code lines, drill
counts and runbook lines are checked; the fix list holds, and I found 8 more record defects of my
own (for example, 'every answer took the recommended option' is false for 'PyMySQL plus
cryptography'). What remains is step 3 (the record fixes with Decisions 23 and 24, the quote check
again, the board read), then step 4 (the checks, the test suites, line 85, the hand-off and the
commit). That is about 35-45k more, so about 295-305k at the commit: at or past the 300k ceiling
(0161 D18). Where should the session split?"* Options: *"Split after step 3 (Recommended)"*, *"No
split: finish here"*, *"Split here, after step 2"*. **Answer: *"Split after step 3
(Recommended)"*.** As applied: the refutation read's fixes and decisions 23 to 25 committed at
step 3's end, with the pin sentence under *Context* made true for its moment and claiming no run;
session 2f runs the checks and the targeted suites and rewrites that sentence from its own run.
Decision 25 was added beside the two the session was asked for, so that no answer is left
unrecorded; session 2e's next answer, to its commit question, came after its record edits and
is recorded by session 2f as decision 26.

## Decision 26 -- session 2e's commit question

Put alone after step 3, at 296k by `get_usage` (295989 tokens) against the 285-290k that
decision 25's recommended option promised, verbatim
(`p17e3-session2e/cap/14-commit-question.txt`, `e04599d0...`): *"Step 3 is done and green: all
20 record fixes and Decisions 23, 24 and 25 applied (the quote check reads 131 quotes, 0 misses;
the record is ASCII, LF), and the board row trued to the eight-session split (non-ASCII count
kept, board PASS). But the meter is at 296k, not the 285-290k my option promised; the fix script
cost more than I priced. The commit still needs the hand-off, the staged-check, the backup and
the board check: about 10-15k, so about 305-310k at the commit, past the 300k ceiling. Nothing
is committed yet. What should I do?"* Options: *"Commit now, short hand-off (Recommended)"*,
*"Commit without the hand-off"*, *"Stop now, commit nothing"*. **Answer: *"Commit now, short
hand-off (Recommended)"*.** As applied: session 2e forward-appended a short hand-off to the
brief and committed it with this record and the board row at `c1be803`, LOCAL-ONLY, on an option
priced at about 305-310k at the commit -- past the 300k ceiling (`0161` D18) by the operator's
answer. The answer itself was not in that commit; session 2f records it here, as session 2e
recorded decisions 23 and 24 for the sessions before it.

## Choices made in flight -- the producer, under section 6.4, off the three surfaces

Made by session 2a, pinned by session 2b (committed at `2b3ce37`); reversible, no public
contract, each with a named pin watched failing by removing the branch:

- **An empty `version` answer raises at stage `query:version`** (`introspect.py` 185), as a
  missing schema does at `query:schema_exists` (182).
  `test_an_empty_version_answer_is_an_error_at_its_own_stage`; mutation: the two-line branch
  removed -- `IndexError` at `server_version`.
- **A `bytes` row value is decoded UTF-8 with replacement** (`_value`, `introspect.py` 119).
  `test_a_bytes_row_value_is_decoded_utf8_with_replacement`; mutation: the two-line branch
  removed -- the table node was named `b'orders'`.

Two more producer choices of session 2a were pinned by 2a itself: a duplicate id after SQL's case
folding keeps the first and drops the later table's columns, as the reader does
(`test_a_table_name_differing_only_in_case_keeps_the_first`); `table_count` and `view_count`
split the `tables` rows by the `views` set
(`test_the_file_node_names_the_database_and_counts_what_it_holds`).

## The pins session 2b added -- six, each watched failing by mutation

- `test_an_unknown_name_with_nothing_registered_says_none_are_known` -- decision 20's text (iii);
  mutation: ` or "(none)"` removed, stderr ended `known: `.
- `test_a_name_matches_exactly_so_another_case_is_unknown` -- decision 20's (iv); mutation: both
  sides `.casefold()`, `introspect plant` exited 0.
- The two producer choices above.
- `test_list_opens_no_connection` -- session 2a had pinned that `list` connects nothing only
  through the usage case `list PLANT`; session 2b's read judged that not enough. Mutation:
  `connect_named(...).close()` inside `list`'s loop; the fake recorded two connects.
- `test_no_module_in_the_package_turns_on_pymysqls_packet_dump` -- finding (j). Mutation:
  `pymysql.connections.DEBUG = True` after `driver.py`'s import; the pin failed.

Each was restored from saved bytes to its staged blob, never by `git checkout --`.

## The credential path -- the `0184` decision 3 examination

Everything between `load_api_key` returning and the driver's `connect` returning, read against
the code at `2b3ce37`, each claim with the pin that proves it.

1. **Where the secret is loaded.** `connect_named` (`introspect.py` 72) calls
   `load_api_key(connection.credential_name)` (75) -- by NAME; the one call in the package (E6's
   count of `load_api_key(` is 1, in `introspect.py`). Pins:
   `test_load_api_key_is_called_once_and_only_inside_connect_named` and, because the behaviour
   pins use a stand-in (decision 15), `test_the_package_binds_the_real_credential_store`.
2. **A failure to load.** Any exception becomes stage `credential`, naming the credential NAME,
   raised outside the `except` (74-79; decisions 8 and 16). Pins:
   `test_a_missing_credential_is_a_credential_stage_error_naming_the_name`,
   `test_any_load_failure_is_a_clean_credential_stage_error`.
3. **The one function that holds it.** `connect_named` binds `password`, builds `params`
   (`ConnectionParams`, the password in a `repr=False` field, `driver.py` 48), hands `params` to
   `executor.open`, and runs `del password, params` in a `finally` (93) before it returns or
   raises. Pin: `test_connect_named_unbinds_the_password_and_the_params_in_a_finally`. **`del`
   unbinds the names; it does not zero memory.** The string object lives until its last
   reference goes, and CPython does not scrub freed memory; nothing here claims otherwise.
4. **What the driver receives.** `PyMysqlDriver.connect` passes `params.password` to
   `pymysql.connect` among exactly eight arguments (`driver.py` 92-102) and blanks PyMySQL's
   copy, `connection.password = b""`, once `connect` returns (103). Pins:
   `test_pymysql_receives_exactly_the_eight_arguments`,
   `test_pymysql_copy_of_the_password_is_blanked_once_connect_returns`,
   `test_a_real_pymysql_connection_keeps_the_password_where_the_driver_blanks_it`,
   `test_connection_params_never_print_the_password`. The fake records only a digest
   (decision 9): `test_the_secret_is_loaded_once_by_name_and_reaches_the_driver`.
5. **What the executor keeps.** Three attributes: `_driver` (`executor.py` 161); `_where`, a
   `_Where` holding the six non-secret fields (116; set at 168); and `_connection`, the open
   connection (162; set at 183), whose PyMySQL copy of the password the driver has already
   blanked (item 4). None holds the password. Pin: a recursive attribute census over the
   executor, the driver and every connection object after `connect_named` returns,
   `test_no_object_holds_the_secret_once_connect_named_returns` (drill 5), beside the census's
   own positive control, `test_the_census_sees_a_secret_where_one_is_held`.
6. **What an error carries.** A message from the six fields and the stage alone, no cause, no
   context (decisions 8 and 13). Pins: `test_an_error_at_every_stage_carries_no_secret`,
   `test_a_driver_error_that_carries_the_whole_password_is_dropped`,
   `test_the_error_names_six_fields_and_the_stage_and_nothing_from_the_driver` (drill 7).
7. **What never logs it.** The package has no logger. `caplog` at DEBUG over connect and each
   query (`test_no_log_record_at_debug_carries_the_secret`) and over a whole introspection
   including the store write
   (`test_no_log_record_at_debug_over_a_whole_introspection_carries_the_secret`) finds nothing.
   PyMySQL has no logger either, but three module flags print every packet, the login among
   them; the recording fake never reaches PyMySQL, so no `caplog` census could see them, and
   `test_no_module_in_the_package_turns_on_pymysqls_packet_dump` pins them off (finding (j)).
8. **The result and the store.** `test_no_node_attr_and_no_warning_message_carries_the_secret`
   (drill 6) and `test_no_object_in_the_result_and_no_store_file_holds_the_secret`, which also
   reads the store's own `graph.db*` files for the sentinel.
9. **The command's two streams.** `test_neither_stream_of_the_command_carries_the_secret`, over
   success and a raise at `connect`, `preamble` and `query:tables`. The password is never an
   argument: the only positional is the connection's name.
10. **Findings (a) and (h): a frame on a traceback.** On a `connect`- or `preamble`-stage error,
    `executor.open`'s frame rides on the error's `__traceback__`, and its local `params` holds
    the password for as long as the error object lives. `connect_named`'s own frame does not:
    its `finally` has already run. No census covers frames. **Examined, and judged to need no
    code:** the default traceback text prints no locals; a locals-printing tool prints
    `repr(params)`, which omits the password (decision 10); reaching the value takes attribute
    access from code already running in the process, which could call `load_api_key` itself;
    and the command binds the error as `exc` (`__main__.py` 82) and Python unbinds that name
    when the clause ends, releasing the traceback. The judgement is this record's and is open
    to the operator; a `del params` in `open` before the raise is the one-line change it would
    take.

**What neither the fake nor the loopback can prove** -- owed to the live smoke (*Standing
obligations*): that a real MySQL 8 server accepts `SET SESSION TRANSACTION READ ONLY`; that
`caching_sha2_password` completes over verified TLS -- with `cryptography` present but, under
verified TLS, off the auth path (finding (e)); that `information_schema` answers the six queries
as the producer expects; that a server certificate for the wrong name or from an untrusted CA is
refused in a real handshake (finding (g)); that `pymysql.connect(database=)` fails at connect for
a missing database before `schema_exists` runs (finding (c)); and that PyMySQL keeps no copy of
the password beyond the attribute the driver blanks -- only that attribute is pinned.

## The allowlist -- the six texts verbatim, the preamble and the census

`QUERIES` (`executor.py` 38), a `MappingProxyType`, exactly these six, each one statement:

- `tables`: `SELECT TABLE_NAME, TABLE_TYPE FROM information_schema.TABLES WHERE TABLE_SCHEMA = %s ORDER BY TABLE_NAME`
- `columns`: `SELECT TABLE_NAME, COLUMN_NAME, ORDINAL_POSITION, COLUMN_TYPE, IS_NULLABLE FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = %s ORDER BY TABLE_NAME, ORDINAL_POSITION`
- `routines`: `SELECT ROUTINE_NAME, ROUTINE_TYPE FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA = %s ORDER BY ROUTINE_NAME`
- `views`: `SELECT TABLE_NAME FROM information_schema.VIEWS WHERE TABLE_SCHEMA = %s ORDER BY TABLE_NAME`
- `schema_exists`: `SELECT SCHEMA_NAME FROM information_schema.SCHEMATA WHERE SCHEMA_NAME = %s`
- `version`: `SELECT VERSION()`

`READ_ONLY_PREAMBLE = "SET SESSION TRANSACTION READ ONLY"` (64), executed first on every
connection with `()` (176). Each text is a plain `SELECT`: five read one `information_schema` table with a `WHERE` on the
schema (four of them with an `ORDER BY`), and `version` reads no table; read against the census question's list, none holds `INTO`,
`FOR UPDATE`, `LOCK IN`, `SLEEP` or `LOAD_FILE`. The executor has no method that takes SQL text
(`test_the_executor_has_no_method_that_takes_sql_text`); an unknown id raises before any driver
call (`test_an_unknown_id_raises_before_any_driver_call`, drill 2); the schema reaches the
driver as a tuple beside the unchanged text
(`test_a_parameter_reaches_the_driver_as_a_tuple_beside_the_unchanged_text`); the executor never
imports the credential store (`test_the_executor_never_touches_the_credential_store`).

**The census** (`_check_queries`, `executor.py` 70, run at import, 85) refuses a set that is not
six texts, a text that does not begin `SELECT `, a text other than `version` that does not name
`information_schema.`, a semicolon, and a `%` that is not `%s`. Pins:
`test_the_census_passes_the_shipped_queries`, `test_the_census_refuses_each_of_its_four_cases`,
`test_the_census_refuses_a_seventh_query`,
`test_the_version_text_is_excepted_from_information_schema_by_name_only`; the texts word for word
by `test_the_six_ids_and_their_texts_verbatim` (`test_mysql_executor.py` 74).

**Finding (i): the census is a floor**, by decision 21's answer. It would pass `SELECT ... INTO
OUTFILE`, `... FOR UPDATE`, `... LOCK IN SHARE MODE`, `SELECT SLEEP(...)` and `LOAD_FILE(...)`.
What holds the six today is the word-for-word pin, not the census; any edit to a text fails that
pin and takes a record. `READ ONLY` stops writes to tables, not `INTO OUTFILE`, which needs the
`FILE` privilege a read-only account should not have.

**Finding (b): "bound" is client-side.** PyMySQL interpolates the parameter into the text with
its own escaping before sending; the executor hands the text and the tuple to the driver
separately and never formats the text itself. This is what discharges `0177` SO-2's
parameterised queries here -- not a server-side prepared statement.

## The door -- the command, its refusals, and the installed-product limit

`python -m backend.app.mysql` (`__main__.py`), no `argparse`, on `credentials.py`'s shape.
**Usage**, on stderr, exit 2, for `help`, no verb, or any other verb or word count (43-46):
`usage: python -m backend.app.mysql introspect <name>` and
`       python -m backend.app.mysql list`. **`list`** reads `mysql-config.json` through
`read_mysql_config` and prints one line per connection,
`<name> host=<host> port=<port> database=<database> user=<user> credential=<credential name>`, or
`No MySQL connections are registered on /config/mysql` (57); it reads no credential and opens no
connection. **`introspect <name>`**, the one verb that connects, matches the name exactly, case
included (68); an unknown name prints `error: no MySQL connection named '<name>'; known: <names>`
-- `(none)` when the list is empty (70) -- exits 1 and connects nothing; a
`MysqlIntrospectionError` prints `error: <its message>` to stderr and exits 1; success writes the
store and prints `tables=<n> views=<n> columns=<n> routines=<n> file=mysql://<name>/<database>`,
exit 0. All five texts are as answered in decision 20. **Refused by construction:** a route, a
job, a second verb that connects, and any argument that carries a secret. Pins:
`test_mysql_command.py`, 15 at `2b3ce37`, one of them a real subprocess for the bare usage line.

**The installed-product limit, in the runbook's words** (`docs/runbooks/target-machine-setup.md`
section 5.1, lines 111-112 and 118-120, emphasis dropped): *"the installed payload contains no way to
store a key"*, and *"the packaged backend is a frozen executable with a single fixed entry point.
Storing a key therefore requires a Python 3.11 environment and the repository source present on
the target machine, with `python.exe` whitelisted by Bit9."* This door is a Python module too, so
the same holds: **the installed product has no door to MySQL introspection**; it needs a Python
3.11 checkout, and a credential stored by the credential command on the same machine. It writes
the graph store from a second process, so it is run with the backend stopped: the store is WAL
with `busy_timeout` (brief F9), so a concurrent run contends rather than corrupts, but the page
learns of the new rows only on its next query.

## The producer's shape as applied

`introspect(executor, connection)` (`introspect.py` 176) runs `schema_exists`, `version`,
`tables`, `views`, `columns`, `routines` in that order on an open executor and builds one
`ParserResult`; it never sees the password.

- **The file node**: kind `file`, name the database, file and qualified name
  `mysql://<name>/<database>`; attrs `object` `database`, `source` `introspection`,
  `server_version` (the `version` row), `table_count` and `view_count` (the `tables` rows split
  by the `views` set), `routine_count`.
- **`db_table`**: one per `tables` row, qualified `<database>.<table>`; attrs `object` `table` or
  `view` (a name in the `views` rows), `schema` the database, `column_count`, `source`.
- **`db_column`**: one per `columns` row, qualified `<database>.<table>.<column>`; attrs `table`
  `<database>.<table>`, `data_type` (`COLUMN_TYPE`), `nullable` (`IS_NULLABLE` = `YES`),
  `position` (`ORDINAL_POSITION`), `source`. A column whose table the `tables` rows do not hold is
  dropped with one `ParserWarning`, code `WARN_MYSQL_ORPHAN_COLUMN` -- the only warning.
- **`db_routine`**: one per `routines` row, qualified `<database>.<routine>`; attrs
  `routine_type` (`ROUTINE_TYPE` lower-cased), `schema`, `source`. ROUTINES only.
- **Edges** `declares`, file to table, table to column, file to routine, `CONFIDENCE_EXACT`, the
  child's span as evidence; **every span `(1, 0, 1, 0)`**; domain `sql`; ids through
  `derive_node_id` with the connection's name as project, so names differing only in case fold
  to one id and the first is kept.
- **The result**: `source_file` the file key, stage `structured`, `content_hash` over the
  canonical JSON (`sort_keys`, no whitespace) of the six queries' rows, `parser_name`
  `mysql_introspection`, `parser_version` `1.0.0`, `line_map` `None`.
- **`write_introspection(result, project)`** (294): `GraphStore()`, `open()`, then
  `apply_schema()` and one `index_file(result, project)` in a `try` with `close()` in `finally`;
  returns the node count; nothing added to the store.

Pins: `test_mysql_introspect.py`, 18 at `2b3ce37`.

## The pins moved

**Among the brief's pins, E4 alone moved**: seven arguments to eight (decision 18). **No existing
pin outside the new modules moved**: E15's nine modules are forbidden paths and pass unchanged.
The brief's pin list as the answers changed it: the arrival proof by digest (decision 9); the
stored sentinel by a counting stand-in and a wiring pin (decision 15); no cause and no context
in place of a chained cause (decision 8); the three guards of decision 14; the two blanking pins
(decision 7); the repr pin (decision 10); the two TLS pins (decision 18); session 2b's six. The
counts at `2b3ce37`: `test_mysql_driver.py` 9, `test_mysql_executor.py` 21,
`test_mysql_credential_path.py` 28, `test_mysql_introspect.py` 18, `test_mysql_command.py` 15;
with E15's nine, 366 passed.

## Mutation drills -- seven, each against the staged blob

Run by session 2b (committed at `2b3ce37`) from `scripts/drills.sh` (`acc904a7...`), each
mutation applied exactly as in `scripts/mutations_extra.py` (`d404ad74...`), each module run
alone, each file restored from its saved bytes -- never `git checkout --` -- and `git
hash-object` of the working copy compared with the staged blob. Captures
`p17e3-session2b/cap/15-drill1-delete.txt` to `15-drill7-cause-text.txt` and
`15-drills-summary.txt` (`cf807d7a...`); after all seven the working copy equalled the index,
exit 0. The staged blobs: `executor.py` `3a8d8aa070dca44c7e2e7e89c149147a01c5d413`,
`introspect.py` `ea2c9bdee53e3c5bcbdbca68cf560c150ac06768`.

1. **`QUERIES["tables"]` begins `DELETE FROM`.** `"SELECT TABLE_NAME, TABLE_TYPE FROM
   information_schema.TABLES "` became `"DELETE FROM information_schema.TABLES "` (mutated blob
   `d4ed972`). Caught by the census at import, `ValueError: QUERIES['tables'] does not begin with
   SELECT`: the executor, credential-path, introspect and command modules each errored at
   collection (exit 2), and the driver module's
   `test_no_module_in_the_package_turns_on_pymysqls_packet_dump`, which imports the executor,
   failed (1 failed, 8 passed, exit 1). The brief named the census and the verbatim-text pin;
   the census fired first, so the verbatim pin's module never collected. Restored `3a8d8aa`.
2. **SQL text in place of an id.** `text = QUERIES.get(query_id)` became
   `text = QUERIES.get(query_id, query_id)` (`90c5720`).
   `test_an_unknown_id_raises_before_any_driver_call` failed on `'query:SELECT 1' == 'query'`;
   1 failed, 20 passed. Restored `3a8d8aa`.
3. **The schema formatted in, not bound.** In `run`, `connection.execute(text, params)` became,
   for the id `columns` only, `connection.execute(text % params, ())` (`d2238b5`). The brief's
   words put the format into `QUERIES["columns"]`; as run, `QUERIES` is untouched and the format
   happens in `run`, so neither the census nor the verbatim-text pin could see it. **The
   executor module passed whole (21, exit 0)** -- its tuple pin drives `tables`. The introspect
   module caught it, 11 failed and 7 passed, first
   `test_the_six_queries_run_in_order_with_the_schema_bound_beside_the_text`: the `columns` call
   carried `TABLE_SCHEMA = mes` in its text with `()` as params, and the fake found no rows for
   the edited text (finding (k)). Restored `3a8d8aa`.
4. **The preamble removed.** The line `connection.execute(READ_ONLY_PREAMBLE, ())` removed from
   `open` (`9d98380`). `test_the_preamble_is_the_first_call_on_every_connection` failed on
   `[] == [('SET SESSION TRANSACTION READ ONLY', ())]`; 4 failed, 17 passed, with
   `test_a_failed_preamble_closes_the_connection_and_refuses_every_query`,
   `test_an_unknown_id_raises_before_any_driver_call` and the error pin's `[preamble]` case.
   Restored `3a8d8aa`.
5. **The secret kept on the executor.** `self._password = params.password` added after
   `self._where = _Where.of(params)` in `open` (`d6294a6`).
   `test_no_object_holds_the_secret_once_connect_named_returns` failed; 1 failed, 27 passed.
   Restored `3a8d8aa`.
6. **The secret in a warning.** The orphan-column message's
   `"tables query did not return; the column is dropped"` gained
   `" p17e3-sentinel-password-must-not-leak"` (`686d059`).
   `test_no_node_attr_and_no_warning_message_carries_the_secret` and
   `test_no_object_in_the_result_and_no_store_file_holds_the_secret` failed; 2 failed, 26 passed.
   Restored `ea2c9bd`.
7. **The driver's text in the error, adapted.** The executor raises outside the `except`
   (decision 8), so there is no `cause` to copy until one is put back: `except Exception:` /
   `rows = None` became `except Exception as cause:` /
   `raise self._where.error(f"query:{query_id}: {str(cause)}")` (`7406022`), raised inside the
   `except`, so it also carried a `__context__`; the fake raised at `query:tables` with the
   sentinel in its message. The executor's error pin failed at `[query:tables]` (1 failed, 20
   passed); the credential-path module failed 7 and passed 21 --
   `test_an_error_at_every_stage_carries_no_secret` at all six query stages and
   `test_neither_stream_of_the_command_carries_the_secret[query:tables]`. Restored `3a8d8aa`.

The two TLS pins' red-first run in session 2a stands as their watched failure; there is no
eighth drill.

## Findings

- **(a), (h)** `executor.open`'s frame holds `params` on a `connect`- or `preamble`-stage
  error's traceback while the error lives -- *The credential path*, item 10.
- **(b)** "bound" is client-side interpolation with PyMySQL's escaping -- *The allowlist*.
- **(c)** `pymysql.connect(database=)` is expected to fail at connect for a missing database,
  before `schema_exists` runs -- not measured here; the fake cannot show it, so against a real
  server a missing database would read as stage `connect`. Owed to the live smoke.
- **(d)** Drill 7 needed an `except ... as cause` put back to have a cause to copy -- *Mutation
  drills*.
- **(e)** Under verified TLS, PyMySQL's RSA branch (`_auth.py` 258-269, the only user of
  `cryptography` on the auth path) never runs: the password goes inside the verified TLS.
  `cryptography` is carried as `0184` decision 2 answered it; whether it stays is under *Not
  decided here*.
- **(f)** PyMySQL's default without `ssl` is PREFERRED and unverified (`connections.py` 300-305,
  382-398, 941): it tries TLS without checking the certificate or the name and falls back to a
  plain link. Session 1's *"without TLS"* described only the stripped case.
- **(g)** The loopback pin is the only behavioural TLS proof here; a real certificate refusal is
  pinned by the context's settings, not by a handshake, and is owed to the live smoke.
- **(i)** The census is a floor -- *The allowlist*.
- **(j)** PyMySQL's three packet-dump flags (`connections.py` 49, `_auth.py` 19, `protocol.py`
  11) print every packet, the login among them; now pinned off.
- **(k)** Drill 3 was caught only by the producer's order pin, not by the census and not by the
  executor's tuple pin -- *Mutation drills*.

## Traps met

- **E3 is wrong about PyMySQL's API.** `pymysql.__version__` prints `2.2.8`, a
  mysqlclient-compatibility string (`pymysql/__init__.py` 55-58); the package's own version is
  `VERSION_STRING` and the distribution metadata, both `1.2.3` (session 1's venv probe). Session 3
  reads E3's claim with this correction.
- **F2 and E2's `sed -n 2p` over two files is one stream** and prints only the first lock's line
  2; `sed -s -n 2p` prints both. Session 3 runs E2's line with `-s`.
- **GNU grep 3.0 aborts with exit 134 on `-i` with two or more unanchored `-e` patterns**, on
  ASCII and non-ASCII files alike; E2's second grep (`pyproject.toml`, `-i`, two quoted
  patterns) aborts as written and is run as one alternation.
- **F10's drift was this row's own deliverable** and was not predicted by session 2a's hand-off:
  the second caller of `index_file` is `introspect.py` 300 (298 at `3f0e35a`).
- The Edit tool wrote a backslash-u escape as the literal character (session 2b; a byte census
  caught it); a bash heredoc carrying Python with triple-quoted strings ran nothing (session 2a);
  a collection error in one module interrupts a multi-module pytest run; `ParserWarning` requires
  `stage`; `ruff` exits 0 with no output here, so an empty capture is its pass.

## Forwards -- true now, false later, named so they are not rediscovered

- **`P17-E4`** must not print `mysql://` in a served byte: `test_ui_skeleton.py` 213 refuses any
  URL scheme in a served asset (brief F14); the page describes the file key in words.
- **The frozen-bundle import proof** for `pymysql` and `cryptography` is owed by the row that
  first imports the package from `main.py` (brief F12): nothing `main.py` imports reaches it
  today, so the bundle is unchanged.
- **`P17-E5`, a candidate route row** -- `POST /mysql/introspect`, a job, a Run control -- is the
  installed product's door, and opens the envelope under its own record (decision 1).
- **A per-connection CA** -- a CA file, or a CA field on `/config/mysql` -- is a contract change
  against `0177` decision 7's entry shape; until one exists, a server must carry a certificate
  from a CA this machine's trust store already holds (decision 18).
- **Renaming a connection** leaves its old rows under the old project until the old name is
  introspected again or the store is rebuilt (decision 2).

## Not decided here

The brief's Left-off table as amended by 8a: **TLS moved in** (decision 18). What stays out,
each with its owner:

| Left off | Owner |
|---|---|
| The `/config/mysql` page control | `P17-E4` (Q4) |
| A route, a job, a Run control | a candidate row, `P17-E5` |
| A per-connection CA file or a CA field on `/config/mysql` (a contract change), and client certificates | a later row with the certificate question -- `P17-E5` or its successor |
| Triggers and events (`TRIGGERS`, `EVENTS`) | a later row, one query each on the same executor, with a record |
| Foreign keys as edges (`KEY_COLUMN_USAGE`) | `P17-H`, if its routing wants it |
| A view's columns from its query | with the reader (`0184` Not decided) |
| A cap on rows returned | the live smoke, if it shows a need |
| Whether `cryptography` stays, now off the auth path (finding (e)) | the row that runs the live smoke, `P17-Y` at the latest -- the first to see a real server's auth path; it puts a removal to the operator, because *"PyMySQL plus cryptography"* was the operator's own, non-recommended answer (`0184` decision 2) |
| A tighter census (finding (i)) | whichever row next edits `QUERIES`, under a record -- the triggers-and-events row is the first named |
| A project other than the connection's name | declined by Q2 |
| The live smoke | *Standing obligations* |

## Standing obligations

- **SO-1: the live smoke.** A live smoke of the MySQL introspection against a disposable MySQL 8
  server carrying a certificate for its host name from a CA this machine trusts: the six queries,
  the `READ ONLY` preamble accepted, and `caching_sha2_password` completing over verified TLS --
  and, beside them, a certificate for the wrong name refused in the handshake (finding (g)) and a
  missing database's stage at connect (finding (c)). Owed before the 5.0.0 cut, by whichever row
  first has a server, `P17-Y` at the latest. Written also as the last bullet of `PROGRESS.md`'s
  Standing obligations (decision 5).
- **SO-2: the bundle proof.** `pymysql` and `cryptography` import inside the frozen bundle,
  proven by the row that first reaches `backend.app.mysql` from `main.py` (brief F12).

## Consequences

- After this row the graph store has two application writers -- the walker and the producer --
  both through `index_file`, both deleting by exact file.
- Nothing this row ships can write to a database: the executor has no method that takes SQL
  text, the six texts are held word for word, and the executor sends `SET SESSION TRANSACTION READ
  ONLY` before the first query -- that a real server accepts it is owed to SO-1.
- Session 3 reads E3 with the `2.2.8` correction, E2 with `sed -s` and one alternation, E4 at
  eight arguments, and E8 to E12 against `419aa20`.
