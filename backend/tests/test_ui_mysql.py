"""`P17-E4`: the pins for the MySQL connections panel in step 2 (record `0187`).

What these can and cannot prove, on `test_ui_sitl.py:3-10`'s pattern and for the
same reason. There is no JS runner anywhere in this repository and `0018`
constraint 3 forbids adding one, so **no test in this module proves anything the
page's script does at runtime**. Every assertion below is about the *text* of a
committed file or the *bytes* of a served response. A passing run is not a
working panel, and reading it as one is the most likely way this row misleads a
later session; the ten mutation drills in `0187` are what cover the gap.

The panel edits the list `P17-A` declared (`0177` decision 7) on the simulator
target editor's shape: the list is replaced whole by `POST /config/mysql`, Save
is inert until a read has succeeded (`0146` decision 3, `0152` decision 5), and
the confirmation names every connection added, removed and changed (`0187` Q2).
It is NOT safety-critical -- the credential box takes a NAME, never a password
(`0090` decision 5) -- and nothing on the page connects to a database: the
introspection command is the only door (`0186` decision 1).

Every test asserts something the panel adds, so none can pass on the page as it
stood before this row. The helpers are copied rather than imported, for the
reason `test_ui_sitl.py`'s `_balanced` gives. No test name begins with the word
a `-k` expression would read as its operator.
"""

import re
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.config_store import MysqlConnection
from backend.app.main import app
from backend.app.routes.config import MysqlConfigRequest

client = TestClient(app)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
APP_JS = REPO_ROOT / "backend" / "app" / "ui" / "app.js"

#: The ids the panel's code reaches for, derived from literals and never listed.
MYSQL_ELEMENT = re.compile(r'\bel\("(mysql-[a-z-]+)"\)')

#: The panel's functions, derived by name. Before this row app.js held no
#: `mysql` in any case (`F11`), so every match is this panel's.
MYSQL_FUNCTION = re.compile(r"function\s+(\w*[Mm]ysql\w*)\s*\(")

#: The statement list (`P17-E4` brief, *The statement list*), word for word.
S1 = "<strong>Nothing on this page connects to a database.</strong>"
S2 = (
    "A connection registered here is read by a command typed at a command "
    "prompt, <code>python -m backend.app.mysql introspect &lt;name&gt;</code>."
)
S3 = (
    "It only reads: it asks the database what its tables, views, columns and "
    "routines are, and puts them into the graph as a project named after the "
    "connection, filed under the connection's name and the database's name "
    "rather than under a file on disk."
)
S4 = (
    "That command, and the credential command below, need Python 3.11 and a copy "
    "of this tool's source on this PC. <strong>The installed product cannot run "
    "them yet.</strong>"
)
S5 = (
    "The command connects only over TLS it can verify: the server must present a "
    "certificate for the host name given here, from a certificate authority this "
    "PC trusts, or the command refuses to connect."
)
S6 = "Register a MySQL user that can only read."
S7 = (
    "Saving replaces the whole list with what is on screen, so <strong>a "
    "connection you delete here is deleted by saving</strong> &mdash; there is no "
    "separate remove. Saving an empty list is allowed and means the command has "
    "no connection to read."
)
S8 = (
    "Renaming a connection does not rename what it has already put in the graph; "
    "those entries stay under the old name."
)
S9 = (
    "No connection is registered, so the command has nothing to read. Add one "
    "below and save the list to change that."
)
S10 = "This list is empty. Saving it now would remove every registered connection."
S11 = (
    "<strong>Never type a password here.</strong> This box takes the "
    "<em>name</em> of a credential the tool already holds, not the password "
    "itself. A password is put in once, from a command prompt, with "
    "<code>python -m backend.app.llm.credentials set &lt;name&gt;</code> "
    "&mdash; it asks for an API key, and the database password is what you type "
    "there. It is stored by Windows for your account only and never travels "
    "through this page."
)
S12 = (
    "Adding puts the connection on the list above. <strong>Nothing is saved until "
    "you press Save</strong>, and Save asks you to confirm what is changing first."
)
S13 = (
    "This replaces the whole list. Everything named below changes; everything not "
    "named stays as it is."
)

