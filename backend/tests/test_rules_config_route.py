"""The rule-library selection -- the store, the resolver and the route.

Pins `0178` Q3, Q4, Q7 and its determinations 3, 4, 5, 9 and 10, on
`test_rag_config_route.py`'s form. The substance is determination 5: every
non-null id must name a page in the library, for the slot's own language,
and the file model runs the SAME check the request does -- so a bad id is a
`422` at the moment it is posted and, if it ever reached the disk by another
route, reads as the empty selection with the shipped default applying. The
direction of determination 4 -- saved beats default -- is asserted with the
loser named as well as the winner.

`AUTOMATIONAI_DATA_DIR` is redirected per test rather than session-wide, for
the reason `test_config_route.py` gives: a file written into the shared
directory would outlive the test that wrote it.
"""

import json
from collections.abc import Iterator
from pathlib import Path
from typing import get_args

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from backend.app import config_store
from backend.app.config_store import (
    EMPTY_RULES_CONFIG,
    RULES_CONFIG_FILENAME,
    RulesConfigFile,
    RulesSelection,
    read_rules_config,
    resolve_rules_selection,
    write_rules_config,
)
from backend.app.main import app
from backend.app.routes import config as config_route
from backend.app.routes.config import RulesConfigRequest, RulesSelectionSources
from backend.app.rule_library import DEFAULT_RULE_SETS, RULE_LANGUAGES

RULES_CONFIG_PATH = "/config/rules"

ALL_UNSET = {"st": None, "quickscript": None, "sql": None, "cpp": None, "csharp": None}
SHIPPED = {
    "effective": {
        "st": "st_twincat",
        "quickscript": "quickscript_wonderware",
        "sql": "sql_mysql",
        "cpp": "cpp_twincat",
        "csharp": "csharp_twincat",
    },
    "sources": {
        "st": "default",
        "quickscript": "default",
        "sql": "default",
        "cpp": "default",
        "csharp": "default",
    },
}


@pytest.fixture()
def data_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """An isolated data directory."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    yield tmp_path


@pytest.fixture()
def client(data_dir: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    """An authenticated client against the isolated data directory."""
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    test_client = TestClient(app)
    test_client.headers.update({"Authorization": "Bearer test-token"})
    yield test_client


def _write_raw(data_dir: Path, contents: str) -> None:
    (data_dir / RULES_CONFIG_FILENAME).write_text(contents, encoding="utf-8")


def selected(**slots: str) -> RulesConfigFile:
    return RulesConfigFile(selection=RulesSelection(**slots))


# --------------------------------------------------------------------------
# The store -- 0087 decision 7's bound, carried to a seventh fixed-key file
# --------------------------------------------------------------------------


def test_the_store_is_one_fixed_key_file_that_overwrites_itself(data_dir: Path) -> None:
    """0087 decision 7: it never accumulates, so it has nothing to clean up."""
    write_rules_config(selected(st="st_twincat"))
    write_rules_config(selected())

    files = sorted(p.name for p in data_dir.iterdir() if p.is_file())
    assert files == [RULES_CONFIG_FILENAME]
    assert read_rules_config().selection.st is None


def test_the_write_is_atomic_and_leaves_no_temporary_behind(data_dir: Path) -> None:
    """The one atomic write `config_store.py` has, reused unchanged."""
    write_rules_config(selected(st="st_twincat"))
    assert not (data_dir / (RULES_CONFIG_FILENAME + ".tmp")).exists()
    stored = json.loads((data_dir / RULES_CONFIG_FILENAME).read_text(encoding="utf-8"))
    assert stored == {"selection": dict(ALL_UNSET, st="st_twincat")}


def test_saving_the_rules_file_touches_no_sibling_file(data_dir: Path) -> None:
    """The stores stay independent: one name written, nothing else created."""
    config_store.write_config(config_store.LlmConfigFile(model="llm"))
    before = (data_dir / config_store.CONFIG_FILENAME).read_bytes()

    write_rules_config(selected(st="st_twincat"))

    assert (data_dir / config_store.CONFIG_FILENAME).read_bytes() == before
    files = sorted(p.name for p in data_dir.iterdir() if p.is_file())
    assert files == [config_store.CONFIG_FILENAME, RULES_CONFIG_FILENAME]


def test_an_absent_store_reads_as_the_empty_selection(data_dir: Path) -> None:
    """The state on every fresh install."""
    assert not (data_dir / RULES_CONFIG_FILENAME).exists()
    assert read_rules_config() == EMPTY_RULES_CONFIG
    assert read_rules_config().selection.by_language() == ALL_UNSET


@pytest.mark.parametrize(
    "contents",
    [
        "{ not json at all",
        "[]",
        '"a string"',
        '{"selection": "st_twincat"}',
        '{"selection": {"st": ["not", "a", "string"]}}',
        '{"selection": {"st": "st_twincat", "python": "py_cpython"}}',
    ],
)
def test_a_corrupt_store_reads_as_the_empty_selection(data_dir: Path, contents: str) -> None:
    """0090 decision 4's forgiveness, reused: nothing is deleted on a bad read.

    The last two are the selection shape's own refusals -- a slot that is
    not a string, and a key outside the five languages (`extra="forbid"`
    INSIDE the selection) -- read as empty because a selection the file
    cannot honour whole is honoured in no part.
    """
    _write_raw(data_dir, contents)
    assert read_rules_config() == EMPTY_RULES_CONFIG
    assert (data_dir / RULES_CONFIG_FILENAME).exists(), "a bad read must not delete the file"


def test_an_unknown_top_level_key_in_the_file_keeps_the_selection(data_dir: Path) -> None:
    """`extra="ignore"` at the top level only: a newer build's key is skipped."""
    _write_raw(data_dir, json.dumps({"selection": {"st": "st_twincat"}, "a_future_key": 1}))
    assert read_rules_config().selection.st == "st_twincat"


