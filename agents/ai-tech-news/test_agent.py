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
        for k, v in dict(RUNTIME=r, STATE=r + "/state", MEM=r + "/memory", LOG=r + "/log", RUNS=r + "/runs", AV=r + "/av", MUSIC=r + "/music",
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


class TikTokBase(Base):
    Q = "The lead agent deferred work until after the wedding."

    def setUp(self):
        super().setUp()
        self.trd, self.tvd = a.paths(D + a.TT)
        os.makedirs(self.vd + "/assets/shots")
        open(self.vd + "/assets/shots/1.png", "w").close()
        json.dump([{"fact": "x", "url": "https://openai.com/r", "quote": self.Q}], open(self.vd + "/facts.json", "w"))
        json.dump({}, open(self.vd + "/pick.json", "w"))
        self.saved = {k: getattr(a, k) for k in ("st_preview", "st_voice", "st_render", "st_pictures", "snapshots", "doc_of")}
        a.st_preview = a.snapshots = lambda *x: []
        a.doc_of = lambda *x: ""
        a.st_pictures = lambda *x: []
        a.st_voice = lambda *x, **k: self.ran.append("voice " + k["lang"])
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
        a.tiktok(self.c, {"payload": json.dumps(dict({"date": D, "from": "xhs"}, **k))})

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
        self.assertNotIn("computer", got["tiktok-analyst"][1])

    def test_replies_stay_on_their_platform(self):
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

    def test_edition_queues_it(self):
        for s in ("capture", "produce", "gate", "humanize", "review1", "voice", "render", "review2"):
            a.mark(self.rd, s)
        a.mark(self.trd, "held", {"at": "pick", "why": "no story"})
        old = a.st_publish, a.log_video
        a.st_publish, a.log_video = lambda *x, **k: ({"title": "t"}, "2026-01-02 12:30"), lambda *x: None
        try:
            a.edition(self.c, {"payload": json.dumps({"date": D})})
        finally:
            a.st_publish, a.log_video = old
        self.assertEqual(self.one("select id, kind from inbox"), [("tiktok:" + D, "tiktok")])
        self.assertIn('"from": "xhs"', self.one("select payload from inbox")[0][0])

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

    def test_reviewer_sees_earlier_findings(self):
        tasks = []

        def run(c, ev, role, task, allowed, **k):
            tasks.append(task)
            return {"verdict": "fix", "issues": [{"where": "scene 4", "fix": "another agent's action"}]}
        a.run_claude = run
        for stage in ("preview", "final"):
            a.review(self.c, D, self.trd, self.tvd, stage, [], role="tiktok-reviewer")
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

    def test_no_xiaohongshu_videos(self):
        self.assertEqual(self.one("select id from timers where status='active' and daily_at is not null order by id"),
                         [("schedule:tiktok",), ("schedule:tiktok-evening",), ("schedule:tiktok-operator",), ("schedule:tiktok-scout",), ("schedule:tiktok-study",)])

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
        self.assertIn("capture", a.done_stages(self.rd))      # the Chinese edition reuses it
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
        self.c.execute("insert into tiktok values (?,?,?,?)", (D, "Hook", D + " 08:40", self.tvd))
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
    def test_english_is_slower(self):
        for tid, pace in ((D, a.PACE), (D + a.TT, a.TT_PACE)):
            calls, old = [], a.sh
            def sh(args, **k):
                calls.append(args)
                if "build_vo.py" in args[2]:
                    raise RuntimeError("stop")
            a.sh = sh
            try:
                self.assertRaises(RuntimeError, a.st_render, self.c, tid, self.rd, self.vd)
            finally:
                a.sh = old
            self.assertEqual(calls[0][-1], pace)
            self.assertEqual(calls[1][-1], ".voice-heygen-full-" + pace)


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
        self.c.execute("insert into tiktok values (?,?,?,?)", (self.DAY, "Morning", self.DAY + " 08:40", self.vd))
        self.check()
        self.assertEqual(self.ran, ["capture", "tiktok-watch", "tiktok-producer", "tiktok-writer", "tiktok-reviewer", "voice en", "render",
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
            self.c.execute("insert into tiktok values (?,?,?,?)", (d, "x", self.DAY + " 09:00", self.vd))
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


if __name__ == "__main__":
    unittest.main(warnings="ignore")