#: The six help paragraphs, in the order the brief's markup serves them.
HELP_PARAGRAPHS = (
    f"{S1} {S2} {S3}",
    S4,
    f"{S5} {S6}",
    f"{S7} {S8}",
    S11,
    S12,
)

JOURNEY_HELPERS = ("setStatus(", "setJobError(", "setProgress(", "pollJob(")


def _script_text() -> str:
    return APP_JS.read_text(encoding="utf-8")


def _served_page() -> str:
    return client.get("/ui").text


def _balanced(script: str, start: int) -> str:
    """The text from `start` to the brace that closes the one before it.

    `test_ui_sitl.py`'s helper, copied: brace-matched rather than
    regex-terminated, and string literals skipped, because a sentence is free
    to contain a brace.
    """
    index = start
    depth = 1
    in_string = False
    while index < len(script) and depth:
        char = script[index]
        if in_string:
            if char == "\\":
                index += 1
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
        index += 1

    assert depth == 0, "braces are unbalanced from this point in app.js"
    return script[start : index - 1]


def _function_body(script: str, name: str) -> str:
    opening = re.search(rf"function\s+{name}\s*\([^)]*\)\s*\{{", script)
    assert opening, f"app.js declares no function {name}"
    return _balanced(script, opening.end())


def _prose(raw: str) -> str:
    """Whitespace-normalised, because the markup is line-wrapped in the file."""
    return " ".join(raw.split())


def _section_two(served: str) -> str:
    start = served.find('<section id="workspace">')
    assert start != -1, "the page serves no step 2"
    end = served.find("</section>", start)
    assert end != -1, "step 2 is not closed"
    return served[start:end]


def _panel(served: str) -> str:
    section = _section_two(served)
    start = section.find('<details id="mysql-panel">')
    assert start != -1, "the MySQL panel is not served inside step 2"
    end = section.find("</details>", start)
    assert end != -1, "the MySQL panel is not closed"
    return section[start:end]


def _panel_functions(script: str) -> list[str]:
    names = sorted(set(MYSQL_FUNCTION.findall(script)))
    assert len(names) >= 20, f"the pin must not be vacuous: found {names}"
    return names


def test_the_panel_is_folded_inside_step_two_below_the_ingest_controls():
    """**E2**, and `0187` Q1: step 2, after the ingest findings, nothing renumbered.

    A registered database reaches the graph as a project, the same as an
    ingested folder, so the panel sits with the other way data comes in. It is
    folded, on `#provider-panel`'s and `#sitl-targets`' precedent: it is set once
    and then not looked at. `0101` decision 7's convention holds, so the six
    sections are asserted in their existing order.
    """
    served = _served_page()

    assert re.findall(r'<section id="([a-z]+)">', served) == [
        "connect",
        "workspace",
        "browse",
        "generate",
        "review",
        "simulate",
    ]

    section = _section_two(served)
    findings = section.find('<p id="ingest-findings" role="status"></p>')
    panel = section.find('<details id="mysql-panel">')
    assert panel != -1, "the MySQL panel is not served inside step 2"
    assert 0 <= findings < panel, "the panel is served above the ingest controls"

    element = section[panel : section.find(">", panel) + 1]
    assert " open" not in element, element
    assert (
        "<summary>Which MySQL databases can be read into the graph</summary>"
        in _panel(served)
    )
    assert served.find('<details id="mysql-panel">') < served.find(
        '<section id="browse">'
    )


