"""Offline tests: python3 tests/test_logic.py (no API calls, no tmux)."""
import contextlib, datetime as dt, importlib.machinery, importlib.util, io, json, sys, tempfile, unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
loader = importlib.machinery.SourceFileLoader("agent_usage", str(ROOT / "agent-usage"))
au = importlib.util.module_from_spec(importlib.util.spec_from_loader("agent_usage", loader))
loader.exec_module(au)
igpt, ds = au.igpt, au.ds


def utc(day, hour, minute=0):
    return dt.datetime(2026, 12, day, hour, minute, tzinfo=dt.timezone.utc)


def jsonl(*rows):
    f = tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False)
    f.write("\n".join(json.dumps(r) for r in rows) + "\n")
    f.close()
    return f.name


class Peak(unittest.TestCase):
    def test_edges(self):  # 2026-12-30 is a Wednesday, 2026-12-27 a Sunday
        for t, want in ((utc(30, 0, 59), False), (utc(30, 1), True), (utc(30, 4), False),
                        (utc(30, 6), True), (utc(30, 9, 59), True), (utc(30, 10), False), (utc(27, 7), False)):
            self.assertEqual(ds.is_peak(t), want, t)

    def run_ds(self, *argv, peak=True):
        err = io.StringIO()
        with mock.patch.object(ds, "is_peak", return_value=peak), mock.patch.object(ds, "peak_end", return_value=utc(30, 10)), \
             mock.patch.object(ds, "die", side_effect=lambda m, code=1: (_ for _ in ()).throw(SystemExit(code))), \
             mock.patch.object(ds, "find", side_effect=LookupError), mock.patch.object(ds, "start_detached", side_effect=LookupError), \
             mock.patch.object(sys, "argv", ["ds", *argv]), contextlib.redirect_stderr(err):
            try:
                ds.main()
            except SystemExit as e:
                return e.code
            except LookupError:
                return "went on"

    def test_refuses_unless_urgent(self):
        self.assertEqual(self.run_ds("new", "hello"), 7)
        self.assertEqual(self.run_ds("send", "x", "please use --urgent wisely"), 7)
        self.assertEqual(self.run_ds("send", "--urgent", "x", "hello"), "went on")
        self.assertEqual(self.run_ds("new", "--urgent", "hello"), "went on")
        self.assertEqual(self.run_ds("new", "hello", peak=False), "went on")
        self.assertEqual(self.run_ds("show", "x"), "went on")


class Cost(unittest.TestCase):
    def row(self, mid, ts, out):
        return {"type": "assistant", "timestamp": ts, "message": {"id": mid, "model": "deepseek-flash", "usage": {"input_tokens": 0, "output_tokens": out}}}

    def test_price_peak_dedupe_and_since(self):
        f = jsonl(self.row("a", "2026-12-30T12:00:00Z", 1_000_000), self.row("a", "2026-12-30T12:00:00Z", 1_000_000),
                  self.row("b", "2026-12-30T07:00:00Z", 1_000_000))
        self.assertAlmostEqual(ds.usage(f)["usd"], 0.6 + 1.2)
        self.assertAlmostEqual(ds.usage(f, utc(30, 11).timestamp())["usd"], 0.6)


class Context(unittest.TestCase):
    def test_last_answer_counts_and_compact_resets(self):
        a = lambda n, **k: {"type": "assistant", "message": {"usage": {"input_tokens": n, "cache_read_input_tokens": 5}}, **k}
        self.assertEqual(ds.context(jsonl(a(10), a(20), a(99, isSidechain=True))), 25)
        self.assertIsNone(ds.context(jsonl(a(10), {"type": "system", "subtype": "compact_boundary"})))