@pytest.mark.parametrize(
    "selection",
    [
        {"st": "st_siemens"},  # a page the library does not hold
        {"quickscript": "st_twincat"},  # a page for another language
        {"st": "quickscript_wonderware"},  # the mirror: a quickscript page in the st slot
        {"st": "sql_mysql"},  # the mirror again, from `P17-E2`: a sql page in the st slot
        {"st": "cpp_twincat"},  # the mirror a third time (`P17-F2`): cpp in st
        {"st": "csharp_twincat"},  # the mirror a fourth time (`P17-G2`): csharp in st
        {"st": "st_twincat", "sql": "st_twincat"},  # one good slot, one wrong-language slot
    ],
)
def test_a_saved_id_the_library_cannot_honour_reads_as_the_empty_selection(
    data_dir: Path, selection: dict[str, str]
) -> None:
    """0178 determination 5, on 0132 decision 2's form: the file model runs
    the same check the request does, so a bad slot on disk is not honoured
    in part -- the whole selection reads as empty and the default applies."""
    _write_raw(data_dir, json.dumps({"selection": selection}))
    assert read_rules_config() == EMPTY_RULES_CONFIG
    resolved = resolve_rules_selection()
    assert resolved.effective == SHIPPED["effective"]
    assert resolved.sources == SHIPPED["sources"]


def test_the_request_and_the_file_agree_on_what_the_library_holds() -> None:
    """One validator shared through one function, so the two cannot drift."""
    for bad in (
        {"st": "st_siemens"},
        {"quickscript": "st_twincat"},
        {"st": "quickscript_wonderware"},
        {"st": "sql_mysql"},
        {"st": "cpp_twincat"},
        {"st": "csharp_twincat"},
    ):
        with pytest.raises(ValidationError):
            RulesConfigRequest.model_validate({"selection": bad})
        with pytest.raises(ValidationError):
            RulesConfigFile.model_validate({"selection": bad})
    good = {"selection": {"st": "st_twincat"}}
    assert RulesConfigRequest.model_validate(good).selection.st == "st_twincat"
    assert RulesConfigFile.model_validate(good).selection.st == "st_twincat"


# --------------------------------------------------------------------------
# The resolver -- 0178 determination 4
# --------------------------------------------------------------------------