def test_every_element_the_panel_names_is_served_exactly_once():
    """**E11**'s first part. A write into an id the page does not serve is a no-op.

    `el(id)` answers `null` for an id that is not there, and the write throws
    inside a handler at click time, which nothing here can see. The set is
    derived from the script's `el("mysql-...")` literals, never listed by hand,
    and each id must be served exactly once and inside the panel, so a duplicate
    cannot bind a handler to whichever element comes first.
    """
    script = _script_text()
    served = _served_page()

    named = sorted(set(MYSQL_ELEMENT.findall(script)))
    assert len(named) >= 20, f"the pin must not be vacuous: found {named}"

    panel = _panel(served)
    for element_id in named:
        count = len(re.findall(rf'\bid="{re.escape(element_id)}"', served))
        assert count == 1, (
            f"the script writes to #{element_id}, which the page serves {count} "
            "times; exactly one is required"
        )
        assert f'id="{element_id}"' in panel, (
            f"#{element_id} is served outside the MySQL panel"
        )


def test_the_registered_table_and_the_editor_carry_every_field_of_the_entry():
    """**E6**'s field half. Every field of `MysqlConnection`, read and written.

    The field list is the model's own, not a tuple written here: a seventh field
    added to the entry would otherwise join the wire and the store and never
    reach the screen, with every test still green (`0114` finding C's shape).
    The table draws each field, the editor sends each field back under its own
    key, and the confirmation compares the five that say where a connection
    points -- a field it did not compare could change without being named.
    """
    script = _script_text()
    fields = list(MysqlConnection.model_fields)
    assert "name" in fields and "credential_name" in fields, fields

    render = _function_body(script, "renderMysqlRegistered")
    reader = _function_body(script, "readMysqlEditor")
    address = _function_body(script, "mysqlAddress")
    for field in fields:
        assert re.search(rf"\.{field}\b", render), (
            f"renderMysqlRegistered never draws MysqlConnection.{field}"
        )
        assert re.search(rf"\b{field}:", reader), (
            f"readMysqlEditor never sends MysqlConnection.{field}"
        )
        if field != "name":
            assert re.search(rf"\.{field}\b", address), (
                f"the confirmation never compares MysqlConnection.{field}"
            )

    # Text nodes, never markup: every field is a string an engineer typed.
    assert render.count("textNode(") >= len(fields), render
    assert "innerHTML" not in render
    assert "getElementsByTagName" in reader and "mysql-editor-body" in reader


def test_save_is_inert_until_a_read_has_succeeded():
    """**E4**, `0146` decision 3 and `0152` decision 5 applied to this list.

    `POST /config/mysql` replaces the list whole, so a page that rendered
    nothing because its read failed and then saved what was on screen would post
    an empty list and silently remove every registered connection. The guard is
    asserted inside the one function that sends and before its `postJson`, not
    only on the button: a `disabled` attribute is a display property and can be
    cleared from a console. All three ways a read can fail -- refused,
    unreachable, never run for want of a token -- put Save back to inert.
    """
    script = _script_text()
    served = _served_page()

    assert '<button id="mysql-save" type="button" disabled>' in served

    sender = _function_body(script, "postMysqlConnections")
    assert "mysqlRegistered === null" in sender, (
        "the only function that writes the list does not check it was ever read"
    )
    assert sender.index("mysqlRegistered === null") < sender.index("postJson"), (
        "the send is reachable before the guard"
    )
    assert "Nothing has been sent." in sender

    assert "mysqlRegistered === null" in _function_body(script, "showMysqlConfirm")

    forget = _function_body(script, "forgetMysqlConfig")
    assert "mysqlRegistered = null" in forget
    assert "disabled = true" in forget

    loader = _function_body(script, "loadMysqlConnections")
    assert loader.count("forgetMysqlConfig()") == 3, (
        "a refused read, an unreachable backend and a missing token must all "
        "leave Save inert; one of the three does not"
    )

    render = _function_body(script, "renderMysqlConfig")
    assert "mysqlRegistered = connections" in render
    assert "disabled = false" in render
    assert "disabled = false" not in loader


