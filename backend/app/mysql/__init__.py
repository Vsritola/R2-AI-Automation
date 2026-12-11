"""MySQL introspection (P17-E3, record 0186): read a named connection's schema into the graph.

Three surfaces here are SAFETY-CRITICAL (0184 D3, carried; record 0186), and a
change to any of them takes a record, never a decision in flight:

1. The credential path -- `introspect.connect_named` is the one function that
   loads a MySQL password (by credential NAME, from the DPAPI store). It hands
   the value to the driver and unbinds it before returning; `driver.py`
   blanks PyMySQL's own copy the moment `connect` returns. The password
   leaves this machine only inside verified TLS: the driver checks the
   server's certificate against the certificates the operating system trusts
   and checks the host name, and refuses a server that offers no TLS (the
   operator's answer "Verified TLS, Windows trust (Recommended)").
2. The read-only executor -- `executor.py` runs six fixed SELECTs, five on
   `information_schema` and `SELECT VERSION()`, after `SET SESSION
   TRANSACTION READ ONLY`, and has no method that takes SQL text.
3. The door -- the console command (`python -m backend.app.mysql`), the only
   way in; no route, no job, no page control opens a connection.

`driver.py` is the only module that imports `pymysql`. `backend/app/main.py`
imports nothing from this package, so the frozen bundle is unaffected (F12).
"""

__all__: list[str] = []
