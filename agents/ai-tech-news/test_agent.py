"""Tests for agent.py: python3 -I agents/ai-tech-news/test_agent.py
Everything runs in a temporary folder with fake models: no network, no Telegram, no HeyGen, no Chrome."""
import contextlib
import datetime as dt
import importlib.util
import io
import json
import os
import re
import tempfile
import threading
import unittest
import urllib.error

spec = importlib.util.spec_from_file_location("agent", os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent.py"))
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
REAL_RUN, REAL_CLAUDE, REAL_OPEN, REAL_NOW = a.subprocess.run, a.run_claude, a.urllib.request.urlopen, a.now
REAL_REVIEW, REAL_PREVIEW = a.review, a.st_preview
REAL_FIRST = a.first_post
D, VID = "2026-01-01", "secret-voice-id"
URL = "https://www.tiktok.com/@x.y/video/123"


class Base(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        r = self.t.name
        for k, v in dict(RUNTIME=r, STATE=r + "/state", MEM=r + "/memory", LOG=r + "/log", RUNS=r + "/runs", AV=r + "/av", MUSIC=r + "/music",
                         PRIVATE=r + "/private", WIKI=r + "/wiki", DB=r + "/state/agent.db", PAUSED=r + "/state/paused",
                         CFG_FILE=r + "/settings.json", CFG=a.settings.merged(a.settings.FIRST)).items():
            setattr(a, k, v)
        for d in ("state", "memory", "log", "runs", "av", "private"):
            os.makedirs(os.path.join(r, d))
        json.dump({"voice_id": VID}, open(r + "/private/voice.json", "w"))
        a.first_post = lambda c, p: False              # most tests are about a channel that already has videos
        self.at("2026-01-02 12:00")
        self.c = a.db()
        self.rd, self.vd = a.paths(D + a.TT)

    def tearDown(self):
        a.subprocess.run, a.run_claude, a.urllib.request.urlopen, a.now = REAL_RUN, REAL_CLAUDE, REAL_OPEN, REAL_NOW
        a.review, a.st_preview, a.first_post = REAL_REVIEW, REAL_PREVIEW, REAL_FIRST
        self.c.close()
        self.t.cleanup()

    def at(self, s):
        a.now = lambda: dt.datetime.strptime(s, "%Y-%m-%d %H:%M")

    def one(self, q):
        return [tuple(r) for r in self.c.execute(q)]


class Offline(Base):
    def setUp(self):
        super().setUp()
        self.old, self.net, self.ran = (a.online, a.tiktok, a.sh), [], []
        a.online = lambda: self.net.pop(0)
        a.add_event(self.c, "x", "tiktok", {"date": D})

    def tearDown(self):
        a.online, a.tiktok, a.sh = self.old
        super().tearDown()

    def fail_run(self, c, ev):
        self.ran.append(1)
        raise RuntimeError("no answer")

    def test_waits_without_using_a_try(self):
        a.tiktok = self.fail_run
        self.net = [False]                             # offline at the start: nothing runs
        a.work(self.c)
        self.assertEqual((self.ran, self.one("select status, attempts from inbox")), ([], [("pending", 0)]))
        self.net = [True, False]                       # the network drops in the middle
        a.work(self.c)
        self.assertEqual((self.ran, self.one("select status, attempts from inbox")), ([1], [("pending", 0)]))
        self.net = [True, True] * 3                    # a real failure still stops after three tries
        for _ in range(3):
            a.work(self.c)
        self.assertEqual(self.one("select status, attempts from inbox"), [("failed", 3)])

    def test_an_empty_capture_is_a_failure(self):
        def sh(args, **k):
            os.makedirs(self.rd + "/capture", exist_ok=True)
            open(self.rd + "/capture/items.jsonl", "w").close()
            return "all sources failed"
        a.sh = sh
        with self.assertRaises(RuntimeError):
            a.st_capture(self.c, D, self.rd, self.vd)


class QuietHours(Base):
    def test_daytime(self):
        for given, want in (("2026-12-23 21:30", "2026-12-23 21:30"), ("2026-12-23 23:30", "2026-12-24 08:00"),
                            ("2026-12-24 04:30", "2026-12-24 08:00"), ("2026-12-24 08:00", "2026-12-24 08:00"),
                            ("2026-12-31 22:30", "2027-01-01 08:00")):
            self.assertEqual(a.fmt(a.daytime(a.parse(given))), want)

    def test_night_run_waits(self):
        self.at("2026-01-02 03:00")
        a.run_claude = lambda *x, **k: self.fail("no model at night")
        a.tiktok_comments(self.c, [])
        self.assertEqual(self.one("select due from timers where id='tiktok-comments:morning'"), [("2026-01-02 08:00",)])


class Voice(Base):
    def setUp(self):
        super().setUp()
        json.dump([{"say": "Hello"}], open(self.vd + "/script.json", "w"))
        self.calls, self.writes = 0, True

        def relay(cmd, **k):
            self.calls += 1
            self.assertNotIn(VID, " ".join(cmd))
            if self.writes:
                open(a.take_dir(D) + "/audio_url.txt", "w").write("https://x/" + VID)
                json.dump([{"text": "Hello"}], open(a.take_dir(D) + "/words.json", "w"))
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
        return a.approve(self.c, D + a.TT), a.done_stages(self.rd)

    def payload(self):
        return json.loads(self.one("select payload from inbox")[0][0])

    def test_gate_hold_still_gets_review(self):
        _, s = self.held("gate", "pick")
        self.assertNotIn("review1", s)
        self.assertFalse(self.payload()["force"])
        ran = []
        a.st_preview = lambda *x: ran.append("preview") or []
        a.review = lambda *x, **k: ran.append("review") or {"verdict": "block", "summary": "no"}
        a.tiktok(self.c, {"payload": json.dumps(self.payload())})
        self.assertEqual(ran, ["preview", "review"])
        self.assertEqual(a.done_stages(self.rd)["held"]["at"], "review1")

    def test_review1_does_not_approve_review2(self):
        _, s = self.held("review1", "pick", "write")
        self.assertIn("review1", s)
        self.assertNotIn("review2", s)

    def test_nothing_to_approve(self):
        for at in ("pick", None):
            msg, _ = self.held(at)
            self.assertIn("nothing to approve", msg)
        self.assertIn("nothing to approve", a.approve(self.c, "2026-05-05"))
        a.mark(self.rd, "held", {"at": "review2", "why": "x"})
        self.assertIn("queued", a.approve(self.c, D))                           # the short name works too
        self.c.execute("delete from inbox")
        self.assertEqual(self.one("select * from inbox"), [])


class Replies(Base):
    def setUp(self):
        super().setUp()
        json.dump([{"fact": "They sent 15,000 messages", "quote": "15,000 messages"}], open(self.vd + "/facts.json", "w"))
        self.c.execute("insert into tiktok (date, caption, posted, video) values (?,?,?,?)", (D, "The hook", D + " 20:30", self.vd))
        self.used = []

    def draft(self, **k):
        return dict({"note": "The hook", "url": URL, "name": "sam", "comment": "interesting", "reply": "Thanks, it is a strange one"}, **k)

    def models(self, drafts, post, held=()):
        def run(c, ev, role, task, allowed, **k):
            self.used.append((role, allowed, task))
            return {"drafts": drafts, "held": list(held)} if role == "tiktok-community" else post(task)
        a.run_claude = run

    def go(self):
        a.tiktok_comments(self.c, [])

    def all_ok(self, task):
        return {"results": [{"id": r["id"], "posted": True} for r in json.loads(task.split("\n", 1)[1])]}

    def test_reader_cannot_act_and_poster_cannot_script(self):
        self.models([self.draft()], self.all_ok)
        self.go()
        tools = {r: " ".join(t) for r, t, _ in self.used}
        for bad in ("computer", "javascript", "form_input", "file_upload", "Edit(", "Read("):
            self.assertNotIn(bad, tools["tiktok-community"])
        for bad in ("javascript", "form_input", "file_upload", "Edit(", "Read("):
            self.assertNotIn(bad, tools["tiktok-replier"])
        self.assertEqual(self.one("select status from replies"), [("posted",)])
        self.go()                                     # the same comment again
        self.assertEqual([u[0] for u in self.used], ["tiktok-community", "tiktok-replier", "tiktok-community"])

    def test_bad_drafts_are_never_posted(self):
        bad = [dict(reply="See https://x.co"), dict(reply="DM me"), dict(reply="They sent 9 messages"), dict(reply="x" * 151),
               dict(reply="one\ntwo"), dict(reply="谢谢"), dict(url="https://evil.example/62e0"), dict(comment="想找你合作"),
               dict(reply="I think so"), dict(comment="should I buy the stock?"), dict(url="https://www.tiktok.com/tiktokstudio/comment")]
        self.models([self.draft(**dict({"name": "u%d" % i}, **b)) for i, b in enumerate(bad)], lambda t: self.fail("posted"))
        self.go()
        self.assertEqual(self.one("select status, count(*) from replies group by 1"), [("held", len(bad))])

    def test_good_number_passes(self):
        self.assertIsNone(a.tiktok_reply_problem(self.draft(reply="It was 15,000 messages."), {"The hook": 1}, a.facts_text(self.vd)))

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
            self.assertEqual(role, "tiktok-community")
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
        a.run_claude(self.c, "e", "tiktok-producer", "t", [])
        self.assertIn("Read(/%s/**)" % a.PRIVATE, seen["denied"])
        self.assertIn("Bash", seen["denied"])
        self.assertEqual(os.listdir(seen["cwd"]), [])


class Wiki(Base):
    """Two roles read the wiki copy; no role can write it; without a copy everything works as before."""
    def call(self, role, allowed):
        seen = {}

        def run(cmd, input=None, **k):
            seen.update(allowed=cmd[cmd.index("--allowedTools") + 1].split(","), denied=cmd[cmd.index("--disallowedTools") + 1].split(","), prompt=input)
            return type("P", (), {"stdout": json.dumps({"result": "```json\n{}\n```"}), "stderr": "", "returncode": 0})
        a.subprocess.run = run
        a.run_claude(self.c, "e", role, "t", allowed)
        return seen

    def test_who_reads_and_nobody_writes(self):
        os.makedirs(a.WIKI)
        with open(a.WIKI + "/index.md", "w") as f:
            f.write("# Index\n- [Hooks](concepts/hooks.md): fixed moments\n- [MCP](entities/mcp.md): tools\n- [Notes](sources/n.md): private notes\n")
        roles = [f[:-3] for f in os.listdir(os.path.join(a.HERE, "memory")) if f.startswith("tiktok-")]
        self.assertGreater(len(roles), 10)
        for role in roles:
            mine = ["WebSearch"]
            s = self.call(role, mine)
            reader = role in ("tiktok-producer", "tiktok-writer")
            self.assertEqual("Read(/%s/**)" % a.WIKI in s["allowed"], reader, role)
            self.assertEqual("concepts/hooks.md" in s["prompt"], reader, role)
            self.assertNotIn("private notes", s["prompt"])
            self.assertIn("Edit(/%s/**)" % a.WIKI, s["denied"])
            self.assertFalse([x for x in s["allowed"] if x.startswith(("Edit", "Write")) and a.WIKI in x])
            self.assertEqual(mine, ["WebSearch"])

    def test_no_copy_no_section(self):
        self.assertNotIn("Michael's AI wiki", self.call("tiktok-writer", [])["prompt"])


class Sources(Base):
    def problems(self, facts_url="https://www.openai.com/r", **pick):
        json.dump(dict({"source_type": "first-party", "url": "https://openai.com/r"}, **pick), open(self.vd + "/pick.json", "w"))
        return " | ".join(a.source_problems(self.vd, [{"url": facts_url}]))

    def test_original_source_first(self):
        self.assertEqual(self.problems(), "")
        got = self.problems(source_type="wire", url="https://decrypt.co/1")
        self.assertIn("Use the original", got)
        self.assertIn("no fact comes from the picked source", got)
        self.assertEqual(self.problems(source_type="wire", original={"why_not": "court filing is sealed"}), "")
        self.assertIn("unknown source_type", self.problems(source_type="blog"))


class TikTokBase(Base):
    Q = "The lead agent deferred work until after the wedding."

    def setUp(self):
        super().setUp()
        self.trd, self.tvd = a.paths(D + a.TT)
        os.makedirs(self.tvd + "/assets/shots")
        open(self.tvd + "/assets/shots/1.png", "w").close()
        json.dump([{"fact": "x", "url": "https://openai.com/r", "quote": self.Q}], open(self.tvd + "/facts.json", "w"))
        json.dump({}, open(self.tvd + "/pick.json", "w"))
        self.saved = {k: getattr(a, k) for k in ("st_preview", "st_voice", "st_render", "st_pictures", "snapshots", "doc_of")}
        a.st_preview = a.snapshots = lambda *x: []
        a.doc_of = lambda *x: ""
        a.st_pictures = lambda *x: []
        a.st_voice = lambda *x, **k: self.ran.append("voice")
        a.st_render = lambda *x: self.ran.append("render")
        self.ran, self.tools, self.verdicts, self.drafts = [], {}, [], [{}]
        a.run_claude = self.model

    def tearDown(self):
        for k, v in self.saved.items():
            setattr(a, k, v)
        super().tearDown()

    def write(self, say="They sent about {fifteen thousand|15,000} messages. ", caption="Hook. AI clone of my voice.", tags="#AI #a #b", **k):
        sc = [{"say": say + "word " * 6, "media": "assets/pics/%d.jpg" % i, "src": "AI illustration"} for i in range(6)]
        sc[2].update(media="assets/shots/1.png", src="Source: OpenAI")
        pics = [{"file": s["media"], "kind": "illustration", "prompt": "Two small robots under a flower arch"} for s in sc if "pics" in s["media"]]
        change = k.pop("change", None)
        if change:
            change(sc, pics)
        json.dump(pics, open(self.tvd + "/pictures.json", "w"))
        json.dump(dict({"lang": "en", "layout": "tiktok", "mood": "playful", "head": ["OpenAI agents"], "scenes": sc}, **k), open(self.tvd + "/brief.json", "w"))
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
        a.mark(self.trd, "pick")                      # the story is picked: these tests start at the writer
        a.tiktok(self.c, {"payload": json.dumps(dict({"date": D}, **k))})

    def gate(self, **k):
        os.makedirs(self.tvd + "/assets/shots", exist_ok=True)
        open(self.tvd + "/assets/shots/1.png", "w").close()
        json.dump([{"quote": self.Q}], open(self.tvd + "/facts.json", "w"))
        self.write(**k)
        return " | ".join(a.tiktok_gate(self.trd, self.tvd)["issues"])


class TikTok(TikTokBase):
    def test_whole_run_posts_once(self):
        self.go()
        self.go()
        self.assertEqual(self.ran, ["tiktok-writer", "tiktok-reviewer", "voice", "render", "tiktok-reviewer", "tiktok-publisher"])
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
        self.assertEqual(self.ran[2:], ["voice", "render", "tiktok-reviewer", "tiktok-publisher"])

    def test_pause_and_night_do_not_post(self):
        self.at("2026-01-02 23:00")
        self.go()
        self.assertNotIn("tiktok-publisher", self.ran)
        self.assertEqual(self.one("select due from timers where id like 'tiktok-post:%'"), [("2026-01-03 08:00",)])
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
                          (dict(head=["x" * 25]), "24"), (dict(layout=""), "layout"), (dict(mood="sad"), "mood")):
            self.assertIn(want, self.gate(**bad), bad)

    def test_gate_wants_pictures_not_pages(self):
        shot = {"media": "assets/shots/1.png", "src": "Source: OpenAI"}
        quote = {"media": None, "quote": {"text": self.Q, "mark": "wedding"}, "src": "Source: OpenAI"}

        def drop(sc, pics, *new):                   # put other scenes in, and forget the pictures they replace
            for i, x in new:
                sc[i].update(x)
            pics[:] = [p for p in pics if p["file"] in [s["media"] for s in sc]]
        for want, change in (
                ("", lambda sc, pics: drop(sc, pics, (4, quote))),
                ("both pages of text", lambda sc, pics: drop(sc, pics, (3, quote))),
                ("on average", lambda sc, pics: [s.update(say="word " * 14) for s in sc[1:]]),
                ("pages of text", lambda sc, pics: drop(sc, pics, (4, quote), (5, shot))),
                ("must open on a picture", lambda sc, pics: drop(sc, pics, (0, shot), (2, quote))),
                ("no scene shows the source", lambda sc, pics: sc[2].update(media=sc[0]["media"], src="AI illustration")),
                ("same picture", lambda sc, pics: drop(sc, pics, (3, shot))),
                ("must be exactly", lambda sc, pics: sc[1].update(src="Source: OpenAI")),
                ("not used in any scene", lambda sc, pics: pics.append(dict(pics[0], file="assets/pics/x.jpg"))),
                ("must look like", lambda sc, pics: (pics[0].update(file="../x.jpg"), sc[0].update(media="../x.jpg"))),
                ("at most 6", lambda sc, pics: pics.extend(dict(pics[0], file="assets/pics/y%d.jpg" % i) for i in range(2))),
                ("unknown sfx", lambda sc, pics: sc[1].update(sfx="boom")),
                ("at most 22", lambda sc, pics: sc[1].update(say="word " * 23)),
                ("from one source", lambda sc, pics: [s.update(say="word " * 22) for s in sc])):
            got = self.gate(change=change)
            self.assertTrue(want in got if want else got == "", (want, got))
        json.dump({"shots": {"1": {"url": "x", "picture": True}}}, open(self.tvd + "/shots.json", "w"))   # a product shot is not a page of text
        self.assertEqual(self.gate(change=lambda sc, pics: drop(sc, pics, (0, shot), (2, quote))), "")

    def test_pictures_are_paid_once_and_capped(self):
        os.makedirs(self.trd, exist_ok=True)
        made, keep, old, search, waits = [], a.keep_picture, a.fetch, a.photo_url, a.PHOTO_WAITS
        pic = lambda n, t="Two small robots under a flower arch": {"file": "assets/pics/%s.jpg" % n, "kind": "illustration", "prompt": t}

        def run(args, input=None, **k):
            jobs = json.loads(input[input.index("\n[") + 1:])
            made.extend(j["file"] for j in jobs)
            self.assertNotIn("Bash", args[args.index("--allowedTools") + 1])
            json.dump({j["file"]: "https://x/" + j["file"] for j in jobs}, open(self.trd + "/pictures-urls.json", "w"))
            return type("P", (), {"stdout": "", "stderr": ""})
        a.subprocess.run, a.fetch = run, lambda u, *x: b"jpg"
        a.keep_picture = lambda data, path: open(path, "wb").write(data)
        do = lambda *p: (json.dump(list(p), open(self.tvd + "/pictures.json", "w")), self.saved["st_pictures"](self.trd, self.tvd))[1]
        try:
            self.assertEqual(do(pic("a"), pic("b")), [])
            do(pic("a"), pic("b"))
            self.assertEqual(made, ["a.jpg", "b.jpg"])                          # unchanged: not paid again
            do(pic("a", "One robot reading a letter by the window"), pic("b"))
            self.assertEqual(made, ["a.jpg", "b.jpg", "a.jpg"])
            self.assertRaises(a.Hold, do, *[pic("n%d" % i) for i in range(8)])  # 3 + 8 is over the cap: nothing bought
            self.assertEqual(len(made), 3)
            a.photo_url = lambda q, n: None
            photo = {"file": "assets/pics/p.jpg", "kind": "photo", "query": "zzz"}
            self.assertIn("no free photo", do(photo)[0])

            def busy(q, n):
                raise urllib.error.HTTPError("u", 429, "Too Many Requests", {}, None)
            a.photo_url, a.PHOTO_WAITS = busy, (0, 0)
            self.assertIn("closed to us today", do(photo)[0])                   # a busy photo site never stops the video
        finally:
            a.subprocess.run, a.fetch, a.keep_picture, a.photo_url, a.PHOTO_WAITS = REAL_RUN, old, keep, search, waits

    def test_photo_searches_are_remembered(self):
        asked, old = [], a.fetch
        a.fetch = lambda u, *x: asked.append(u) or json.dumps({"results": [{"url": "https://p/%d.jpg" % i, "license": "cc0" if i else "by"} for i in range(3)]})
        try:
            self.assertEqual([a.photo_url("Laptop", 0), a.photo_url("laptop ", 1), a.photo_url("laptop", 5)], ["https://p/1.jpg", "https://p/2.jpg", None])
        finally:
            a.fetch = old
        self.assertEqual(len(asked), 1)

    def test_music_follows_the_mood(self):
        self.write()
        self.assertIn("none", a.add_music(D, self.tvd))
        os.makedirs(a.MUSIC)
        for n in ("playful-1", "playful-2", "serious-1"):
            open(a.MUSIC + "/%s.wav" % n, "w").close()
        os.makedirs(self.tvd + "/assets", exist_ok=True)
        old, a.sh = a.sh, lambda args, **k: "mixed"
        try:
            got = [a.add_music(d, self.tvd) for d in ("2026-01-01", "2026-01-02")]
        finally:
            a.sh = old
        self.assertEqual({g.split()[-1] for g in got}, {"playful-1.wav", "playful-2.wav"})

    def test_after_a_post_come_comments_and_numbers(self):
        self.go()
        self.assertEqual(self.one("select kind, count(*) from timers where kind in ('tiktok-comments','tiktok-stats') group by 1"),
                         [("tiktok-comments", 6), ("tiktok-stats", 2)])
        got = {}
        a.run_claude = lambda c, ev, role, task, allowed, **k: got.update({role: (task, " ".join(allowed))}) or {}
        a.tiktok_stats(self.c, [{"payload": json.dumps({"date": D, "mark": "24h"})}])
        self.assertIn("24h", got["tiktok-analyst"][0])
        self.assertNotIn("tiktok-lessons.md", got["tiktok-analyst"][1])
        a.tiktok_stats(self.c, [{"payload": json.dumps({"date": D, "mark": "72h"})}])
        self.assertIn("tiktok-lessons.md", got["tiktok-analyst"][1])

    def test_a_post_is_found_by_its_saved_link(self):
        self.go()
        url, got = "https://www.tiktok.com/@x.y/video/%d", []

        def run(c, ev, role, task, allowed, **k):
            got.append((task, " ".join(allowed), k.get("look")))
            return {"summary": "s", "links": [{"date": D + a.TT, "url": url % 1}, {"date": D, "url": url % 2}, {"date": D, "url": "https://evil.com/video/1"}, "odd"]}
        a.run_claude = run
        ev = [{"payload": json.dumps({"date": D, "mark": "24h"})}]
        a.tiktok_stats(self.c, ev)
        self.assertIn("link unknown", got[0][0])
        self.assertTrue("computer" in got[0][1] and got[0][2])       # it may scroll, and only behind the look-only lock
        self.assertEqual(self.one("select link from tiktok"), [(url % 1,)])   # the first good one, never replaced
        a.tiktok_stats(self.c, ev)
        self.assertIn(url % 1, got[1][0])
        self.assertFalse("computer" in got[1][1] or got[1][2])       # nothing to look for: no such tool
        self.c.execute("insert into tiktok (date, caption, posted) values ('2025-12-31', 'Old', '2025-12-31 09:00')")
        a.save_links(self.c, [{"date": "2025-12-31", "url": url % 1}])
        self.assertEqual(self.one("select link from tiktok where date='2025-12-31'"), [(None,)])   # one address, one post
        a.save_links(self.c, [{"date": "2025-12-31 09:00", "url": url % 3}])     # named by its posting time
        self.assertEqual(self.one("select link from tiktok where date='2025-12-31'"), [(url % 3,)])

    def test_old_rows_of_another_platform_are_not_posted(self):
        self.go()
        ok = {"note": "Hook. AI clone of my voice.", "url": "https://www.tiktok.com/@x.y/video/123", "name": "sam", "comment": "is this ai?",
              "reply": "Yes, the voice is an AI clone and the video is made with AI."}
        bad = [dict(ok, name="b%d" % i, **b) for i, b in enumerate((
            {"reply": "Follow me"}, {"reply": "They sent 9 messages"}, {"reply": "谢谢"}, {"reply": "I think so"}, {"reply": "x" * 151},
            {"url": "https://www.tiktok.com/tiktokstudio/comment"}, {"comment": "should I buy the stock?"}))]
        self.c.execute("insert into replies (key, date, note, url, name, comment, reply, status) values ('k', ?, 'n', 'u', 'x', 'c', 'r', 'ready')", (D,))
        posted = []

        def run(c, ev, role, task, allowed, **k):
            if role == "tiktok-community":
                self.assertNotIn("computer", " ".join(allowed))
                return {"drafts": [ok] + bad}
            self.assertEqual(role, "tiktok-replier")
            posted.extend(json.loads(task.split("\n", 1)[1]))
            return {"results": [{"id": r["id"], "posted": True} for r in posted]}
        a.run_claude = run
        a.tiktok_comments(self.c, [])
        self.assertEqual([p["name"] for p in posted], ["sam"])
        self.assertEqual(self.one("select status, count(*) from replies group by 1 order by 1"), [("held", len(bad)), ("posted", 1), ("ready", 1)])

    def test_facts_corrections_go_to_their_owner(self):
        self.verdicts = ["fix"]
        calls = []

        def run(c, ev, role, task, allowed, **k):
            r = self.model(c, ev, role, task, allowed, **k)
            if role == "tiktok-reviewer" and r["verdict"] == "fix":
                r["issues"] = [{"where": "facts.json item 7", "fix": "risk score"}]
            if role == "tiktok-producer":
                calls.append(" ".join(allowed))
                open(self.tvd + "/facts.json", "w").write("broken")
                return {"ok": True}
            return r
        a.run_claude = run
        self.go()
        self.assertEqual(self.ran[:5], ["tiktok-writer", "tiktok-reviewer", "tiktok-producer", "tiktok-writer", "tiktok-reviewer"])
        self.assertNotIn("brief.json", calls[0])
        self.assertIn(self.Q, open(self.tvd + "/facts.json").read())     # a broken edit is put back
        self.assertEqual(self.one("select count(*) from tiktok"), [(1,)])

    CAVEAT = {"where": "assets/shots/1.png, scene 2", "must": True, "fix": "Add the yellow marker on \"could have issues\"."}

    def shot_fix(self, edit, issues=None, log="", marks=2, ok=True):
        """One "fix" review about a screenshot. edit: what the producer does to the entries of shots.json."""
        self.old = {"chrome": "x", "shots": {"1": {"url": "https://openai.com/r", "highlight": ["raw data"], "width": 640},
                                             "2": {"url": "https://openai.com/r", "highlight": ["two"]}}}
        json.dump(self.old, open(self.tvd + "/shots.json", "w"))
        open(self.tvd + "/assets/shots/1.png", "w").write("old picture")
        self.verdicts, self.shot, self.tasks, self.rights = ["fix"], [], [], ""
        real = a.sh

        def sh(args, cwd=None, **k):
            plan = json.load(open(args[2] + "/shots.json"))["shots"]
            self.assertNotEqual(args[2], self.tvd)         # never over the old files
            self.shot.append(plan)
            os.makedirs(args[2] + "/assets/shots")
            for n in plan:
                open(args[2] + "/assets/shots/%s.png" % n, "w").write("new picture")
                json.dump({"marks": [[1, 2]] * marks}, open(args[2] + "/assets/shots/%s.json" % n, "w"))
            return log

        def run(c, ev, role, task, allowed, **k):
            r = self.model(c, ev, role, task, allowed, **k)
            if role == "tiktok-reviewer" and r["verdict"] == "fix":
                r["issues"] = issues or [self.CAVEAT]
            if role == "tiktok-writer":
                self.tasks.append(task)
            if role == "tiktok-producer":
                self.rights = " ".join(allowed)
                plan = json.loads(json.dumps(self.old))
                edit(plan["shots"])
                json.dump(plan, open(self.tvd + "/shots.json", "w"))
                return {"ok": ok}
            return r
        a.run_claude, a.sh = run, sh
        try:
            self.go()
        finally:
            a.sh = real
        self.assertFalse(os.path.exists(self.tvd + "/.retake"))
        return json.load(open(self.tvd + "/shots.json")), open(self.tvd + "/assets/shots/1.png").read()

    def mark_more(self, shots):
        shots["1"]["highlight"].append("could have issues")

    POSTED = ["voice", "render", "tiktok-reviewer", "tiktok-publisher"]

    def test_a_screenshot_fix_goes_to_the_producer_and_is_retaken(self):
        plan, png = self.shot_fix(self.mark_more)
        self.assertEqual(self.ran, ["tiktok-writer", "tiktok-reviewer", "tiktok-producer", "tiktok-reviewer"] + self.POSTED)   # nothing for the writer
        self.assertEqual([list(p) for p in self.shot], [["1"]])            # only the changed shot
        self.assertEqual(png, "new picture")
        self.assertEqual(plan["shots"]["1"]["highlight"], ["raw data", "could have issues"])
        self.assertEqual((plan["chrome"], plan["shots"]["2"]), ("x", self.old["shots"]["2"]))
        self.assertEqual(re.findall(r"Edit\((.*?)\)", self.rights), [a.R(self.tvd + "/shots.json")])

    def test_script_part_of_a_screenshot_fix_still_reaches_the_writer(self):
        both = {"where": "scene 8 say", "must": True, "fix": "Write 'unchecked'. Also put the marker on \"could have issues\" in 1.png"}
        self.shot_fix(self.mark_more, [both, self.CAVEAT])
        self.assertEqual(self.ran[2:5], ["tiktok-producer", "tiktok-writer", "tiktok-reviewer"])
        self.assertIn("unchecked", self.tasks[1])
        self.assertNotIn("yellow marker", self.tasks[1])                   # done: not asked again
        self.assertNotIn("could not be changed", self.tasks[1])

    def test_a_failed_retake_keeps_the_old_files(self):
        def page(shots):
            shots["1"]["url"] = "https://evil.example/x"

        def drop(shots):
            del shots["1"]
        cases = [dict(edit=self.mark_more, log="1: highlight not found: could have issues"), dict(edit=self.mark_more, marks=1),
                 dict(edit=self.mark_more, ok=False), dict(edit=page), dict(edit=drop)]
        for i, k in enumerate(cases):
            with self.subTest(i):
                self.c.execute("DELETE FROM tiktok")
                self.c.execute("DELETE FROM posts")
                if os.path.exists(self.trd + "/stages.json"):
                    os.remove(self.trd + "/stages.json")
                self.ran = []
                plan, png = self.shot_fix(**k)
                self.assertEqual((plan, png), (self.old, "old picture"))
                self.assertEqual(self.ran[2:4], ["tiktok-producer", "tiktok-writer"])
                self.assertIn("could not be changed", self.tasks[1])       # the writer proves the line another way
                self.assertEqual(bool(self.shot), i < 2)

    def test_the_producer_cannot_call_a_text_page_a_picture(self):
        def edit(shots):
            self.mark_more(shots)
            shots["1"]["picture"] = True
        plan, _ = self.shot_fix(edit)
        self.assertNotIn("picture", plan["shots"]["1"])
        self.assertEqual(len(plan["shots"]["1"]["highlight"]), 2)

    def test_a_crash_keeps_the_old_plan(self):
        def edit(shots):
            shots["1"]["url"] = "half done"
            json.dump({"shots": shots}, open(self.tvd + "/shots.json", "w"))
            raise RuntimeError("timeout")
        with self.assertRaises(RuntimeError):
            self.shot_fix(edit)
        self.assertEqual(json.load(open(self.tvd + "/shots.json")), self.old)

    def test_a_word_about_the_script_changes_no_screenshot(self):
        self.shot_fix(lambda shots: None, [{"where": "scene 1 say", "fix": "highlight the surprise first", "must": True}])
        self.assertEqual(self.shot, [])
        self.assertNotIn("could not be changed", self.tasks[1])

    def test_suggestions_never_hold_a_video(self):
        real, idea = {"where": "scene 2", "fix": "wrong name", "must": True}, {"where": "scene 1", "fix": "stronger hook", "must": False}
        self.assertEqual(a.must_fix({"issues": [real, idea]}), [real])
        self.assertEqual(a.must_fix({"issues": [idea]}), [])
        self.assertTrue(a.must_fix({"issues": [{"fix": "no must given"}]}))   # unclear counts as a real fault
        self.assertTrue(a.must_fix({"issues": []}))

    def test_a_fault_only_in_the_private_note_never_holds(self):
        note = {"where": "pick.json: title_en and hook", "fix": "Say 'eight tasks'. This matches scene 1.", "must": True}
        both = {"where": "pick.json hook", "fix": "Say 'eight tasks', in the headline too", "must": True}
        real = {"where": "brief.json head + scene 1; pick.json hook", "fix": "x", "must": True}
        self.assertEqual(a.only_public({"verdict": "fix", "issues": [note]}), {"verdict": "pass", "issues": []})
        self.assertEqual(a.only_public({"verdict": "fix", "issues": [note, both, real]}), {"verdict": "fix", "issues": [both, real]})
        self.assertEqual(a.only_public({"verdict": "block", "issues": [note]})["verdict"], "block")
        self.assertEqual(a.only_public({"verdict": "fix", "issues": []})["verdict"], "fix")

        def run(c, ev, role, task, allowed, **k):
            r = self.model(c, ev, role, task, allowed, **k)
            return {"verdict": "fix", "summary": "s", "issues": [note]} if role == "tiktok-reviewer" else r
        a.run_claude = run
        self.go()
        self.assertEqual(self.ran, ["tiktok-writer", "tiktok-reviewer", "voice", "render", "tiktok-reviewer", "tiktok-publisher"])

    def reviews(self, *rounds):
        """Each round: the "must" of its one issue. Gives back who ran."""
        left = list(rounds)

        def run(c, ev, role, task, allowed, **k):
            r = self.model(c, ev, role, task, allowed, **k)
            if role == "tiktok-reviewer" and left:
                r = {"verdict": "fix", "summary": "s", "issues": [{"where": "scene 1", "fix": "x", "must": left.pop(0)}]}
            return r
        a.run_claude = run
        self.go()
        return self.ran

    def test_suggestions_get_one_round_then_it_posts(self):
        ran = self.reviews(False, False, False)        # preview, preview again, final
        self.assertEqual(ran, ["tiktok-writer", "tiktok-reviewer", "tiktok-writer", "tiktok-reviewer", "voice", "render", "tiktok-reviewer", "tiktok-publisher"])

    def test_a_real_fault_still_holds(self):
        ran = self.reviews(*[True] * a.TT_REVIEWS)
        self.assertNotIn("voice", ran)
        self.assertEqual(a.done_stages(self.trd)["held"]["at"], "review1")

    def test_a_real_fault_in_the_final_holds(self):
        ran = self.reviews(False, False, True)
        self.assertIn("render", ran)
        self.assertNotIn("tiktok-publisher", ran)

    def test_reviewer_sees_earlier_findings(self):
        tasks = []

        def run(c, ev, role, task, allowed, **k):
            tasks.append(task)
            return {"verdict": "fix", "issues": [{"where": "scene 4", "fix": "another agent's action"}]}
        a.run_claude = run
        for stage in ("preview", "final"):
            a.review(self.c, D, self.trd, self.tvd, stage, [])
        self.assertNotIn("another agent's action", tasks[0])
        self.assertIn("another agent's action", tasks[1])

    def test_operator_plans_and_sets_the_hour(self):
        got = []

        def run(c, ev, role, task, allowed, **k):
            got.append((role, " ".join(allowed)))
            open(a.MEM + "/tiktok-strategy.md", "w").write("PLAN-X")
            open(a.MEM + "/tiktok-trends.md", "w").write("# TikTok brief 2026-01-02\nTREND-X")
            return {"post_at": "12:15", "for_michael": ["bio"], "message": "m"}
        a.run_claude = run
        try:
            a.tiktok_operator(self.c, [{"id": "schedule:x", "payload": "{}"}])
            a.tiktok_operator(self.c, [{"id": "schedule:x", "payload": "{}"}])            # done today: no second model run
            self.assertEqual([g[0] for g in got], ["tiktok-operator"])
            self.assertNotIn("computer", got[0][1])
            self.assertIn("PLAN-X", a.prompt_for("tiktok-writer", "t"))
            a.run_claude = self.model
            self.at("2026-01-02 09:00")
            self.go()
            self.assertNotIn("tiktok-publisher", self.ran)
            self.assertEqual(self.one("select due from timers where id like 'tiktok-slot:%'"), [("2026-01-02 12:15",)])
            self.at("2026-01-02 12:15")
            self.go()
            self.assertIn("tiktok-publisher", self.ran)
            self.assertFalse(a.post_time("23:00") or a.post_time("now") or a.post_time("9:00"))
        finally:
            for f in (a.MEM + "/tiktok-strategy.md", a.MEM + "/tiktok-trends.md", a.STATE + "/tiktok-plan.json"):
                if os.path.exists(f):
                    os.remove(f)

    def test_operator_runs_daily_and_plans_when_due(self):
        got, ev, wrote = [], [{"id": "schedule:x", "payload": "{}"}], [True]

        def run(c, ev, role, task, allowed, **k):
            got.append(" ".join(allowed))
            if wrote[0]:
                open(a.MEM + "/tiktok-trends.md", "w").write("# TikTok brief %s\nTREND-X" % a.fmt(a.now())[:10])
            return {"post_at": "now", "message": "m"}
        a.run_claude = run
        open(a.MEM + "/tiktok-strategy.md", "w").write("PLAN")
        a.tiktok_operator(self.c, ev)
        self.assertNotIn("tiktok-strategy.md", got[0].replace("Read(", ""))      # a fresh plan can't be edited
        for role in ("tiktok-producer", "tiktok-writer"):
            self.assertIn("TREND-X", a.prompt_for(role, "t"))
        self.at("2026-01-03 07:40")
        self.assertNotIn("TREND-X", a.prompt_for("tiktok-producer", "t"))       # yesterday's brief is dropped
        os.utime(a.MEM + "/tiktok-strategy.md", (0, 0))
        a.tiktok_operator(self.c, ev)
        self.assertEqual(len(got), 2)
        self.assertIn("Edit(%s)" % a.R(a.MEM + "/tiktok-strategy.md"), got[1])
        self.at("2026-01-04 00:15")
        a.tiktok_operator(self.c, [{"id": "manual:x", "payload": "{}"}])        # a run at night doesn't replace the morning's
        self.assertEqual(json.load(open(a.STATE + "/tiktok-plan.json"))["day"], "")
        self.at("2026-01-04 07:40")
        wrote[0] = False
        os.remove(a.MEM + "/tiktok-trends.md")
        self.assertRaises(RuntimeError, a.tiktok_operator, self.c, ev)          # no brief: tried again, not marked done
        self.assertEqual(json.load(open(a.STATE + "/tiktok-plan.json"))["day"], "")

    def test_profile_changes_are_checked_and_applied_once(self):
        got = []

        def run(c, ev, role, task, allowed, **k):
            got.append((role, task, " ".join(allowed)))
            return {"results": [{"field": "bio", "applied": True, "old": "No bio"}]}
        a.run_claude = run
        good = "One sourced AI news story a day, in plain English"
        for f, v in [("bio", "x" * 81), ("bio", "Visit www.x.com"), ("bio", "DM @me"), ("bio", "每日AI新闻"), ("bio", "I think AI is great"),
                     ("bio", "a\nb"), ("bio", "The official AI news"), ("bio", 5), ("name", "AI News"), ("name", "Michael OpenAI"), ("pin", "https://evil.com/video/1")]:
            self.assertTrue(a.profile_problem(self.c, f, v), (f, v))
        self.assertIsNone(a.profile_problem(self.c, "name", "Michael | AI News"))
        self.assertIsNone(a.profile_problem(self.c, "pin", "https://www.tiktok.com/@me/video/123"))
        self.assertEqual(a.tiktok_profile(self.c, {"bio": "www.x.com"}), [])
        open(a.PAUSED, "w").close()
        self.assertEqual(a.tiktok_profile(self.c, {"bio": good}), [])
        os.remove(a.PAUSED)
        self.assertEqual(got, [])
        out = a.tiktok_profile(self.c, {"bio": good, "username": "x", "why": "w"})
        self.assertIn("Changed", out[0])
        self.assertIn(good, got[0][1])
        self.assertNotIn("username", got[0][1])
        self.assertNotIn("Web", got[0][2])
        self.assertNotIn("javascript", got[0][2])
        self.assertEqual(a.tiktok_profile(self.c, {"bio": good + "!"}), [])     # once in 7 days
        self.at("2026-01-10 12:00")
        a.run_claude = lambda *x, **k: {"results": [{"field": "bio", "applied": False, "untouched": True, "why": "human check"}]}
        self.assertIn("human check", a.tiktok_profile(self.c, {"bio": good + "!"})[0])
        self.assertIsNone(a.profile_problem(self.c, "bio", good + "!"))          # nothing was saved: may be tried again

        def crash(*x, **k):
            raise RuntimeError("boom")
        a.run_claude = crash
        self.assertIn("Not confirmed", a.tiktok_profile(self.c, {"bio": good + "!"})[0])
        self.assertEqual(self.one("select status from profile where status!='refused' order by id"), [("applied",), ("untouched",), ("unclear",)])

    def test_only_tiktok_is_scheduled(self):
        self.c.execute("insert into timers (id, kind, due, status) values ('stats:x:72', 'stats', '2026-01-02 11:00', 'active')")
        self.c.commit()
        self.c.close()
        self.c = a.db()                               # a timer left from an older version is switched off
        self.assertEqual(self.one("select status from timers where id='stats:x:72'"), [("off",)])
        self.assertEqual(self.one("select id from timers where status='active' and daily_at is not null order by id"),
                         [("schedule:tiktok",), ("schedule:tiktok-evening",), ("schedule:tiktok-operator",), ("schedule:tiktok-scout",), ("schedule:tiktok-study",)])

    def quiet_day(self, *answers):
        """The producer's answers in order: None = nothing good, a dict = pick.json."""
        json.dump([{"id": 2, "idea": "What task length means", "why": "w", "source": "s", "added": "2026-01-01", "expires": "2026-02-01", "status": "open"}],
                  open(a.LOG + "/tiktok-topics.json", "w"))
        left, tasks = list(answers), []

        def run(c, ev, role, task, allowed, **k):
            if role != "tiktok-producer":
                return self.model(c, ev, role, task, allowed, **k)
            tasks.append(task)
            p = left.pop(0)
            if p is None:
                return {"ok": False, "summary": "nothing fresh"}
            json.dump(p, open(self.tvd + "/pick.json", "w"))
            json.dump([{"fact": "x", "url": "https://openai.com/r", "quote": self.Q}] * 4, open(self.tvd + "/facts.json", "w"))
            return {"ok": True}

        def shoot(*x):
            os.makedirs(self.tvd + "/assets/shots", exist_ok=True)
            open(self.tvd + "/assets/shots/1.png", "w").close()
            return "ok"
        old = a.st_capture, a.st_shoot
        a.run_claude, a.st_capture, a.st_shoot = run, lambda *x: None, shoot
        try:
            a.tiktok(self.c, {"payload": json.dumps({"date": D})})
        finally:
            a.st_capture, a.st_shoot = old
        return tasks

    OLD = {"hook": "AI tasks double in length every few months.", "scores": [2, 2, 0, 1, 2], "url": "https://openai.com/r", "source_type": "first-party",
           "source_date": "2025-03-19", "topic": 2, "one_source_why": "https://a.com/1 and https://b.com/2 only repeat the post."}

    def test_quiet_day_makes_an_explainer(self):
        self.drafts = [{}, {"caption": "Hook. Source: METR, March 2025. AI clone of my voice."}]
        tasks = self.quiet_day(None, dict(self.OLD, topic=9), self.OLD)
        self.assertNotIn("What task length means", tasks[0])       # news first, without the ideas
        self.assertIn("What task length means", tasks[1])
        self.assertIn("open idea", tasks[2])                       # an idea that isn't in the bank is refused
        self.assertEqual(self.ran.count("tiktok-writer"), 2)       # the first caption had no source date
        self.assertEqual(self.one("select date from tiktok"), [(D,)])
        self.assertEqual(json.load(open(a.LOG + "/tiktok-topics.json"))[0]["status"], "used")

    def test_no_news_and_no_explainer_holds(self):
        self.assertEqual(len(self.quiet_day(None, None)), 2)
        self.assertEqual(a.done_stages(self.trd)["held"]["at"], "pick")

    def test_explainer_rules(self):
        self.quiet_day(None, None)
        self.assertEqual(a.explainer_problem(self.OLD), "")
        for bad in ({"source_date": "2024-12-01"}, {"source_date": "2026-01-09"}, {"source_date": None}, {"topic": None}):
            self.assertNotEqual(a.explainer_problem(dict(self.OLD, **bad)), "", bad)
        json.dump(dict(self.OLD, explainer=True), open(self.tvd + "/pick.json", "w"))
        self.assertEqual(a.explainer_text_problems(self.tvd, ["It grew."], [], "Source: METR, March 2025."), [])
        self.assertEqual(len(a.explainer_text_problems(self.tvd, ["METR just released this."], [], "Source: METR.")), 2)
        json.dump(self.OLD, open(self.tvd + "/pick.json", "w"))    # normal news may say "today"
        self.assertEqual(a.explainer_text_problems(self.tvd, ["Today it grew."], [], ""), [])

    def test_own_story(self):
        good = {"hook": "An AI planned a wedding at work.", "scores": [2, 2, 1, 1, 2], "url": "https://openai.com/r", "source_type": "first-party", "source_date": "2026-01-01",
                "one_source_why": "https://a.com/1 and https://b.com/2 only repeat the post."}
        picks, tasks = [dict(good, scores=[0, 2, 2, 2, 2]), good], []

        def run(c, ev, role, task, allowed, **k):
            if role == "tiktok-producer":
                self.ran.append(role)
                tasks.append(task)
                json.dump(picks.pop(0), open(self.tvd + "/pick.json", "w"))
                json.dump([{"fact": "x", "url": "https://openai.com/r", "quote": self.Q}] * 4, open(self.tvd + "/facts.json", "w"))
                return {"ok": True}
            return self.model(c, ev, role, task, allowed, **k)
        old = a.st_capture, a.st_shoot
        a.run_claude, a.st_capture = run, lambda *x: self.ran.append("capture")

        def shoot(*x):
            os.makedirs(self.tvd + "/assets/shots", exist_ok=True)
            open(self.tvd + "/assets/shots/1.png", "w").close()
            return "ok"
        a.st_shoot = shoot
        try:
            a.tiktok(self.c, {"payload": json.dumps({"due": D + " 08:10", "timer": "schedule:tiktok"})})
        finally:
            a.st_capture, a.st_shoot = old
        self.assertEqual(self.ran[:4], ["capture", "tiktok-producer", "tiktok-producer", "tiktok-writer"])
        self.assertIn("take another story", tasks[1])
        self.assertIn("one page", " ".join(a.pick_problems(self.trd, self.tvd, "") if json.dump(dict(good, one_source_why=""), open(self.tvd + "/pick.json", "w")) is None else []))
        self.assertIn("capture", a.done_stages(a.paths(D)[0]))
        self.assertEqual(self.one("select date from tiktok"), [(D,)])


class Study(TikTokBase):
    """Popular videos and the topic bank: the program checks what a role that read strangers' pages brings back."""
    LINK = "https://www.tiktok.com/@small.one/video/%d"

    def video(self, n, **k):
        return dict({"url": self.LINK % n, "account": "@small.one", "followers": 9000, "posted": "2025-12-30", "likes": 50000, "usual_likes": 1000, "usual_from": 4, "topic": "An AI ran a shop",
                     "frames": ["%d s: a robot stands behind a shop counter" % i for i in range(5)], "hook": "This AI lost money", "opening": "robot at a till",
                     "why_popular": "odd and concrete"}, **k)

    def result(self):
        return {"videos": [self.video(1), self.video(2, followers=None, usual_likes=None), self.video(3, likes=None)],
                "lesson": {"do": "Open on the shop robot", "because": "both did", "links": [self.LINK % 1, "https://evil.com"]},
                "topics": [{"idea": "What an AI agent does when nobody watches it", "why": "many ask", "days": 5}, {"idea": "Which stocks to buy with ChatGPT today"}, "x"]}

    def study(self, res, day="2026-01-01 07:15"):
        self.at(day)
        got = []

        def run(c, ev, role, task, allowed, **k):
            got.append((role, task, " ".join(allowed), k))
            if isinstance(res, Exception):
                raise res
            return res
        a.run_claude = run
        a.tiktok_study(self.c, [{"id": "schedule:s", "payload": "{}"}])
        return got

    def test_only_watched_videos_count(self):
        self.at("2026-01-01 07:15")
        for bad, why in ((dict(url="https://evil.com/video/1"), "address"), (dict(likes="50K"), "like"), (dict(likes=True), "like"), (dict(posted="soon"), "date"),
                         (dict(posted="2025-11-01"), "30 days"), (dict(frames=["0 s: a robot behind a counter"] * 6), "moments"), (dict(hook=""), "incomplete")):
            self.assertIn(why, a.study_problem(self.video(1, **bad), set()), bad)
        self.assertIsNone(a.study_problem(self.video(1), set()))
        self.assertEqual(a.study_problem(self.video(1), {self.LINK % 1}), "studied before")

    def test_study_is_checked_and_stored(self):
        got = self.study(self.result())
        self.assertTrue(got[0][3]["look"])
        self.assertNotIn("Edit(", got[0][2])
        text = a.popular()
        for want in ("2 videos watched", "about 50x its usual", "usual unknown", "Open on the shop robot"):
            self.assertIn(want, text)
        self.assertNotIn("evil", text)
        self.assertNotIn("video/3", text)
        self.assertEqual([t["idea"] for t in a.topics()[1]], ["What an AI agent does when nobody watches it"])
        self.assertEqual(self.study(self.result()), [])                         # once a day
        self.assertIn(self.LINK % 2, self.study(self.result(), "2026-01-02 07:15")[0][1])     # known videos are named, and don't count again
        self.assertIn("too little", self.one("select text from outbox")[-1][0])
        self.assertIn("2026-01-01", a.popular()[:40])
        self.at("2026-01-08 07:15")
        self.assertEqual((a.popular(), a.topics()[1]), ("", []))                # an old study and an expired idea are dropped

    def test_a_failed_study_never_stops_the_morning(self):
        self.study(RuntimeError("no Chrome"))
        self.assertIn("goes on without it", self.one("select text from outbox")[-1][0])
        self.assertEqual(self.study(self.result()), [])

    def test_operator_gets_the_study_and_the_bank(self):
        self.study(self.result())
        self.c.execute("insert into tiktok (date, caption, posted, video) values (?,?,?,?)", (D, "Hook", D + " 08:40", self.tvd))
        got = []

        def run(c, ev, role, task, allowed, **k):
            got.append((task, " ".join(allowed)))
            open(a.MEM + "/tiktok-trends.md", "w").write("# TikTok brief 2026-01-01\nB")
            return {"style_idea": "Try a cold open", "topics": [{"idea": "Why chatbots invent sources so often"}]}
        a.run_claude = run
        a.tiktok_operator(self.c, [{"id": "schedule:x", "payload": "{}"}])
        for want in ("Open on the shop robot", "#1 · What an AI agent", self.tvd + "/brief.json"):
            self.assertIn(want, got[0][0])
        self.assertNotIn("Edit(%s" % a.R(self.tvd), got[0][1])
        self.assertIn("your decision: Try a cold open", self.one("select text from outbox")[-1][0])
        self.assertIn("Try a cold open", a.read(a.LOG + "/tiktok-decisions.md"))
        self.assertTrue(os.path.exists(a.LOG + "/tiktok-briefs/2026-01-01.md"))
        self.assertEqual([t["id"] for t in a.topics()[1]], [1, 2])
        a.use_topic(1, "v")
        self.assertEqual([t["id"] for t in a.topics()[1]], [2])

    def test_the_lock_only_lets_it_look(self):
        lock = os.path.join(a.HERE, "look_only.py")
        self.assertIn(lock, json.dumps(a.LOOK_ONLY))
        for act, code in (("screenshot", 0), ("wait", 0), ("scroll", 0), ("left_click", 2), ("type", 2), ("key", 2), ("hover", 2), (None, 2)):
            p = REAL_RUN(["/usr/bin/python3", "-I", lock], input=json.dumps({"tool_input": {"action": act}}), capture_output=True, text=True)
            self.assertEqual(p.returncode, code, act)
        cmds = []
        a.subprocess.run = lambda cmd, **k: cmds.append(cmd) or type("P", (), {"returncode": 0, "stderr": "", "stdout": json.dumps({"result": "```json\n{\"a\": 1}\n```"})})
        for look in (True, False):
            REAL_CLAUDE(self.c, "e", "tiktok-study", "t", ["x"], chrome=True, look=look)
        self.assertIn("look_only.py", " ".join(cmds[0]))
        self.assertNotIn("look_only.py", " ".join(cmds[1]))


class Pace(Base):
    def test_voice_is_slowed(self):
        calls, old = [], a.sh

        def sh(args, **k):
            calls.append(args)
            if "build_vo.py" in args[2]:
                raise RuntimeError("stop")
        a.sh = sh
        try:
            self.assertRaises(RuntimeError, a.st_render, self.c, D + a.TT, self.rd, self.vd)
        finally:
            a.sh = old
        self.assertEqual((calls[0][-1], calls[1][-1]), (a.TT_PACE, ".voice-heygen-full-" + a.TT_PACE))


class Evening(TikTokBase):
    """The 20:30 check: silent unless a big story under 12 hours old passes the program's rule."""
    DAY = "2026-01-02"

    def setUp(self):
        super().setUp()
        self.at("2026-01-02 20:30")
        self.pm = self.DAY + a.PM
        self.crd = a.paths(self.pm)[0]
        self.erd, self.evd = a.paths(self.pm + a.TT)
        self.answer, self.old = self.story(), (a.st_capture, a.st_shoot)
        self.leads = [{"url": "https://openai.com/r", "published": self.iso("2026-01-02 15:00")}]
        a.run_claude = self.models

        def capture(c, date, rd, vd):
            self.ran.append("capture")
            os.makedirs(rd + "/ledger", exist_ok=True)
            json.dump(self.leads, open(rd + "/ledger/leads.json", "w"))

        def shoot(*x):
            os.makedirs(self.evd + "/assets/shots", exist_ok=True)
            open(self.evd + "/assets/shots/1.png", "w").close()
            return "ok"
        a.st_capture, a.st_shoot = capture, shoot

    def tearDown(self):
        a.st_capture, a.st_shoot = self.old
        super().tearDown()

    def iso(self, s):
        return dt.datetime.strptime(s, "%Y-%m-%d %H:%M").astimezone().isoformat()

    def story(self, **k):
        return dict({"title": "t", "url": "https://openai.com/r", "source_type": "first-party", "major_vendor": True, "finding": "15,000 messages",
                     "source_published": self.iso("2026-01-02 15:00"), "outlets": [], "covered": False}, **k)

    def models(self, c, ev, role, task, allowed, **k):
        if role == "tiktok-watch":
            self.ran.append(role)
            self.tools[role] = " ".join(allowed)
            return {"story": self.answer, "summary": "s"}
        if role == "tiktok-producer":
            self.ran.append(role)
            json.dump({"hook": "An AI planned a wedding at work.", "scores": [2, 2, 1, 1, 2], "url": "https://openai.com/r", "source_type": "first-party", "one_source_why": "https://a.com/1 and https://b.com/2 only repeat the post.",
                       "source_published": self.iso("2026-01-02 15:00")}, open(self.evd + "/pick.json", "w"))
            json.dump([{"fact": "x", "url": "https://openai.com/r", "quote": self.Q}] * 4, open(self.evd + "/facts.json", "w"))
            return {"ok": True}
        self.tvd = self.evd
        return self.model(c, ev, role, task, allowed, **k)

    def check(self, due="2026-01-02 20:30"):
        a.tiktok(self.c, {"payload": json.dumps({"pm": True, "due": due})})

    def test_big_story_makes_a_second_video(self):
        self.c.execute("insert into tiktok (date, caption, posted, video) values (?,?,?,?)", (self.DAY, "Morning", self.DAY + " 08:40", self.vd))
        self.check()
        self.assertEqual(self.ran, ["capture", "tiktok-watch", "tiktok-producer", "tiktok-writer", "tiktok-reviewer", "voice", "render",
                                    "tiktok-reviewer", "tiktok-publisher"])
        self.assertEqual(self.one("select date from tiktok order by posted"), [(self.DAY,), (self.pm,)])
        self.assertIn("evening · source age at posting: 6 h", a.read(a.LOG + "/tiktok.md"))
        self.assertNotIn("Edit(", self.tools["tiktok-watch"])
        self.check()
        self.assertEqual(len(self.ran), 9)

    def test_nothing_big_is_silent_and_not_repeated(self):
        self.answer = None
        self.check()
        self.check()
        self.assertEqual(self.ran, ["capture", "tiktok-watch"])
        self.assertEqual(self.one("select text from outbox"), [])
        self.assertIn("no video", a.read(a.LOG + "/tiktok-evening.md"))

    def test_old_leads_start_no_model(self):
        self.leads = [{"url": "https://openai.com/r", "published": self.iso("2026-01-02 08:00")}, {"url": "https://x.com/1", "published": None}]
        self.check()
        self.assertEqual(self.ran, ["capture"])

    def test_skipped_when_late_paused_or_full(self):
        self.at("2026-01-02 22:05")
        self.check()
        self.at("2026-01-03 09:00")
        self.check()
        self.at("2026-01-02 20:30")
        open(a.PAUSED, "w").close()
        self.check()
        os.remove(a.PAUSED)
        for d in ("a", "b"):
            self.c.execute("insert into tiktok (date, caption, posted, video) values (?,?,?,?)", (d, "x", self.DAY + " 09:00", self.vd))
        self.check()
        self.assertEqual(self.ran, [])

    def test_the_rule(self):
        three = ["https://a.com/1", "https://b.com/1", "https://c.com/1"]
        self.assertEqual(a.big_problem(self.c, self.story()), "")
        self.assertEqual(a.big_problem(self.c, self.story(major_vendor=False, outlets=three)), "")
        for bad in (dict(source_published="2026-01-02T15:00"), dict(source_published=self.iso("2026-01-02 08:00")), dict(finding=""),
                    dict(major_vendor=False, outlets=three[:2] + ["https://a.com/2"]), dict(covered=True), dict(url="http://x.com")):
            self.assertNotEqual(a.big_problem(self.c, self.story(**bad)), "", bad)

    def test_morning_freshness(self):
        self.at("2026-01-02 08:10")
        ok = lambda **p: a.freshness_problem(p) == ""
        self.assertTrue(ok(source_date="2026-01-01"))
        self.assertTrue(ok(source_published=self.iso("2026-01-01 09:00")))
        self.assertFalse(ok(source_published=self.iso("2026-01-01 07:00"), source_date="2026-01-01"))
        self.assertFalse(ok(source_date="2025-12-31"))
        self.assertFalse(ok())
        self.assertTrue(ok(source_date="2025-12-31", older_why="The report's table of failures is in no outlet."))


class Phone(TikTokBase):
    """Answers from Telegram: the agent's own bot, Michael's account only."""
    ME = "42"

    def setUp(self):
        super().setUp()
        self.keep = a.tg, a.api, a.telegram_send, a.held_video, a.online, a.wake
        a.wake = lambda: self.woken.append(1)
        self.woken, self.sent, self.calls, self.updates, self.n = [], [], [], [], 0
        a.tg = lambda: ("1:main", self.ME)
        a.online = lambda: True
        a.held_video = lambda *x: None
        a.api = self.fake_api
        a.telegram_send = self.fake_send
        self.connect()

    def tearDown(self):
        a.tg, a.api, a.telegram_send, a.held_video, a.online, a.wake = self.keep
        super().tearDown()

    def connect(self):
        json.dump({"token": "2:own"}, open(a.PRIVATE + "/telegram.json", "w"))

    def fake_api(self, token, method, **f):
        self.calls.append((token, method, f))
        return [u for u in self.updates if u["update_id"] >= f["offset"]] if method == "getUpdates" else {}

    def fake_send(self, text, file=None, token=None, buttons=None):
        self.sent.append((token, text, buttons))
        return 100 + len(self.sent)

    def tap(self, data, who=ME, chat=ME):
        self.n += 1
        self.updates.append({"update_id": self.n, "callback_query": {"id": "q", "from": {"id": int(who)}, "data": data,
                                                                    "message": {"message_id": 101, "chat": {"id": int(chat)}}}})
        a.listen_once(self.c)

    def say(self, text, who=ME, **k):
        self.n += 1
        self.updates.append({"update_id": self.n, "message": dict({"message_id": 900, "from": {"id": int(who)}, "chat": {"id": int(who)}, "text": text}, **k)})
        a.listen_once(self.c)

    def reply(self, text):
        """A reply to the message of the newest hold."""
        self.say(text, reply_to_message={"message_id": self.one("select message_id from outbox where tid is not null order by id")[0][0]})

    def change(self, text):
        self.reply(text)
        self.assertTrue(self.held())                   # typing alone changes nothing
        self.tap("use:%d" % self.one("select max(id) from outbox")[0][0])

    def hold(self, verdict="block"):
        self.verdicts = [verdict]
        self.go()
        a.dispatch(self.c)
        return self.one("select id from outbox where tid is not null order by id desc limit 1")[0][0]

    def last(self):
        return self.one("select text from outbox order by id desc limit 1")[0][0]

    def held(self):
        return "held" in a.done_stages(self.trd)

    def events(self):
        return self.one("select id, payload from inbox")

    def test_hold_comes_with_buttons(self):
        n = self.hold()
        token, text, buttons = self.sent[0]
        self.assertEqual((token, [b[0] for b in buttons]), ("2:own", ["approve:%d" % n, "skip:%d" % n]))
        self.assertIn("reply to this message with the change", text)
        self.assertNotIn("Video folder", text)

    def test_without_the_bot_all_is_as_before(self):
        os.remove(a.PRIVATE + "/telegram.json")
        self.hold()
        self.assertEqual((self.sent[0][0], self.sent[0][2]), (None, None))
        self.assertIn("approve %s-tiktok" % D, self.sent[0][1])
        self.assertEqual(self.calls, [])

    def test_a_refused_bot_falls_back(self):
        def send(text, file=None, token=None, buttons=None):
            if token:
                raise urllib.error.HTTPError("u", 401, "no", {}, None)
            return self.fake_send(text, file, token, buttons)
        a.telegram_send = send
        self.hold()
        self.assertIn("approve %s-tiktok" % D, self.sent[0][1])
        self.assertEqual(self.one("select status, message_id from outbox"), [("sent", None)])

    def test_approve_posts_and_counts_once(self):
        n = self.hold()
        self.tap("approve:%d" % n)
        self.assertIn("Approved", self.last())
        self.tap("skip:%d" % n)                        # a second tap is too late
        self.assertIn("already answered", self.last())
        self.assertEqual((len(self.events()), len(self.woken) > 0), (1, True))
        a.work(self.c)
        self.assertEqual(self.ran[-1], "tiktok-publisher")

    def test_skip_stays_skipped(self):
        self.tap("skip:%d" % self.hold())
        self.assertIn("Skipped", self.last())
        before = list(self.ran)
        self.go(timer="x")
        self.assertEqual((self.ran, self.events(), self.held()), (before, [], False))

    def test_only_michael_counts(self):
        n = self.hold()
        rows = len(self.one("select id from outbox"))
        self.tap("approve:%d" % n, who="7")
        self.tap("approve:%d" % n, chat="-5")          # his own tap, but in a group
        self.say("approve", who="7")
        self.assertTrue(self.held())
        self.assertEqual((self.events(), len(self.one("select id from outbox"))), ([], rows))

    def test_typed_change_is_done_and_reviewed_again(self):
        self.hold()
        tasks, model = [], a.run_claude
        a.run_claude = lambda c, ev, role, task, allowed, **k: tasks.append((role, task)) or model(c, ev, role, task, allowed, **k)
        self.ran.clear()
        self.change("Make the first line shorter")
        self.assertEqual(json.loads(self.events()[0][1]), {"date": D})             # no force: night and pause still count
        a.work(self.c)
        self.assertEqual(self.ran, ["tiktok-writer", "tiktok-reviewer", "voice", "render", "tiktok-reviewer", "tiktok-publisher"])
        for role, task in tasks[:2]:
            self.assertIn("Make the first line shorter", task, role)
        self.assertIn("FIX MODE", tasks[0][1])

    def test_a_change_can_be_held_again(self):
        first = self.hold()
        self.change("Shorter")
        self.verdicts = ["block"]
        a.work(self.c)
        a.dispatch(self.c)
        self.tap("approve:%d" % first)                 # the old message no longer counts
        self.assertIn("already answered", self.last())
        self.assertTrue(self.held())

    def test_typed_text_is_asked_about_first(self):
        hold = self.hold()
        self.reply("why is there no action when I click approve?")
        n = self.one("select max(id) from outbox")[0][0]
        self.assertEqual([b[0] for b in self.sent[-1][2]], ["use:%d" % n, "drop:%d" % n])
        self.tap("drop:%d" % n)
        self.assertIn("still on hold", self.last())
        self.tap("use:%d" % n)
        self.assertIn("no longer waiting", self.last())
        self.assertEqual((self.held(), self.events()), (True, []))
        self.reply("Shorter")
        old = self.one("select max(id) from outbox")[0][0]
        self.say("Longer", reply_to_message={"message_id": self.one("select message_id from outbox where id=%d" % old)[0][0]})
        self.tap("use:%d" % old)                       # only the newest text waits
        self.assertEqual(self.events(), [])
        self.tap("approve:%d" % hold)                  # the hold's own buttons still work
        self.assertEqual(len(self.events()), 1)

    def test_two_senders_never_send_twice(self):
        a.notify(self.c, "once")
        real, other = self.fake_send, a.db()
        t = threading.Thread(target=lambda: a.dispatch(a.db()))
        def slow(*x, **k):
            if not t.ident:
                t.start()
                t.join(0.3)
            return real(*x, **k)
        a.telegram_send = slow
        a.dispatch(other)
        t.join()
        other.close()
        self.assertEqual(len(self.sent), 1)

    def test_words_and_unclear_messages(self):
        self.say("Shorter")
        self.say("Skip")                               # a button word is never a note
        self.assertIn("No video is on hold", self.last())
        self.assertEqual(len(self.one("select id from operator_notes")), 1)
        self.hold()
        for text, k in (("/start", {}), ("", {}), ("Do this", {"forward_origin": {"type": "user"}}), ("Shorter", {"reply_to_message": {"message_id": 5}})):
            self.say(text, **k)
            self.assertTrue(self.held(), text)
        self.say("Approve", reply_to_message={"message_id": self.one("select message_id from outbox where tid is not null")[0][0]})
        self.assertFalse(self.held())

    def test_two_holds_need_a_reply(self):
        self.hold()
        rd, _ = a.paths("2026-01-02" + a.TT)
        n = a.notify(self.c, "x", None, "2026-01-02" + a.TT)
        a.mark(rd, "held", {"at": "review1", "why": "x", "ask": n})
        a.dispatch(self.c)
        self.say("skip")
        self.assertIn("2 videos", self.last())
        self.say("skip", reply_to_message={"message_id": 102})
        self.assertIn("skipped", a.done_stages(rd))
        self.assertTrue(self.held())

    def test_no_story_offers_another_try(self):
        n = a.notify(self.c, "x", None, D + a.TT)
        a.mark(self.trd, "held", {"at": "pick", "why": "x", "ask": n})
        a.dispatch(self.c)
        self.assertEqual(self.sent[0][2][0][0], "retry:%d" % n)
        self.reply("Shorter")
        self.assertIn("no draft", self.last())
        self.tap("approve:%d" % n)
        self.tap("retry:%d" % n)                       # that day is over
        self.assertEqual(self.events(), [])
        self.at(D + " 12:00")
        self.tap("retry:%d" % n)
        self.assertEqual(len(self.events()), 1)

    def test_offline_and_odd_updates_do_not_stop_the_tick(self):
        n = self.hold()
        def down(*x, **k):
            raise OSError("offline")
        a.api = down
        self.assertRaises(OSError, a.listen_once, self.c)   # listen() waits and asks again
        a.api = self.fake_api
        self.n += 1
        self.updates.append({"update_id": self.n, "callback_query": {"from": {"id": 42}, "message": {"chat": {"id": 42}}, "data": "skip:%d" % n}})
        self.tap("approve:%d" % n)
        self.assertEqual(a.read(a.STATE + "/telegram-offset"), str(self.n + 1))
        a.api = lambda token, method, **f: (_ for _ in ()).throw(OSError("late")) if method != "getUpdates" else self.updates[-1:]
        a.listen_once(self.c)                          # the button's own answer comes too late: still fine

    def operator(self, answers):
        """One operator run with a fake model; returns its task."""
        got = []
        def model(c, ev, role, task, allowed, **k):
            got.append(task)
            open(a.MEM + "/tiktok-trends.md", "w").write("# TikTok brief %s\nx" % a.fmt(a.now())[:10])
            return {"message": "m", "summary": "s", "answers": answers, "for_michael": ["check the login"]}
        keep, a.run_claude = a.run_claude, model
        try:
            a.tiktok_operator(self.c, [{"id": "manual:x", "payload": "{}"}])
        finally:
            a.run_claude = keep
        return got[0]

    def chat(self, answers):
        """The listener's chat with a fake model; returns the calls it got."""
        got = []
        keep, a.run_claude = a.run_claude, lambda c, ev, role, task, allowed, **k: got.append((role, task, allowed)) or {"answers": answers(), "summary": "s"}
        try:
            a.chat_loop()
        finally:
            a.run_claude = keep
        return got

    def open_notes(self):
        return [r[0] for r in self.one("select id from operator_notes where answer is null order by id")]

    def test_a_message_is_answered_now_and_the_operator_acts_on_it(self):
        a.notify(self.c, "Six videos we never made")
        a.dispatch(self.c)
        self.say("Those are mine", reply_to_message={"message_id": 101})
        self.assertEqual(self.events(), [])            # nothing for the worker: it may be busy for an hour
        got = self.chat(lambda: [{"id": n, "answer": "Line one\nLine two"} for n in self.open_notes()] + [{"id": 99, "answer": "x"}, "odd"])
        self.assertEqual([g[0] for g in got], ["tiktok-chat"])
        self.assertTrue("Six videos we never made" in got[0][1] and "Those are mine" in got[0][1])
        self.assertFalse([x for x in got[0][2] if x.startswith(("Edit", "Write", "Bash", "Web")) or "computer" in x])   # it can only read
        self.assertEqual(self.sent[-1][:2], ("2:own", "Line one\nLine two"))
        self.assertIn("sendChatAction", [m for _, m, _ in self.calls])
        self.say("More about robots")
        self.say("And drones")
        got = self.chat(lambda: [{"id": n, "answer": "Yes."} for n in self.open_notes()])
        self.assertEqual(len(got), 1)                  # two messages, one run, and it knows the talk before
        self.assertIn("Line one Line two", got[0][1])
        self.assertIn("“And drones”", self.sent[-1][1])
        self.assertEqual(self.chat(lambda: []), [])
        task = self.operator([])                       # the operator gets them once as new, then as background
        self.assertIn("reply to this message", self.last())
        self.assertIn("already answered by tiktok-chat", task)
        self.assertNotIn("NOT ANSWERED YET", task)
        fresh, old = self.operator(None).split("from before your last run")
        self.assertTrue("Those are mine" not in fresh and "Those are mine" in old)

    def test_a_message_without_an_answer_goes_to_the_operator(self):
        self.say("More about robots")
        got = self.chat(lambda: [{"id": 1, "answer": " "}])
        self.assertEqual(len(got), a.MAX_ATTEMPTS)     # no endless tries
        self.assertIn("couldn't answer", self.last())
        self.assertEqual(self.chat(lambda: []), [])
        self.assertIn("NOT ANSWERED YET", self.operator([]))
        self.assertIn("NOT ANSWERED YET", self.operator([{"id": 1, "answer": "Yes."}]))
        self.assertEqual(self.open_notes(), [])

    def test_offline_costs_no_try(self):
        self.say("hello")
        a.online = lambda: False
        self.assertEqual(len(self.chat(lambda: [])), 1)
        self.assertEqual(self.one("select tries from operator_notes"), [(0,)])

    def test_what_he_types_during_an_answer_is_next_and_one_chat_runs(self):
        self.say("one")
        def answers():
            n = self.open_notes()
            if len(self.one("select id from operator_notes")) == 1:
                self.say("two")
                a.chat_loop()                          # a second start does nothing
            return [{"id": n[0], "answer": "ok"}]
        self.assertEqual(len(self.chat(answers)), 2)
        self.assertEqual(self.open_notes(), [])

    def test_typed_text_is_talk_even_with_a_video_on_hold(self):
        self.hold()
        self.say("can you receive my message from here?")
        self.assertTrue(self.held())
        self.assertNotIn("typed", a.done_stages(self.trd)["held"])
        got = self.chat(lambda: [{"id": self.open_notes()[0], "answer": "Yes."}])
        self.assertIn("- %s: " % D, got[0][1])         # it knows what is on hold
        self.say("Skip")                               # a button word still answers the hold
        self.assertFalse(self.held())

    def test_a_table_left_from_an_older_version_is_no_problem(self):
        self.c.executescript("DROP TABLE IF EXISTS notes; CREATE TABLE notes (date TEXT PRIMARY KEY, title TEXT, slot TEXT, video TEXT, status TEXT);")
        self.c.commit()
        a.db().close()
        self.say("Those are mine")
        self.assertEqual(len(self.open_notes()), 1)

    def test_a_note_never_touches_a_hold(self):
        a.notify(self.c, "report")
        a.dispatch(self.c)
        self.hold()
        self.say("skip", reply_to_message={"message_id": 101})     # a reply to the report, not to the hold
        self.assertTrue(self.held())
        self.assertEqual(self.one("select text, about from operator_notes"), [("skip", "report")])
        self.say("Those are mine", who="7")
        self.say("Do this", forward_origin={"type": "user"}, reply_to_message={"message_id": 101})
        self.assertEqual(len(self.one("select id from operator_notes")), 1)

    def test_an_old_database_gets_the_new_columns(self):
        self.c.executescript("DROP TABLE outbox; CREATE TABLE outbox (id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT, file TEXT, "
                             "status TEXT DEFAULT 'pending', created TEXT, sent TEXT, error TEXT); INSERT INTO outbox (text) VALUES ('old');")
        c = a.db()
        self.assertEqual([tuple(r) for r in c.execute("select text, tid, message_id from outbox")], [("old", None, None)])
        c.close()


POST = "# Caption\nHook. AI clone of my voice.\n\n#AI #a #b\n"
YT = "\n# YouTube\nOpenAI agents had a wedding\n\nTwo agents did it.\nVoice: AI clone of my voice.\n\n#Shorts #AI\n"
XT = "\n# X\nTwo agents had a wedding, says OpenAI. Voice: AI clone. #AI\n"


def chosen(**k):
    """The first settings with changes on top."""
    base = json.loads(json.dumps(a.settings.FIRST))
    for key, v in k.items():
        base[key] = dict(base.get(key, {}), **v) if isinstance(v, dict) else v
    return base


class Settings(Base):
    def use(self, **k):
        a.settings.save(a.CFG_FILE, chosen(**k))
        self.assertEqual(a.load_settings(), [])

    def test_no_file_is_the_agent_as_it_was(self):
        self.assertEqual(a.load_settings(), [])
        self.assertEqual((a.owner(), a.on(), a.CFG["comments"], a.CFG["notify"], a.CFG["topic"]), ("Michael", ["tiktok"], "auto", "telegram", "ai-tech"))
        self.assertEqual(self.one("select id, daily_at from timers order by daily_at"), [
            ("schedule:tiktok-study", "07:15"), ("schedule:tiktok-operator", "07:40"), ("schedule:tiktok-scout", "08:05"), ("schedule:tiktok", "08:10"),
            ("schedule:tiktok-evening", "20:30")])
        self.assertEqual(a.show(), "TikTok")

    def test_mistakes_are_named(self):
        for change, want in ((dict(platforms={"tiktok": "yes"}), "platforms.tiktok"), (dict(platforms={"tiktok": "off"}), "nowhere to post"),
                             (dict(platforms={"insta": "auto"}), "insta"), (dict(notify="sms"), "notify"), (dict(notify=["log"]), "notify"), (dict(topic="cooking"), "topics/cooking"),
                             (dict(topic="../x"), "small letters"), (dict(topic=3), "small letters"), (dict(times={"video": "8:10"}), "times.video"), (dict(times={"video": "07:00"}), "before video"),
                             (dict(times={"evening_check": "22:30"}), "22:00"), (dict(extras={"study": "no"}), "extras.study"), (dict(owner={"name": " "}), "owner.name"),
                             (dict(owner={"name": "{{x}}"}), "owner.name"), (dict(colour="red"), "colour")):
            self.assertIn(want, " ".join(a.settings.problems(chosen(**change))), change)
        self.assertEqual(a.settings.problems([]), ["the file must hold one {...} object"])
        self.assertIn("must be an object", a.settings.problems({"owner": "Ann"})[0])
        self.assertEqual(a.settings.problems(chosen()), [])

    def test_a_broken_file_keeps_the_last_good_settings(self):
        self.use(owner={"name": "Ann"})
        for text in ('{"owner": ', '{"owner": {"name": ""}}'):
            open(a.CFG_FILE, "w").write(text)
            bad = a.load_settings()
            self.assertTrue(bad)
            self.assertEqual(a.owner(), "Ann")
            a.tell_bad_settings(self.c, bad)
            a.tell_bad_settings(self.c, bad)           # told once
        self.assertEqual(len(self.one("select id from outbox")), 2)
        os.remove(a.STATE + "/settings-good.json")
        self.assertRaises(SystemExit, a.load_settings)

    def test_timers_follow_the_settings(self):
        rows = lambda: dict(self.one("select id, status from timers where daily_at is not null"))
        self.c.execute("update timers set due='2026-01-05 08:10' where id='schedule:tiktok'")
        self.c.commit()
        self.use(extras={"study": False, "evening_check": False}, times={"operator": "07:50"})
        a.db().close()
        self.assertEqual([k for k, v in rows().items() if v == "off"], ["schedule:tiktok-evening", "schedule:tiktok-study"])
        self.assertEqual(self.one("select due from timers where id in ('schedule:tiktok','schedule:tiktok-operator') order by id"),
                         [("2026-01-05 08:10",), ("2026-01-03 07:50",)])       # an unchanged timer isn't touched
        self.at("2026-02-01 12:00")
        self.use()
        a.db(sync=False).close()                       # the listener's chat changes nothing
        self.assertEqual(rows()["schedule:tiktok-study"], "off")
        a.db().close()
        self.assertEqual(self.one("select due, status from timers where id='schedule:tiktok-study'"), [("2026-02-02 07:15", "active")])   # no catching up
        self.use(platforms={"tiktok": "off", "x": "ask"})
        a.db().close()
        self.assertEqual([k for k, v in rows().items() if v == "active"], ["schedule:tiktok", "schedule:tiktok-evening"])

    def test_without_tiktok_its_jobs_start_no_model(self):
        self.use(platforms={"tiktok": "off", "x": "ask"})
        a.run_claude = lambda *x, **k: self.fail("no model")
        for i, kind in enumerate(a.KINDS[1:]):
            a.add_event(self.c, str(i), kind, {})
        online, a.online = a.online, lambda: True
        try:
            a.work(self.c)
        finally:
            a.online = online
        self.assertEqual(self.one("select distinct status from inbox"), [("done",)])

    def test_setup_asks_and_checks(self):
        with contextlib.redirect_stdout(io.StringIO()):
            old = a.settings.ask(chosen(), say=lambda q: "")   # Enter everywhere changes nothing
        self.assertEqual(a.settings.merged(old), a.settings.merged(chosen()))
        said = iter(["", "Ann", "maybe", "off", "ask", "", "slack", "cooking", "space-science", "no", "8", "09:00"])
        asked = []
        out, new = io.StringIO(), None
        with contextlib.redirect_stdout(out):
            new = a.settings.merged(a.settings.ask(None, say=lambda q: asked.append(q) or next(said)))
        self.assertEqual((new["owner"]["name"], new["platforms"], new["notify"], new["topic"], new["times"]["video"], new["extras"]["evening_check"]),
                         ("Ann", {"tiktok": "off", "youtube": "ask", "x": "off"}, "slack", "space-science", "09:00", False))
        self.assertFalse([q for q in asked if "comments" in q])       # they need TikTok
        self.assertIn("Type one of", out.getvalue())
        self.assertIn("Ann", a.settings.describe(new))


class Prompts(Base):
    def test_every_role_file_is_filled(self):
        a.MEM = os.path.join(a.HERE, "memory")
        roles = [f[:-3] for f in os.listdir(a.MEM) if re.match(r"(tiktok|youtube|x)-", f)]
        for topic in a.packs.names():
            a.CFG = a.settings.merged(chosen(owner={"name": "Ann", "brand": "", "window": ""}, topic=topic, notify="slack"))
            for role in roles:
                p = a.prompt_for(role, "t")
                self.assertNotRegex(p, r"\{\{\w+\}\}|Michael", role)
                self.assertIn("Never** delete", p)     # the hard limits are always there
                self.assertIn("AI label", p)
        self.assertIn("UFO", a.prompt_for("tiktok-producer", "t"))

    def test_every_platform_has_its_role(self):
        for p in a.platforms.ALL:
            self.assertTrue(os.path.exists(os.path.join(a.HERE, "memory", p + "-publisher.md")), p)

    def test_owner_notes_reach_every_role(self):
        self.assertNotIn("owner-notes", a.prompt_for("tiktok-chat", "t"))
        open(a.MEM + "/owner-notes.md", "w").write("My own posts are maps.")
        self.assertIn("My own posts are maps.", a.prompt_for("tiktok-chat", "t"))

    def test_ideas_stay_with_their_topic(self):
        a.add_topics([{"idea": "What task length means for agents"}], "s")
        a.CFG = a.settings.merged(chosen(topic="space-science"))
        self.assertEqual(a.topics()[1], [])
        a.add_topics([{"idea": "Why the Moon moves away from us"}], "s")
        self.assertEqual([t["id"] for t in a.topics()[1]], [2])


class ManyPlatforms(TikTokBase):
    def setUp(self):
        super().setUp()
        self.online, a.online = a.online, lambda: True
        self.broken = set()

    def tearDown(self):
        a.online = self.online
        super().tearDown()

    def use(self, **k):
        a.CFG = a.settings.merged(chosen(platforms=k))

    def write(self, **k):
        super().write(**k)
        open(self.tvd + "/post.md", "w").write(POST + YT + XT)

    def model(self, c, ev, role, task, allowed, **k):
        self.last_task = task
        if role in self.broken:
            self.ran.append(role + "!")
            return {"published": False, "reason": "login"}
        res = super().model(c, ev, role, task, allowed, **k)
        return dict(res, url={"youtube-publisher": "https://www.youtube.com/shorts/abcdefghijk", "x-publisher": "https://evil.example/1"}.get(role))

    def posts(self):
        return [r[-10:] if r.endswith("!") else r for r in self.ran if "publisher" in r]

    def test_the_same_video_goes_everywhere_once(self):
        self.use(youtube="auto", x="auto")
        self.go()
        self.go()
        self.assertEqual(self.posts(), ["tiktok-publisher", "youtube-publisher", "x-publisher"])
        self.assertEqual(self.one("select platform, link from posts"), [("youtube", "https://www.youtube.com/shorts/abcdefghijk"), ("x", None)])
        self.assertEqual(self.one("select count(*) from tiktok"), [(1,)])
        self.assertEqual(a.read(a.LOG + "/tiktok.md").count("## "), 1)
        self.assertEqual(self.one("select count(*) from timers where kind='tiktok-stats'"), [(2,)])
        self.assertIn("Two agents had a wedding", self.last_task)
        self.assertNotIn("# YouTube", self.last_task)

    def test_one_that_fails_is_tried_again_alone(self):
        self.use(youtube="auto", x="auto")
        self.broken = {"youtube-publisher"}
        with self.assertRaises(RuntimeError) as e:
            self.go()
        self.assertIn("YouTube Shorts", str(e.exception))
        self.assertEqual(len(self.one("select 1 from outbox where text like '✅%'")), 2)
        self.broken, self.ran = set(), []
        self.go()
        self.assertEqual(self.ran, ["youtube-publisher"])
        self.assertIn("publish", a.done_stages(self.trd))

    def test_ask_waits_for_the_ok(self):
        self.use(x="ask")
        self.go()
        self.assertEqual(self.posts(), ["tiktok-publisher"])
        self.assertIn("ready for X.", self.one("select text from outbox order by id desc")[0][0])
        a.approve(self.c, D)
        a.work(self.c)
        self.assertEqual(self.posts(), ["tiktok-publisher", "x-publisher"])

    def test_the_first_video_on_a_platform_always_asks(self):
        a.first_post = REAL_FIRST
        self.use(youtube="auto")
        self.c.execute("insert into tiktok (date, caption, posted) values ('2025-12-31', 'x', '2025-12-31 09:00')")
        self.c.commit()
        self.go()
        self.assertEqual(self.posts(), ["tiktok-publisher"])
        self.assertIn("its first video", self.one("select text from outbox order by id desc")[0][0])
        a.approve(self.c, D)
        a.work(self.c)
        self.assertEqual(self.posts()[-1], "youtube-publisher")
        self.assertFalse(a.first_post(self.c, "youtube"))

    def test_a_preview_ok_is_not_an_ok_to_post(self):
        self.use(tiktok="ask")
        self.verdicts = ["block"]
        self.go()
        a.approve(self.c, D)                           # accepts the preview, before the video exists
        a.work(self.c)
        self.assertEqual((self.posts(), a.done_stages(self.trd)["held"]["at"]), ([], "publish"))
        self.assertIn("⏭ Skipped: %s will not be posted." % D, a.answer(self.c, a.done_stages(self.trd)["held"]["ask"], "skip"))

    def test_skip_says_what_is_left_out(self):
        self.use(youtube="ask")
        self.go()
        self.assertIn("not be posted on YouTube Shorts.", a.answer(self.c, a.done_stages(self.trd)["held"]["ask"], "skip"))

    def test_without_tiktok(self):
        self.use(tiktok="off", x="auto")
        self.go()
        self.assertEqual(self.posts(), ["x-publisher"])
        self.assertEqual(self.one("select count(*) from timers where kind='tiktok-comments'"), [(0,)])
        self.assertEqual(a.read(a.LOG + "/tiktok.md").count("## "), 1)
        self.assertEqual(a.show(), "X")

    def test_text_checks(self):
        P = a.platforms.problems
        self.assertEqual(P(POST + YT + XT, ["tiktok", "youtube", "x"], a.OPINION_EN), [])
        self.assertEqual(P(POST, ["tiktok"], a.OPINION_EN), [])
        for post, want in ((POST, "needs a '# YouTube'"), (POST + YT.replace("#Shorts ", ""), "#Shorts"), (POST + YT.replace("OpenAI agents had", "x" * 90), "title"),
                           (POST + YT.replace("AI clone", "me"), "AI clone"), (POST + YT.replace("Two agents", "I think two"), "opinion"), (POST + YT.replace("did it", "https://a.b"), "links")):
            self.assertIn(want, " ".join(P(post, ["youtube"], a.OPINION_EN)))
        self.assertIn("characters", " ".join(P(POST + XT + "x" * 250, ["x"], a.OPINION_EN)))
        self.assertEqual(a.platforms.caption(POST + YT + XT), a.platforms.caption(POST))
        self.assertEqual(a.platforms.section(POST + XT + YT, "x"), a.platforms.section(POST + YT + XT, "x"))
        self.use()
        self.assertEqual(a.platforms.writer_task(a.on()), "")        # TikTok only: the writer's task is the old one

    def test_only_publishers_upload(self):
        seen = {}
        def run(cmd, **k):
            seen["denied"] = cmd[cmd.index("--disallowedTools") + 1]
            return type("P", (), {"stdout": json.dumps({"result": "```json\n{}\n```"}), "stderr": "", "returncode": 0})
        a.subprocess.run = run
        a.run_claude = REAL_CLAUDE
        for role, may in (("x-publisher", True), ("youtube-publisher", True), ("tiktok-writer", False), ("tiktok-chat", False)):
            a.run_claude(self.c, "e", role, "t", [])
            self.assertEqual("file_upload" not in seen["denied"], may, role)
            self.assertIn("Bash", seen["denied"])


class AskReplies(Replies):
    def setUp(self):
        super().setUp()
        a.CFG = a.settings.merged(chosen(comments="ask"))

    def test_nothing_goes_out_before_the_yes(self):
        self.models([self.draft(), self.draft(name="bob")], self.all_ok)
        self.go()
        self.go()                                      # asked once
        self.assertEqual([u[0] for u in self.used], ["tiktok-community"] * 2)
        self.assertEqual(self.one("select count(*) from outbox where tid='comments'"), [(1,)])
        n = self.one("select id from outbox")[0][0]
        self.assertIn("2 answers", a.answer_replies(self.c, True, n))
        self.assertIn("No answers", a.answer_replies(self.c, False, n))
        self.used.clear()
        a.tiktok_comments(self.c, self.c.execute("select * from inbox").fetchall())
        self.assertEqual([u[0] for u in self.used], ["tiktok-replier"])
        self.assertEqual(self.one("select distinct status from replies"), [("posted",)])

    def test_no_means_no(self):
        self.models([self.draft()], lambda t: self.fail("posted"))
        self.go()
        a.answer_replies(self.c, False)
        self.go()
        self.assertEqual(self.one("select status from replies"), [("declined",)])

    def test_off_reads_nothing(self):
        a.CFG = a.settings.merged(chosen(comments="off"))
        a.run_claude = lambda *x, **k: self.fail("off")
        self.go()

    # the posting tests of Replies are about "auto"
    test_reader_cannot_act_and_poster_cannot_script = test_poster_crash_is_not_retried = test_pause_and_night_stop_posting = None


class Channels(Base):
    SLACK = "https://hooks.slack.com/services/T000/B000/" + "x" * 24
    DISCORD = "https://discord.com/api/webhooks/123/" + "y" * 40

    def setUp(self):
        super().setUp()
        self.got = []
        def urlopen(req, timeout=0):
            self.got.append(req)
            return io.BytesIO(b"ok")
        a.urllib.request.urlopen = urlopen

    def use(self, name, hook=None):
        a.CFG = a.settings.merged(chosen(notify=name))
        if hook:
            a.save_private(name, {"hook": hook})

    def test_slack_and_discord(self):
        open(self.vd + "/v.mp4", "wb").write(b"MP4DATA")
        for name, hook in (("slack", self.SLACK), ("discord", self.DISCORD)):
            self.use(name, hook)
            self.assertEqual(oct(os.stat(a.PRIVATE + "/%s.json" % name).st_mode)[-3:], "600")
            a.notify(self.c, "<!channel> @everyone hi", self.vd + "/v.mp4")
            a.dispatch(self.c)
            self.assertEqual(self.got[-1].full_url, hook)
        slack, discord = (r.data.decode() for r in self.got)
        self.assertNotIn("<!channel>", slack)
        self.assertIn("v.mp4", slack)
        self.assertIn('"allowed_mentions": {"parse": []}', discord)
        self.assertIn("MP4DATA", discord)
        self.assertEqual(self.one("select distinct status from outbox"), [("sent",)])

    def test_the_address_never_leaks_and_the_message_waits(self):
        self.use("discord", self.DISCORD)
        def no(req, timeout=0):
            raise urllib.error.HTTPError(self.DISCORD, 404, self.DISCORD, {}, None)
        a.urllib.request.urlopen = no
        a.notify(self.c, "x")
        a.dispatch(self.c)
        self.assertEqual(self.one("select status, error from outbox"), [("pending", "HTTP 404")])

    def test_not_connected(self):
        self.use("slack")
        self.assertIn("connect slack", a.connected())
        a.notify(self.c, "x")
        a.dispatch(self.c)
        self.assertIn("connect slack", self.one("select error from outbox")[0][0])
        for bad in ("https://evil.example/services/" + "x" * 30, self.SLACK + "\n", "http://hooks.slack.com/services/" + "x" * 30):
            a.save_private("slack", {"hook": bad})
            a.dispatch(self.c)
        self.assertEqual(self.got, [])

    def test_log(self):
        self.use("log")
        a.notify(self.c, "hello")
        a.dispatch(self.c)
        self.assertIn("hello", a.read(a.LOG + "/messages.md"))
        self.assertEqual((a.connected(), a.reply_bot()), ("", None))

    def test_a_hold_says_how_to_answer_without_buttons(self):
        self.use("log")
        self.assertIn('approve %s or python3 -I' % D, a.cli_hint("publish", D + a.TT, self.vd))
        self.assertNotIn("approve", a.cli_hint("pick", D + a.TT, self.vd).split("Terminal:")[1])
        self.use("telegram")
        self.assertNotIn("Terminal", a.cli_hint("publish", D + a.TT, self.vd))

    def test_telegram_without_the_plugin(self):
        keep, a.TG_DIR = a.TG_DIR, self.t.name + "/none"
        try:
            self.assertEqual(a.tg(), (None, None))
            self.assertRaises(RuntimeError, a.telegram_send, "x")
            a.save_private("telegram", {"token": "2:own", "chat": "42"})
            self.assertEqual((a.tg(), a.connected()), ((None, "42"), ""))
        finally:
            a.TG_DIR = keep


class PhoneReplies(Phone):
    """The buttons under waiting comment answers."""
    def test_buttons(self):
        for i in range(2):
            self.c.execute("insert into replies (key, date, note, name, comment, reply, status) values (?,?,?,?,?,?,'waiting')", (str(i), D + a.TT, "n", "sam", "hi", "Thanks"))
        a.offer_replies(self.c)
        a.dispatch(self.c)
        n = self.one("select max(id) from outbox")[0][0]
        self.assertEqual([b[0] for b in self.sent[-1][2]], ["reply:%d" % n, "noreply:%d" % n])
        self.tap("reply:%d" % n, who="7")
        self.assertEqual(self.one("select distinct status from replies"), [("waiting",)])
        self.tap("reply:%d" % n)
        self.assertEqual(self.one("select distinct status from replies"), [("ready",)])
        self.assertEqual(json.loads(self.events()[0][1]), {"post_only": True})


for name in [n for n in dir(Phone) if n.startswith("test_")]:   # run once, in Phone
    setattr(PhoneReplies, name, None)

if __name__ == "__main__":
    unittest.main(warnings="ignore")
