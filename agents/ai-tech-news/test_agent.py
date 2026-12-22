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
REAL_REVIEW, REAL_PREVIEW = a.review, a.st_preview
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
        a.review, a.st_preview = REAL_REVIEW, REAL_PREVIEW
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


class Sources(Base):
    Q = "The lead agent deferred work until after the wedding, even though it was still failing tests."

    def build(self, pick=None, say="它们还在调查", quote=None, body=""):
        sc = [{"say": "这是一条测试新闻，" + "内容内容内容内容，" * 4, "card": {"n": "1"}} for _ in range(5)]
        sc[0].update(quote=dict({"text": self.Q, "mark": "still failing tests"}, **(quote or {})), src="来源：OpenAI")
        sc[-1]["say"] = say
        json.dump({"head": ["标题"], "scenes": sc}, open(self.vd + "/brief.json", "w"))
        json.dump([{"fact": "x", "url": "https://www.openai.com/r", "quote": "Before. " + self.Q + " After."}] * 3, open(self.vd + "/facts.json", "w"))
        json.dump(dict({"source_type": "first-party", "url": "https://openai.com/r"}, **(pick or {})), open(self.vd + "/pick.json", "w"))
        open(self.vd + "/post.md", "w").write("# 标题\n标题\n\n# 正文\n正文%s，AI克隆声音\n\n#a #b #c" % body)
        return " | ".join(a.st_gate(self.c, D, self.rd, self.vd)["issues"])

    def test_original_passes(self):
        self.assertEqual(self.build(), "")

    def test_news_report_needs_a_reason(self):
        wire = {"source_type": "wire", "url": "https://decrypt.co/1"}
        got = self.build(wire)
        self.assertIn("Use the original", got)
        self.assertIn("no fact comes from the picked source", got)
        self.assertEqual(self.build({"source_type": "wire", "original": {"why_not": "court filing is sealed"}}), "")

    def test_no_opinion_in_his_voice(self):
        for w in ("个人看法", "我觉得", "我认为"):
            self.assertIn("opinion", self.build(say=w + "这很有意思"))
            self.assertIn("opinion", self.build(body=w))
        self.assertEqual(self.build(body="你觉得呢？"), "")

    def test_quote_card_is_word_for_word(self):
        self.assertIn("word for word", self.build(quote={"text": self.Q.replace("lead", "whole")}))
        self.assertIn("mark", self.build(quote={"mark": "not there"}))


class Editor(Sources):
    def edits(self, *lines):
        self.assertEqual(self.build(), "")
        tasks = []

        def run(c, ev, role, task, allowed, **k):
            b = json.load(open(self.vd + "/brief.json"))
            b["scenes"][-1]["say"] = lines[len(tasks)]
            json.dump(b, open(self.vd + "/brief.json", "w"))
            tasks.append(task)
            return {"changed": 1}
        a.run_claude = run
        out = a.st_humanize(self.c, D, self.rd, self.vd)
        return out, len(tasks), json.load(open(self.vd + "/brief.json"))["scenes"][-1]["say"]

    def test_second_try_is_kept(self):
        self.assertEqual(self.edits("长" * 17, "改短了"), ("changed 1 lines", 2, "改短了"))

    def test_two_bad_tries_are_reverted(self):
        out, n, say = self.edits("长" * 17, "长" * 18)
        self.assertEqual((out[:8], n, say), ("reverted", 2, "它们还在调查"))


class Publish(Base):
    def go(self, reply="2026-01-02 12:03", **pick):
        json.dump(dict({"url": "https://x.com/1", "source_date": "2026-01-01", "urgent": True, "urgent_why": "big release"}, **pick),
                  open(self.vd + "/pick.json", "w"))
        open(self.vd + "/post.md", "w").write("# 标题\n标题\n\n# 正文\n正文\n\n#a #b #c")
        json.dump([], open(a.STATE + "/seen.json", "w"))
        self.c.execute("delete from notes")
        task = []
        a.run_claude = lambda c, ev, role, t, allowed, **k: task.append(t) or {"published": True, "scheduled_for": reply or None}
        _, slot = a.st_publish(self.c, D, self.rd, self.vd)
        return "Slot: NOW" in task[0], slot, self.one("select status from notes")[0][0]

    def test_urgent_goes_out_now(self):
        self.at("2026-01-02 12:05")
        self.assertEqual(self.go(), (True, "2026-01-02 12:03", "published"))
        self.assertEqual(self.one("select due from timers where id='comments:%s:1'" % D), [("2026-01-02 13:03",)])

    def test_bad_time_does_not_fail_after_publishing(self):
        for bad in ("", "just now"):
            self.assertEqual(self.go(reply=bad), (True, "2026-01-02 12:00", "published"))

    def test_not_urgent(self):
        for k in ({"urgent": False}, {"urgent": "true"}, {"urgent_why": ""}, {"source_date": "2025-12-30"}, {"source_date": None}):
            self.assertEqual(self.go(reply="2026-01-02 20:30", **k), (False, "2026-01-02 20:30", "scheduled"), k)
        self.at("2026-01-02 23:00")
        self.assertFalse(self.go(reply="2026-01-03 12:30", source_date="2026-01-02")[0])