def test_an_empty_store_resolves_to_the_shipped_defaults(data_dir: Path) -> None:
    """Nothing saved anywhere: every language runs on its shipped page with
    source `default`; from `P17-G2` the map covers all five, so no language
    is null and `unset`."""
    resolved = resolve_rules_selection()
    assert resolved.effective == SHIPPED["effective"]
    assert resolved.sources == SHIPPED["sources"]
    assert DEFAULT_RULE_SETS == {
        "st": "st_twincat",
        "quickscript": "quickscript_wonderware",
        "sql": "sql_mysql",
        "cpp": "cpp_twincat",
        "csharp": "csharp_twincat",
    }


def test_a_saved_id_wins_over_the_shipped_default(data_dir: Path) -> None:
    """Implemented backwards -- the default over the file -- this is what fails."""
    write_rules_config(selected(st="st_twincat"))

    resolved = resolve_rules_selection()
    assert resolved.effective["st"] == "st_twincat"
    assert resolved.sources["st"] == "saved"
    assert resolved.sources["quickscript"] == "default"
    assert resolved.sources["sql"] == "default"


def test_a_blank_saved_slot_is_treated_as_absent(data_dir: Path) -> None:
    """Whitespace in the file is not a saved id; the default applies."""
    _write_raw(data_dir, json.dumps({"selection": {"st": "   "}}))
    assert read_rules_config().selection.st is None
    resolved = resolve_rules_selection()
    assert resolved.effective["st"] == "st_twincat"
    assert resolved.sources["st"] == "default"