class CodexTurn(unittest.TestCase):
    def ev(self, kind, **k):
        return {"type": "event_msg", "payload": {"type": kind, **k}}

    def test_states(self):
        start, done = self.ev("task_started"), self.ev("task_complete", last_agent_message="ok")
        self.assertEqual(igpt.turn([jsonl(start)])[0], "busy")
        self.assertEqual(igpt.turn([jsonl(start, done)])[:3], ("idle", 1, "ok"))
        self.assertEqual(igpt.turn([jsonl(start, self.ev("turn_aborted"))])[0], "idle")
        self.assertEqual(igpt.turn([jsonl(start, self.ev("error", message="x"), self.ev("task_complete"))])[0], "error")
        self.assertEqual(igpt.turn([jsonl(start, done), jsonl(start)])[:2], ("busy", 2))  # rewound: second file


    def test_failed_turn_is_an_error_not_an_empty_answer(self):  # records seen in Codex 0.177.4
        for info, msg, temp in (("internal_server_error", "high demand", True),
                                ({"http_connection_failed": {"http_status_code": 503}}, "503", True),
                                ({"response_too_many_failed_attempts": {"http_status_code": 429}}, "429", True),
                                ("other", "stream disconnected before completion", True),
                                ({"http_connection_failed": {"http_status_code": 401}}, "401", False),
                                ("usage_limit_exceeded", "limit", False), ("other", "flagged", False)):
            e = {"message": msg, "codex_error_info": info}
            t = igpt.turn([jsonl(self.ev("task_started"), self.ev("task_complete", last_agent_message=None, error=e))])
            self.assertEqual((t[0], t[3], t[4]), ("error", msg, temp))


class Retry(unittest.TestCase):
    def fail(self, state, error):
        saved = {}
        d = {"session_id": "s", "hook_event_name": "StopFailure", "error": error}
        with mock.patch.object(sys, "stdin", io.StringIO(json.dumps(d))), mock.patch.dict(ds.os.environ, TMUX_PANE="%1"), \
             mock.patch.object(ds, "raw", lambda _: dict(state)), mock.patch.object(ds, "save", lambda _, s: saved.update(s)), \
             mock.patch.object(ds, "STATE", Path(tempfile.mkdtemp())), mock.patch.object(ds.subprocess, "Popen") as p:
            ds.hook()
        return saved["status"], p.called

    def test_only_temporary_and_at_most_five(self):
        now = ds.time.time()
        self.assertEqual(self.fail({}, "server_error"), ("retrying", True))
        self.assertEqual(self.fail({}, "billing_error"), ("error", False))
        self.assertEqual(self.fail({"tries": [now] * 5}, "server_error"), ("error", False))
        self.assertEqual(self.fail({"tries": [now - 1000] * 5}, "server_error"), ("retrying", True))

    def test_stops_when_somebody_went_on(self):
        with mock.patch.object(ds.time, "sleep"), mock.patch.object(ds, "reachable", side_effect=[False, True]):
            self.assertTrue(ds.when_reachable("x", lambda: True))
            self.assertFalse(ds.when_reachable("x", lambda: False))


class Guard(unittest.TestCase):
    def test_ask_becomes_deny(self):
        for given, want in (("ask", "deny"), ("deny", "deny"), ("allow", "allow")):
            hook = json.dumps({"hookSpecificOutput": {"permissionDecision": given}})
            out = io.StringIO()
            with mock.patch.object(sys, "stdin", io.StringIO("{}")), contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
                igpt.guard(["printf", "%s", hook])
            self.assertEqual(json.loads(out.getvalue())["hookSpecificOutput"]["permissionDecision"], want)


class Watch(unittest.TestCase):
    def test_speaks_only_on_crossings(self):
        spent = iter([0.5, 0.5, 0.6, 1.1, 1.2, 2.3])
        used = iter([40, 40, 52, 55, 91, 91])
        spend = lambda: next(spent)
        limits = lambda: {"5-hour": (next(used), 0)}
        out, n = io.StringIO(), iter(range(4))
        def sleep(_):
            if next(n, None) is None:
                raise KeyboardInterrupt
        with mock.patch.object(au, "spent_today", spend), mock.patch.object(au, "plan", limits), \
             mock.patch.object(au, "balance", lambda: 1.5), mock.patch.object(ds, "is_peak", lambda t: False), \
             mock.patch.object(au.time, "sleep", sleep), contextlib.redirect_stdout(out), self.assertRaises(KeyboardInterrupt):
            au.watch(SimpleNamespace(step=1, low=2, every=0))
        said = out.getvalue().splitlines()[2:]  # after the two opening lines
        self.assertEqual([x.split(",")[0][:42] for x in said],
                         ["DeepSeek balance is low: $1.50", "ChatGPT 5-hour limit: 52% used",
                          "DeepSeek spending today passed $1 (~$1.10)", "ChatGPT 5-hour limit: 91% used",
                          "DeepSeek spending today passed $2 (~$2.30)"])


if __name__ == "__main__":
    unittest.main()