class TikTok(Base):
    Q = "The lead agent deferred work until after the wedding."

    def setUp(self):
        super().setUp()
        self.trd, self.tvd = a.paths(D + a.TT)
        os.makedirs(self.vd + "/assets/shots")
        open(self.vd + "/assets/shots/1.png", "w").close()
        json.dump([{"fact": "x", "url": "https://openai.com/r", "quote": self.Q}], open(self.vd + "/facts.json", "w"))
        json.dump({}, open(self.vd + "/pick.json", "w"))
        self.saved = {k: getattr(a, k) for k in ("st_preview", "st_voice", "st_render", "snapshots", "doc_of")}
        a.st_preview = a.snapshots = lambda *x: []
        a.doc_of = lambda *x: ""
        a.st_voice = lambda *x, **k: self.ran.append("voice " + k["lang"])
        a.st_render = lambda *x: self.ran.append("render")
        self.ran, self.tools, self.verdicts, self.drafts = [], {}, [], [{}]
        a.run_claude = self.model

    def tearDown(self):
        for k, v in self.saved.items():
            setattr(a, k, v)
        super().tearDown()

    def write(self, say="They sent about {fifteen thousand|15,000} messages. ", caption="Hook. AI clone of my voice.", tags="#AI #a #b", **k):
        sc = [{"say": say + "word " * 12, "media": "assets/shots/1.png", "src": "Source: OpenAI"} for _ in range(6)]
        json.dump(dict({"lang": "en", "layout": "tiktok", "head": ["OpenAI agents"], "scenes": sc}, **k), open(self.tvd + "/brief.json", "w"))
        open(self.tvd + "/post.md", "w").write("# Caption\n%s\n\n%s" % (caption, tags))

    def model(self, c, ev, role, task, allowed, **k):
        self.ran.append(role)
        self.tools[role] = " ".join(allowed)
        if role == "tiktok-writer":
            self.write(**(self.drafts.pop(0) if self.drafts else {}))
            return {"ok": True}
        if role == "tiktok-reviewer":
            return {"verdict": self.verdicts.pop(0) if self.verdicts else "pass", "summary": "s", "issues": []}
        return {"published": True, "summary": "ok"}

    def go(self, **k):
        a.tiktok(self.c, {"payload": json.dumps(dict({"date": D}, **k))})

    def gate(self, **k):
        os.makedirs(self.tvd + "/assets/shots", exist_ok=True)
        open(self.tvd + "/assets/shots/1.png", "w").close()
        json.dump([{"quote": self.Q}], open(self.tvd + "/facts.json", "w"))
        self.write(**k)
        return " | ".join(a.tiktok_gate(self.trd, self.tvd)["issues"])

    def test_whole_run_posts_once(self):
        self.go()
        self.go()
        self.assertEqual(self.ran, ["tiktok-writer", "tiktok-reviewer", "voice en", "render", "tiktok-reviewer", "tiktok-publisher"])
        self.assertEqual(self.one("select date, caption from tiktok"), [(D, "Hook. AI clone of my voice.")])
        self.assertNotIn("claude-in-chrome", self.tools["tiktok-writer"] + self.tools["tiktok-reviewer"])

    def test_gate_and_review_fixes(self):
        self.drafts, self.verdicts = [{"tags": "#AI"}, {}, {}], ["fix", "pass", "pass"]
        self.go()
        self.assertEqual(self.ran[:5], ["tiktok-writer"] * 2 + ["tiktok-reviewer", "tiktok-writer", "tiktok-reviewer"])
        self.assertEqual(self.ran[-1], "tiktok-publisher")

    def test_block_holds_before_the_voice_and_can_be_approved(self):
        self.verdicts = ["block"]
        self.go()
        self.assertEqual(self.ran, ["tiktok-writer", "tiktok-reviewer"])
        self.assertIn("approve %s-tiktok" % D, self.one("select text from outbox")[0][0])
        self.assertIn("queued", a.approve(self.c, D + a.TT))
        kind, p = self.one("select kind, payload from inbox")[0]
        self.assertEqual((kind, json.loads(p)["date"]), ("tiktok", D))
        a.tiktok(self.c, {"payload": p})
        self.assertEqual(self.ran[2:], ["voice en", "render", "tiktok-reviewer", "tiktok-publisher"])

    def test_pause_and_night_do_not_post(self):
        self.at("2026-01-02 23:00")
        self.go()
        self.assertNotIn("tiktok-publisher", self.ran)
        self.assertEqual(self.one("select due from timers where kind='tiktok'"), [("2026-01-03 08:00",)])
        self.at("2026-01-03 08:00")
        open(a.PAUSED, "w").close()
        self.go()
        self.assertNotIn("tiktok-publisher", self.ran)
        self.assertEqual(a.done_stages(self.trd)["held"]["at"], "publish")

    def test_gate(self):
        self.assertEqual(self.gate(), "")
        for bad, want in ((dict(say="They sent 15,000 messages. "), "digits"), (dict(say="About {15 thousand|15,000} messages. "), "words only"),
                          (dict(say="他们 sent it. "), "Chinese"), (dict(say="I think it is odd. "), "opinion"),
                          (dict(caption="Hook."), "AI clone"), (dict(tags="#a #b #c #d #e #f"), "hashtags"),
                          (dict(head=["x" * 25]), "24"), (dict(layout=""), "layout")):
            self.assertIn(want, self.gate(**bad), bad)

    def test_edition_queues_it(self):
        for s in ("capture", "produce", "gate", "humanize", "review1", "voice", "render", "review2"):
            a.mark(self.rd, s)
        old = a.st_publish, a.log_video
        a.st_publish, a.log_video = lambda *x, **k: ({"title": "t"}, "2026-01-02 12:30"), lambda *x: None
        try:
            a.edition(self.c, {"payload": json.dumps({"date": D})})
        finally:
            a.st_publish, a.log_video = old
        self.assertEqual(self.one("select id, kind from inbox"), [("tiktok:" + D, "tiktok")])


if __name__ == "__main__":
    unittest.main(warnings="ignore")