def test_the_list_is_sent_whole_from_one_place():
    """**E5**. One key, one sender, and only the confirmation's Yes reaches it.

    The body the route declares is the whole list under one key, so there is no
    add-one and no remove-one. Exactly one `postJson` to the path is in the whole
    script, and it is inside the function the guard above lives in. Save opens
    the confirmation; Yes sends the list the confirmation showed, never a
    re-read of the editor.
    """
    script = _script_text()

    assert set(MysqlConfigRequest.model_fields) == {"connections"}
    assert 'var CONFIG_MYSQL_URL = "/config/mysql";' in script
    assert "/config/mysql" in set(app.openapi()["paths"])

    assert script.count("postJson(CONFIG_MYSQL_URL") == 1, (
        "the list is posted from more than one place"
    )
    assert "postJson(CONFIG_MYSQL_URL, token, { connections: connections })" in (
        _function_body(script, "postMysqlConnections")
    )

    start_body = _function_body(script, "start")
    for element_id, handler in (
        ("mysql-save", "showMysqlConfirm"),
        ("mysql-confirm-yes", "mysqlSaveConfirmed"),
        ("mysql-load", "loadMysqlConnections"),
        ("mysql-add", "addMysqlConnection"),
    ):
        wiring = re.search(
            rf'el\("{element_id}"\);.*?addEventListener\("click", (\w+)\)',
            start_body,
            re.S,
        )
        assert wiring and wiring.group(1) == handler, (
            f"#{element_id} is not wired to {handler}"
        )

    assert "postMysqlConnections(" not in _function_body(script, "showMysqlConfirm")
    confirmed = _function_body(script, "mysqlSaveConfirmed")
    assert "pendingMysqlConnections" in confirmed
    assert "postMysqlConnections(connections)" in confirmed
    assert confirmed.index("hideMysqlConfirm()") < confirmed.index(
        "postMysqlConnections("
    ), "the confirmation outlives the request it authorised"


def test_a_confirmed_save_names_what_is_added_removed_and_changed():
    """**E6**, and `0187` Q2: three lists, by name, against what was confirmed.

    A connection is *changed* when its name stays and any of host, port,
    database, user or credential name differs from the list the backend last
    confirmed. Re-pointing a connection from a test server to a production one
    keeps its name, so with two lists the confirmation would read *nothing
    added, nothing removed*. Cancel drops the pending list and sends nothing,
    and adding a row closes an open confirmation.
    """
    script = _script_text()
    served = _served_page()
    panel = _panel(served)
    confirm = _function_body(script, "showMysqlConfirm")

    for list_id, lines in (
        ("mysql-confirm-added", "added"),
        ("mysql-confirm-removed", "removed"),
        ("mysql-confirm-changed", "changed"),
    ):
        assert f'appendMysqlChanges("{list_id}", {lines});' in confirm, list_id
        assert f'<ul id="{list_id}" class="mysql-change-list"></ul>' in panel

    assert "readMysqlEditor()" in confirm
    assert "mysqlFind(mysqlRegistered" in confirm
    assert "mysqlAddress(was) !== mysqlAddress(wanted[i])" in confirm
    assert "pendingMysqlConnections = wanted" in confirm
    assert '<div id="mysql-confirm" hidden>' in panel

    hide = _function_body(script, "hideMysqlConfirm")
    assert "pendingMysqlConnections = null" in hide
    assert "postJson" not in hide and "postMysqlConnections" not in hide

    start_body = _function_body(script, "start")
    cancel = start_body[start_body.index('el("mysql-confirm-no")') :]
    cancel = cancel[: cancel.index("});")]
    assert "hideMysqlConfirm()" in cancel, "Cancel does not drop the pending list"
    for sender in ("postJson", "postMysqlConnections", "mysqlSaveConfirmed"):
        assert sender not in cancel, f"Cancel reaches {sender}"

    assert "hideMysqlConfirm()" in _function_body(script, "addMysqlConnection")


