"""Tests for agent.py: python3 -I agents/ai-tech-news/test_agent.py
Everything runs in a temporary folder with fake models: no network, no Telegram, no HeyGen, no Chrome."""
import datetime as dt
import importlib.util
import io
import json
import os
import tempfile
import unittest
import urllib.error

spec = importlib.util.spec_from_file_location("agent", os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent.py"))
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
REAL_RUN, REAL_CLAUDE, REAL_OPEN, REAL_NOW = a.subprocess.run, a.run_claude, a.urllib.request.urlopen, a.now
D, VID = "2026-01-01", "secret-voice-id"
URL = "https://www.rednote.com/user/profile/0123456789abcdef01234567/89abcdef0123456789abcdef?xsec_token=AB_x-1=&xsec_source=pc_user"


class Base(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        r = self.t.name
        for k, v in dict(RUNTIME=r, STATE=r + "/state", MEM=r + "/memory", LOG=r + "/log", RUNS=r + "/runs", AV=r + "/av",
                         PRIVATE=r + "/private", DB=r + "/state/agent.db", PAUSED=r + "/state/paused").items():
            setattr(a, k, v)
        for d in ("state", "memory", "log", "runs", "av", "private"):
            os.makedirs(os.path.join(r, d))
        json.dump({"voice_id": VID}, open(r + "/private/voice.json", "w"))
        self.at("2026-01-02 12:00")
        self.c = a.db()
        self.rd, self.vd = a.paths(D)

    def tearDown(self):
        a.subprocess.run, a.run_claude, a.urllib.request.urlopen, a.now = REAL_RUN, REAL_CLAUDE, REAL_OPEN, REAL_NOW
        self.c.close()
        self.t.cleanup()

    def at(self, s):
        a.now = lambda: dt.datetime.strptime(s, "%Y-%m-%d %H:%M")

    def one(self, q):
        return [tuple(r) for r in self.c.execute(q)]


class QuietHours(Base):
    def test_daytime(self):
        for given, want in (("2026-12-23 21:30", "2026-12-23 21:30"), ("2026-12-23 23:30", "2026-12-24 08:00"),
                            ("2026-12-24 04:30", "2026-12-24 08:00"), ("2026-12-24 08:00", "2026-12-24 08:00"),
                            ("2026-12-31 22:30", "2027-01-01 08:00")):
            self.assertEqual(a.fmt(a.daytime(a.parse(given))), want)

    def test_night_run_waits(self):
        self.at("2026-01-02 03:00")
        a.run_claude = lambda *x, **k: self.fail("no model at night")
        a.comments(self.c, [{"payload": "{}"}])
        self.assertEqual(self.one("select due from timers where id='comments:morning'"), [("2026-01-02 08:00",)])


class Voice(Base):
    def setUp(self):
        super().setUp()
        json.dump([{"say": "你好"}], open(self.vd + "/script.json", "w"))
        self.calls, self.writes = 0, True

        def relay(cmd, **k):
            self.calls += 1
            self.assertNotIn(VID, " ".join(cmd))
            if self.writes:
                open(a.take_dir(D) + "/audio_url.txt", "w").write("https://x/" + VID)
                json.dump([{"text": "你好"}], open(a.take_dir(D) + "/words.json", "w"))
            return type("P", (), {"stdout": "error for " + VID, "stderr": "", "returncode": 1})
        a.subprocess.run = relay

    def go(self):
        a.st_voice(self.c, D, self.rd, self.vd)

    def test_failed_download_does_not_pay_again(self):
        def down(*x, **k):
            raise urllib.error.URLError("offline")
        a.urllib.request.urlopen = down
        for _ in range(3):
            self.assertRaises(RuntimeError, self.go)
        a.urllib.request.urlopen = lambda *x, **k: io.BytesIO(b"x" * 20000)
        self.go()
        self.assertEqual(self.calls, 1)
        self.assertEqual(sorted(os.listdir(self.vd + "/.voice-heygen-full")), ["full.raw", "words.json"])

    def test_paid_calls_are_capped_and_id_is_scrubbed(self):
        self.writes = False
        for _ in range(a.MAX_VOICE_CALLS):
            with self.assertRaises(RuntimeError) as e:
                self.go()
            self.assertNotIn(VID, str(e.exception))
        with self.assertRaises(a.Hold) as h:
            self.go()
        self.assertEqual((h.exception.at, self.calls), ("voice", a.MAX_VOICE_CALLS))

    def test_expired_link_buys_one_new_take(self):
        def gone(*x, **k):
            raise urllib.error.HTTPError("u", 403, "x", {}, None)
        a.urllib.request.urlopen = gone
        self.assertRaises(RuntimeError, self.go)
        a.urllib.request.urlopen = lambda *x, **k: io.BytesIO(b"x" * 20000)
        self.go()
        self.assertEqual(self.calls, 2)


class Approve(Base):
    def held(self, at, *stages):
        for s in stages:
            a.mark(self.rd, s)
        a.mark(self.rd, "held", {"at": at, "why": "x"})
        return a.approve(self.c, D), a.done_stages(self.rd)

    def payload(self):
        return json.loads(self.one("select payload from inbox")[0][0])

    def test_gate_hold_still_gets_review(self):
        _, s = self.held("gate", "capture", "produce")
        self.assertNotIn("review1", s)
        self.assertFalse(self.payload()["force"])
        ran = []
        a.st_preview = lambda *x: ran.append("preview") or []
        a.review = lambda *x, **k: ran.append("review") or {"verdict": "block", "summary": "no"}
        a.edition(self.c, {"payload": json.dumps(self.payload())})
        self.assertEqual(ran, ["preview", "review"])
        self.assertEqual(a.done_stages(self.rd)["held"]["at"], "review1")

    def test_review1_does_not_approve_review2(self):
        _, s = self.held("review1", "capture", "produce", "gate", "humanize")
        self.assertIn("review1", s)
        self.assertNotIn("review2", s)

    def test_nothing_to_approve(self):
        for at in ("produce", None):
            msg, _ = self.held(at)
            self.assertIn("nothing to approve", msg)
        self.assertIn("nothing to approve", a.approve(self.c, "2026-05-05"))
        self.assertEqual(self.one("select * from inbox"), [])


class Replies(Base):
    def setUp(self):
        super().setUp()
        json.dump([{"fact": "用了1.5万条消息", "quote": "15,000 messages"}], open(self.vd + "/facts.json", "w"))
        self.c.execute("insert into notes values (?,?,?,?,?)", (D, "标题", D + " 20:30", self.vd, "scheduled"))
        self.used = []

    def draft(self, **k):
        return dict({"note": "标题", "url": URL, "name": "小明", "comment": "有意思", "reply": "谢谢，确实挺有意思"}, **k)

    def models(self, drafts, post, held=()):
        def run(c, ev, role, task, allowed, **k):
            self.used.append((role, allowed, task))
            return {"drafts": drafts, "held": list(held)} if role == "community" else post(task)
        a.run_claude = run

    def go(self):
        a.comments(self.c, [{"payload": json.dumps({"date": D})}])

    def all_ok(self, task):
        return {"results": [{"id": r["id"], "posted": True} for r in json.loads(task.split("\n", 1)[1])]}

    def test_reader_cannot_act_and_poster_cannot_script(self):
        self.models([self.draft()], self.all_ok)
        self.go()
        tools = {r: " ".join(t) for r, t, _ in self.used}
        for bad in ("computer", "javascript", "form_input", "file_upload", "Edit(", "Read("):
            self.assertNotIn(bad, tools["community"])
        for bad in ("javascript", "form_input", "file_upload", "Edit(", "Read("):
            self.assertNotIn(bad, tools["replier"])
        self.assertEqual(self.one("select status from replies"), [("posted",)])
        self.go()                                     # the same comment again
        self.assertEqual([u[0] for u in self.used], ["community", "replier", "community"])

    def test_bad_drafts_are_never_posted(self):
        bad = [dict(reply="看这里 https://x.cn"), dict(reply="加我微信聊"), dict(reply="一共9万条消息"), dict(reply="好" * 61),
               dict(reply="第一行\n第二行"), dict(reply="thanks"), dict(url="https://evil.example/62e0"), dict(comment="想找你合作"),
               dict(url="https://creator.rednote.com/new/note-manager")]
        self.models([self.draft(**dict({"name": "u%d" % i}, **b)) for i, b in enumerate(bad)], lambda t: self.fail("posted"))
        self.go()
        self.assertEqual(self.one("select status, count(*) from replies group by 1"), [("held", len(bad))])

    def test_good_number_passes(self):
        self.assertIsNone(a.reply_problem(self.draft(reply="是1.5万条消息"), {"标题": 1}, a.facts_text(self.vd)))

    def test_poster_crash_is_not_retried(self):
        def crash(t):
            raise RuntimeError("chrome closed")
        self.models([self.draft()], crash)
        self.go()
        self.assertEqual(self.one("select status from replies"), [("unclear",)])
        self.models([self.draft()], lambda t: self.fail("posted twice"))
        self.go()
        self.assertEqual(self.one("select count(*) from outbox"), [(1,)])

    def test_pause_and_night_stop_posting(self):
        def drafts_then_night(c, ev, role, task, allowed, **k):
            self.assertEqual(role, "community")
            self.at("2026-01-02 22:40")
            return {"drafts": [self.draft()]}
        a.run_claude = drafts_then_night
        self.go()
        self.assertEqual(self.one("select status from replies"), [("ready",)])
        open(a.PAUSED, "w").close()
        a.run_claude = lambda *x, **k: self.fail("paused")
        self.go()


class Permissions(Base):
    def test_every_role_is_denied_the_private_files(self):
        seen = {}

        def run(cmd, **k):
            seen["denied"], seen["cwd"] = cmd[cmd.index("--disallowedTools") + 1], k["cwd"]
            return type("P", (), {"stdout": json.dumps({"result": "```json\n{}\n```"}), "stderr": "", "returncode": 0})
        a.subprocess.run = run
        a.run_claude(self.c, "e", "producer", "t", [])
        self.assertIn("Read(/%s/**)" % a.PRIVATE, seen["denied"])
        self.assertIn("Bash", seen["denied"])
        self.assertEqual(os.listdir(seen["cwd"]), [])


if __name__ == "__main__":
    unittest.main(warnings="ignore")
