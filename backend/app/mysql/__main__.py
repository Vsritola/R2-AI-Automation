"""The MySQL introspection command (P17-E3, record 0186) -- SAFETY-CRITICAL: the door.

    python -m backend.app.mysql list
    python -m backend.app.mysql introspect <name>

The only way in (Q1): no route, no job and no page control opens a MySQL
connection. Deliberately not `argparse`, on `credentials.py`'s shape (0029
D1): two verbs and one positional, and the password is never an argument --
`introspect.connect_named` loads it by the connection's credential NAME.

`list` reads `mysql-config.json` (the `/config/mysql` list, through
`read_mysql_config`) and prints each connection's name, host, port, database,
user and credential NAME. It opens no connection and reads no credential.
`introspect <name>` is the one verb that connects: it opens the named
connection over verified TLS (record 0186), runs the six read-only queries,
writes the nodes through the store's `index_file` and prints the counts and
the file key. An unknown name exits 1 naming the known ones; a
`MysqlIntrospectionError` is one `error:` line on stderr, exit 1; anything
else prints the usage, exit 2.

Run it with the backend stopped: it writes the graph store from a second
process, and the page learns of the new rows only on its next query. The
installed product has no way to run it -- like the credential command, it
needs a Python 3.11 checkout of the repository (runbook section 5.1).
"""

from __future__ import annotations

import sys
from collections.abc import Sequence

from backend.app.config_store import read_mysql_config
from backend.app.graph.models import NodeKind
from backend.app.mysql.driver import Driver, PyMysqlDriver
from backend.app.mysql.executor import MysqlIntrospectionError
from backend.app.mysql.introspect import (
    connect_named,
    file_key,
    introspect,
    write_introspection,
)

USAGE = (
    "usage: python -m backend.app.mysql introspect <name>\n"
    "       python -m backend.app.mysql list"
)


def main(argv: Sequence[str] | None = None, driver: Driver | None = None) -> int:
    """List the named connections, or introspect one of them by name."""
    args = list(sys.argv[1:] if argv is None else argv)
    verb = args[0] if args else "help"

    if verb == "list" and len(args) == 1:
        connections = read_mysql_config().connections
        if not connections:
            print("No MySQL connections are registered on /config/mysql")
        for connection in connections:
            print(
                f"{connection.name} host={connection.host} port={connection.port} "
                f"database={connection.database} user={connection.user} "
                f"credential={connection.credential_name}"
            )
        return 0

    if verb == "introspect" and len(args) == 2:
        connections = read_mysql_config().connections
        chosen = next((c for c in connections if c.name == args[1]), None)
        if chosen is None:
            known = ", ".join(c.name for c in connections) or "(none)"
            print(
                f"error: no MySQL connection named {args[1]!r}; known: {known}",
                file=sys.stderr,
            )
            return 1
        try:
            executor = connect_named(driver if driver is not None else PyMysqlDriver(), chosen)
            try:
                result = introspect(executor, chosen)
            finally:
                executor.close()
        except MysqlIntrospectionError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        write_introspection(result, chosen.name)
        tables = [n for n in result.nodes if n.kind == NodeKind.DB_TABLE]
        views = sum(1 for n in tables if n.attrs.get("object") == "view")
        columns = sum(1 for n in result.nodes if n.kind == NodeKind.DB_COLUMN)
        routines = sum(1 for n in result.nodes if n.kind == NodeKind.DB_ROUTINE)
        print(
            f"tables={len(tables) - views} views={views} columns={columns} "
            f"routines={routines} file={file_key(chosen)}"
        )
        return 0

    print(USAGE, file=sys.stderr)
    return 2


if __name__ == "__main__":  # pragma: no cover - exercised as a subprocess
    raise SystemExit(main())