def test_3306_is_a_markup_prefill_and_never_a_page_constant():
    """**E7**, and `0177` determination 4: a prefill, not a default.

    `MysqlConnection.port` is required and strict, so the contract fills in
    nothing. The port box carries 3306 in the served markup, which the engineer
    accepts or overwrites, and `app.js` holds no copy -- not as a constant, not
    in a fallback and not in a comment. Adding a row therefore leaves the port
    box as typed and clears the other five, and a box holding anything but a
    whole number is sent as typed for the backend to refuse.
    """
    script = _script_text()
    served = _served_page()
    panel = _panel(served)

    assert re.search(r'<input id="mysql-new-port"[^>]*\svalue="3306"', panel)
    assert served.count('value="3306"') == 1
    assert "3306" not in script, "app.js holds a copy of the port prefill"

    adder = _function_body(script, "addMysqlConnection")
    assert 'mysqlText("mysql-new-port")' in adder
    assert 'el("mysql-new-port")' not in adder, "adding a row resets the port box"
    for box in (
        "mysql-new-name",
        "mysql-new-host",
        "mysql-new-database",
        "mysql-new-user",
        "mysql-new-credential",
    ):
        assert f'mysqlText("{box}")' in adder, box
        assert f'el("{box}")' in adder, f"adding a row leaves #{box} filled"

    port = _function_body(script, "mysqlPort")
    assert "Number(raw)" in port
    assert "null" not in port, "a cleared port is sent as a value nobody typed"


def test_the_panel_takes_a_credential_name_and_never_a_password():
    """**E8**, and `0090` decision 5: a credential NAME, and no password field.

    The box is a text box labelled with what it takes. The bold sentence under
    it names the console command that stores the password, as the AI-provider
    panel's does, and says that command asks for an API key. No panel id names
    a password, a secret or a key, and the panel's functions call no address but
    the list's own, so the credential store is never read or listed from here.
    """
    script = _script_text()
    panel = _panel(_served_page())

    assert '<input id="mysql-new-credential" type="text"' in panel
    assert '<label for="mysql-new-credential">Stored credential name</label>' in panel
    assert 'type="password"' not in panel, "the panel serves a password field"

    ids = re.findall(r'\bid="(mysql-[a-z-]+)"', panel)
    assert len(ids) >= 20, f"the pin must not be vacuous: found {ids}"
    for element_id in ids:
        for word in ("password", "secret", "key"):
            assert word not in element_id, element_id

    prose = _prose(panel)
    assert S11 in prose
    assert prose.index(S11) > prose.index('id="mysql-add"'), (
        "the never-type-a-password sentence is not under the credential box"
    )

    callers = []
    for name in _panel_functions(script):
        body = _function_body(script, name)
        urls = set(re.findall(r"\b[A-Z][A-Z_]*_URL\b", body))
        assert urls <= {"CONFIG_MYSQL_URL"}, f"{name} calls {sorted(urls)}"
        assert not re.findall(r'"/[^"]*"', body), f"{name} names a path"
        if urls:
            callers.append(name)
    assert callers == ["loadMysqlConnections", "postMysqlConnections"], callers


def test_the_panel_names_the_door_and_says_what_it_needs():
    """**E9**, and `0187` Q4: the command by name, and its limit said plainly.

    Nothing on the page connects to a database (`0186` decision 1). The panel
    names the introspection command, says both commands need Python 3.11 and a
    copy of the source -- which the installed product does not have (runbook
    section 5.1, `0186` *The door*) -- and says the command connects only over
    TLS it can verify (`0186` decision 18) with a user that can only read.
    """
    prose = _prose(_panel(_served_page()))

    for statement in (S1, S2, S4, S5, S6):
        assert statement in prose, statement
    assert prose.index(S1) < prose.index('id="mysql-load"'), (
        "the panel does not open by saying nothing here connects to a database"
    )