def test_no_environment_variable_reaches_the_resolver(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """0178 determination 9: two layers, and `environment` is not a member.

    No `AUTOMATIONAI_RULES*` variable exists and none is added; setting one
    changes nothing, which is what keeps the three-member literal honest.
    """
    monkeypatch.setenv("AUTOMATIONAI_RULES_ST", "st_siemens")
    monkeypatch.setenv("AUTOMATIONAI_RULES_SQL", "sql_mysql")

    resolved = resolve_rules_selection()
    assert resolved.effective == SHIPPED["effective"]
    assert resolved.sources == SHIPPED["sources"]
    assert "environment" not in get_args(config_route.RulesConfigSource)
    assert set(get_args(config_route.RulesConfigSource)) == {"saved", "default", "unset"}


# --------------------------------------------------------------------------
# The route -- 0178 Q4
# --------------------------------------------------------------------------


def test_the_route_is_protected(data_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Both operations, not just the one a behavioural sample happens to hit."""
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    anonymous = TestClient(app)
    assert anonymous.get(RULES_CONFIG_PATH).status_code == 401
    assert anonymous.post(RULES_CONFIG_PATH, json={"selection": {}}).status_code == 401


def test_get_reports_the_library_and_the_three_parts(client: TestClient) -> None:
    """0178 Q4, on 0090 decision 3's form plus the listing."""
    body = client.get(RULES_CONFIG_PATH).json()
    assert set(body) == {"library", "effective", "sources", "saved"}
    assert body["library"] == [
        {
            "id": "cpp_twincat",
            "version": 1,
            "language": "cpp",
            "vendor": "twincat",
            "title": body["library"][0]["title"],
        },
        {
            "id": "csharp_twincat",
            "version": 1,
            "language": "csharp",
            "vendor": "twincat",
            "title": body["library"][1]["title"],
        },
        {
            "id": "quickscript_wonderware",
            "version": 1,
            "language": "quickscript",
            "vendor": "wonderware",
            "title": body["library"][2]["title"],
        },
        {
            "id": "sql_mysql",
            "version": 1,
            "language": "sql",
            "vendor": "mysql",
            "title": body["library"][3]["title"],
        },
        {
            "id": "st_twincat",
            "version": 1,
            "language": "st",
            "vendor": "twincat",
            "title": body["library"][4]["title"],
        },
    ]
    assert body["library"][0]["title"]
    assert body["library"][1]["title"]
    assert body["library"][2]["title"]
    assert body["library"][3]["title"]
    assert "body" not in body["library"][0]
    assert body["saved"] == ALL_UNSET
    assert body["effective"] == SHIPPED["effective"]
    assert body["sources"] == SHIPPED["sources"]


def test_post_saves_and_answers_with_what_is_now_in_force(client: TestClient) -> None:
    """The round trip a page performs, re-resolved rather than echoed."""
    body = client.post(RULES_CONFIG_PATH, json={"selection": {"st": "st_twincat"}}).json()

    assert body["saved"] == dict(ALL_UNSET, st="st_twincat")
    assert body["effective"] == SHIPPED["effective"]
    assert body["sources"]["st"] == "saved"
    assert body["sources"]["sql"] == "default"
    assert read_rules_config().selection.st == "st_twincat"


def test_post_replaces_the_selection_whole(client: TestClient) -> None:
    """One fixed-key file, replaced rather than merged: an omitted slot is cleared."""
    client.post(RULES_CONFIG_PATH, json={"selection": {"st": "st_twincat"}})
    body = client.post(RULES_CONFIG_PATH, json={"selection": {}}).json()

    assert read_rules_config().selection.st is None
    assert body["saved"] == ALL_UNSET
    assert body["effective"]["st"] == "st_twincat"
    assert body["sources"]["st"] == "default"


def test_an_emptied_slot_brings_the_shipped_default_back(client: TestClient) -> None:
    """A form posts "" for a field the user emptied, and the default is
    visible as coming into force in the same round trip -- which is the
    reason the response is re-resolved and not echoed."""
    client.post(RULES_CONFIG_PATH, json={"selection": {"st": "st_twincat"}})
    body = client.post(RULES_CONFIG_PATH, json={"selection": {"st": "   "}}).json()

    assert read_rules_config().selection.st is None
    assert body["saved"]["st"] is None
    assert body["effective"]["st"] == "st_twincat"
    assert body["sources"]["st"] == "default"


@pytest.mark.parametrize(
    "payload",
    [
        {},  # selection is required
        {"selection": "st_twincat"},  # not an object
        {"selection": {"st": "st_siemens"}},  # a page the library does not hold
        {"selection": {"quickscript": "st_twincat"}},  # a page for another language
        {"selection": {"st": "quickscript_wonderware"}},  # the mirror, the st slot
        {"selection": {"st": "St_TwinCAT"}},  # ids are exact
        {"selection": {"st": ["st_twincat"]}},  # a slot is a string or null
        {"selection": {"python": "py_cpython"}},  # a key outside the five
        {"selection": {"st": "st_twincat"}, "unknown_key": 1},
        {"selection": {"st": "st_twincat"}, "body": "# Identifier rules\n..."},
        {"selection": {"st": "st_twincat"}, "page": {"id": "x", "text": "..."}},
    ],
)
def test_a_body_the_model_forbids_is_refused(client: TestClient, payload: dict[str, object]) -> None:
    """0027 decision 3 and the 422 the contract declares.

    The last two are `0034` decision 4's line: no request field carries page
    text, so any spelling of one is an unknown key and a `422`.
    """
    assert client.post(RULES_CONFIG_PATH, json=payload).status_code == 422
    assert read_rules_config() == EMPTY_RULES_CONFIG


# --------------------------------------------------------------------------
# The literals and the shapes cannot drift from the library
# --------------------------------------------------------------------------


def test_the_language_literal_cannot_drift_from_the_library() -> None:
    """The `Literal` is written out because a Literal needs literal members.

    That is the drift this pins: a sixth language in the library and not in
    the wire literal would be listable and silently unselectable, or the
    reverse. The selection's slots and the sources' slots are the same five.

    From `P17-G2` the default map covers every declared language, so the two
    sets are equal: a strict subset was true at four of five and false at
    five of five, and the fact it guarded -- every default is a declared
    language -- is the equality's weaker half.
    """
    declared = tuple(get_args(config_route.RuleLanguage))
    assert declared == RULE_LANGUAGES
    assert declared == ("st", "quickscript", "sql", "cpp", "csharp")
    assert tuple(RulesSelection.model_fields) == RULE_LANGUAGES
    assert tuple(RulesSelectionSources.model_fields) == RULE_LANGUAGES
    assert set(DEFAULT_RULE_SETS) == set(declared)


def test_the_request_carries_ids_and_nothing_else() -> None:
    """E9's wire half: exactly one property, and its values are ids."""
    assert list(RulesConfigRequest.model_fields) == ["selection"]
    schema = RulesConfigRequest.model_json_schema()
    assert schema["additionalProperties"] is False
    assert schema["required"] == ["selection"]
    for slot in schema["$defs"]["RulesSelection"]["properties"].values():
        assert slot["anyOf"] == [{"type": "string"}, {"type": "null"}]