def test_the_panel_says_the_statement_list_and_nothing_else():
    """**E3**. Every sentence of prose the panel serves is on the statement list.

    The six help paragraphs, the two empty-list paragraphs and the confirmation
    lede are each compared whole, whitespace-normalised, so a sentence added,
    dropped or reworded fails here. The introspected address is described in
    words and never spelled (`0187` Q3); the page-wide half of that rule is the
    offline guard in `test_ui_skeleton.py`.
    """
    panel = _panel(_served_page())

    helps = [_prose(p) for p in re.findall(r'<p class="help">(.*?)</p>', panel, re.S)]
    assert helps == list(HELP_PARAGRAPHS), helps
    assert panel.count('class="confirm-lede"') == 1

    for element_id, statement in (
        ("mysql-registered-empty", S9),
        ("mysql-editor-empty", S10),
    ):
        found = re.search(rf'<p id="{element_id}" hidden>(.*?)</p>', panel, re.S)
        assert found and _prose(found.group(1)) == statement, element_id

    lede = re.search(r'<p class="confirm-lede">(.*?)</p>', panel, re.S)
    assert lede and _prose(lede.group(1)) == S13
    assert "filed under the connection's name and the database's name" in _prose(panel)


def test_the_panel_follows_no_job_and_calls_no_journey_helper():
    """**E11**'s second part. No journey is this panel's.

    The panel reads and replaces a list synchronously, so it adds no journey
    descriptor and touches no polling machinery. A journey here would route its
    status and error through `pollJob` and the boxed-error idiom, and the
    ERROR_HELP census and the journey count would both have moved. Asserted
    over the derived element set and every panel function.
    """
    script = _script_text()

    claimed = set(
        re.findall(
            r'\b(?:statusId|errorId|trackId|barId|buttonId)\s*:\s*"([^"]+)"',
            script,
        )
    )
    assert claimed, "no journey descriptor names any element"

    elements = set(MYSQL_ELEMENT.findall(script))
    assert len(elements) >= 20, f"the pin must not be vacuous: found {elements}"
    for element_id in sorted(elements):
        assert element_id not in claimed, f"a journey claims #{element_id}"

    for name in _panel_functions(script):
        body = _function_body(script, name)
        for helper in JOURNEY_HELPERS:
            assert helper not in body, f"{name} calls {helper}"


def test_the_panel_cannot_render_as_an_empty_box():
    """The trap `0111` decision 4 named, for this panel's two paragraphs.

    `index.html` hides boxed error elements through three explicit id-selector
    lists. The panel follows `#provider-error`'s plain `textContent` idiom, so
    `#mysql-status` and `#mysql-error` must be ABSENT from those lists and
    PRESENT in the stylesheet under rules of their own -- both directions,
    because absence alone would pass for an element with no styling at all.
    """
    served = _served_page()
    script = _script_text()

    lists = []
    for match in re.finditer(r"^\s*#browse-error", served, re.M):
        start = match.start()
        end = served.find("}", start)
        assert end != -1, "an unterminated CSS rule follows #browse-error"
        lists.append(served[start : end + 1])
    assert len(lists) == 3, f"expected three boxed-error lists, found {len(lists)}"

    for element_id in ("mysql-status", "mysql-error"):
        for selector_list in lists:
            assert f"#{element_id}" not in selector_list, element_id

    for rule in (
        "#mysql-panel {",
        "#mysql-panel > summary {",
        "#mysql-status {",
        "#mysql-error {",
        "#mysql-confirm[hidden]",
    ):
        assert rule in served, f"the panel has no {rule!r} rule of its own"
    assert "#mysql-status, #mysql-error" not in served

    for setter in ("setMysqlStatus", "setMysqlError"):
        body = _function_body(script, setter)
        assert "node.textContent = text;" in body, setter
        assert "shown" not in body, setter
