"""What the user chose, in one file: ~/Library/Application Support/ai-tech-news/settings.json (written by `agent.py setup`, or by hand).

A key that is left out keeps its default. A file with a mistake never stops the agent: it goes on with the last settings that were right, and says so.
The safety rules (AI label, sources, never delete or buy anything, topics it never touches) are not here on purpose: no setting switches them off.
"""
import json
import os
import re

from parts import channels, platforms, topics

MODES = ("auto", "ask", "off")
DEFAULTS = {
    "owner": {"name": "", "brand": "", "window": ""},
    "platforms": {"tiktok": "ask", "youtube": "off", "x": "off"},
    "comments": "ask",
    "notify": "log",
    "topic": "ai-tech",
    "extras": {"evening_check": True, "operator": True, "study": True, "scout": True},
    "times": {"study": "07:15", "operator": "07:40", "scout": "08:05", "video": "08:10", "evening_check": "20:30"},
}
FIRST = {   # how the agent ran before it had a settings file (2026-12-31); `install` writes it for an agent that is already running
    "owner": {"name": "Michael", "brand": "Michael · AI News", "window": "MICHAEL.AI"},
    "platforms": {"tiktok": "auto", "youtube": "off", "x": "off"},
    "comments": "auto",
    "notify": "telegram",
}


def merged(user, base=DEFAULTS):
    """base with the user's values on top. Needs a checked `user`."""
    out = {}
    for k, v in base.items():
        out[k] = dict(v, **user.get(k, {})) if isinstance(v, dict) else user.get(k, v)
    name = out["owner"]["name"]
    if name:
        out["owner"]["brand"] = out["owner"]["brand"] or "%s · %s" % (name, "News")
        out["owner"]["window"] = out["owner"]["window"] or name.upper()
    return out


def problems(user):
    """Everything wrong with a settings file, in words its owner can act on. [] = fine."""
    if not isinstance(user, dict):
        return ["the file must hold one {...} object"]
    out = ["unknown setting \"%s\" (known: %s)" % (k, ", ".join(DEFAULTS)) for k in user if k not in DEFAULTS and k != "_about"]
    for k, v in DEFAULTS.items():
        if isinstance(v, dict) and k in user:
            if not isinstance(user[k], dict):
                return out + ["\"%s\" must be an object like %s" % (k, json.dumps(v))]
            out += ["%s: unknown name \"%s\" (known: %s)" % (k, x, ", ".join(v)) for x in user[k] if x not in v]
    if out:
        return out
    s = merged({k: v for k, v in user.items() if k in DEFAULTS and not (k == "owner")})
    who = dict(DEFAULTS["owner"], **user.get("owner", {}))
    line = lambda t, most: isinstance(t, str) and len(t) <= most and not re.search(r"[\x00-\x1f{}<>]", t)
    if not line(who["name"], 30) or not who["name"].strip():
        out.append("owner.name: your name or channel name is needed, at most 30 characters")
    for k, most in (("brand", 28), ("window", 20)):
        if not line(who[k], most):
            out.append("owner.%s: one line of at most %d characters" % (k, most))
    for p, mode in s["platforms"].items():
        if mode not in MODES:
            out.append("platforms.%s: \"%s\" is not one of %s" % (p, mode, ", ".join(MODES)))
    if all(m == "off" for m in s["platforms"].values()):
        out.append("platforms: all are off, so there is nowhere to post. Set at least one to ask or auto")
    if s["comments"] not in MODES:
        out.append("comments: \"%s\" is not one of %s" % (s["comments"], ", ".join(MODES)))
    if s["notify"] not in tuple(channels.NAMES):
        out.append("notify: \"%s\" is not one of %s" % (s["notify"], ", ".join(channels.NAMES)))
    out += ["topic: " + p for p in topics.problems(s["topic"])]
    for k, v in s["extras"].items():
        if not isinstance(v, bool):
            out.append("extras.%s: must be true or false (without quotes)" % k)
    good = {}
    for k, v in s["times"].items():
        if not isinstance(v, str) or not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", v):
            out.append("times.%s: \"%s\" is not a time like 08:10" % (k, v))
        else:
            good[k] = v
    if len(good) == len(s["times"]):
        if good["evening_check"] >= "22:00":
            out.append("times.evening_check: must be before 22:00, or the check is always skipped")
        if not good["study"] < good["operator"] < good["video"]:
            out.append("times: study must come before operator, and operator before video (each uses the one before it)")
        if good["evening_check"] <= good["video"]:
            out.append("times: evening_check must come after video")
    return out


def load(path, last_good, fallback):
    """(settings, problems). last_good is a copy this function keeps; fallback is for an agent that has no file yet."""
    if not os.path.exists(path):
        return merged(fallback), []
    try:
        with open(path, encoding="utf-8") as f:
            user = json.load(f)
        bad = problems(user)
    except ValueError as e:
        bad = ["not valid JSON: %s" % e]
    except OSError as e:
        bad = ["can't be read: %s" % e.strerror]
    if not bad:
        s = merged(user)
        try:
            text = json.dumps(user, ensure_ascii=False, indent=1)
            if not os.path.exists(last_good) or open(last_good, encoding="utf-8").read() != text:
                with open(last_good + ".tmp", "w", encoding="utf-8") as f:
                    f.write(text)
                os.replace(last_good + ".tmp", last_good)
        except OSError:                              # only the safety copy
            pass
        return s, []
    try:
        with open(last_good, encoding="utf-8") as f:
            old = json.load(f)
        if not problems(old):
            return merged(old), bad
    except (OSError, ValueError):
        pass
    return None, bad                                 # never guess: the caller stops


def save(path, user):
    bad = problems(user)
    if bad:
        raise ValueError("; ".join(bad))
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(user, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(path + ".tmp", path)


def on(s, name):
    """Is this extra running? All but the evening check read TikTok, so they stop with it."""
    return s["extras"][name] and (name == "evening_check" or s["platforms"]["tiktok"] != "off")


def describe(s):
    mode = {"auto": "posts by itself", "ask": "asks you first", "off": "off"}
    out = ["Name       %s (brand tag \"%s\", window \"%s\")" % (s["owner"]["name"], s["owner"]["brand"], s["owner"]["window"])]
    out += ["%-10s %s" % ("Post to" if not i else "", "%s: %s" % (platforms.ALL[p]["name"], mode[m])) for i, (p, m) in enumerate(s["platforms"].items())]
    out.append("Comments   %s" % ("off (they need TikTok)" if s["platforms"]["tiktok"] == "off" else mode[s["comments"]].replace("posts", "answers")))
    out.append("Notify by  %s" % channels.NAMES[s["notify"]])
    out.append("Topic      %s (%s)" % (s["topic"], topics.get(s["topic"])["label"]))
    out.append("Extras     %s" % (", ".join(k.replace("_", " ") for k in s["extras"] if on(s, k)) or "none"))
    out.append("Times      %s" % ", ".join("%s %s" % (k.replace("_", " "), v) for k, v in s["times"].items() if k == "video" or on(s, k)))
    return "\n".join(out)


def ask(old, say=input):
    """The setup questions. Enter keeps the value in [brackets]. Returns a settings object that passed the check."""
    s = json.loads(json.dumps(merged(old) if old else DEFAULTS))

    def q(text, now, good):
        while True:
            a = say("%s [%s]: " % (text, now)).strip() or now
            bad = good(a)
            if not bad:
                return a
            print("  " + bad)
    one_of = lambda names: lambda a: "" if a in names else "Type one of: " + ", ".join(names)
    print("Press Enter to keep the answer in [brackets].\n\n1. You")
    name = q("Your name or channel name", s["owner"]["name"] or "", lambda a: "" if a and len(a) <= 30 and not re.search(r"[{}<>]", a) else "A name of at most 30 characters is needed.")
    if name != s["owner"]["name"]:
        s["owner"] = {"name": name, "brand": "", "window": ""}
    print("\n2. Where to post. auto = by itself, ask = waits for your OK, off = never")
    while True:
        for p in s["platforms"]:
            s["platforms"][p] = q(platforms.ALL[p]["name"], s["platforms"][p], one_of(MODES))
        if any(m != "off" for m in s["platforms"].values()):
            break
        print("  At least one must be ask or auto.")
    if s["platforms"]["tiktok"] != "off":
        s["comments"] = q("Answers to TikTok comments", s["comments"], one_of(MODES))
    print("\n3. How the agent reports to you")
    for k, v in channels.NAMES.items():
        print("   %-9s %s" % (k, v))
    s["notify"] = q("Channel", s["notify"], one_of(channels.NAMES))
    print("\n4. What the videos are about")
    for k in topics.names():
        print("   %-14s %s" % (k, topics.get(k)["label"]))
    s["topic"] = q("Topic", s["topic"], lambda a: "; ".join(topics.problems(a)))
    print("\n5. Extras and times (this computer's clock)")
    for k, text in (("evening_check", "Check for big news in the evening"), ("operator", "Daily channel manager (TikTok)"),
                    ("study", "Daily study of popular videos (TikTok)"), ("scout", "Weekly look at similar accounts (TikTok)")):
        if k == "evening_check" or s["platforms"]["tiktok"] != "off":
            s["extras"][k] = q(text + ", yes or no", "yes" if s["extras"][k] else "no", one_of(("yes", "no"))) == "yes"
    while True:
        for k in s["times"]:
            if k == "video" or on(s, k):
                s["times"][k] = q("Time of: " + k.replace("_", " "), s["times"][k], lambda a: "" if re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", a) else "Type a time like 08:10")
        bad = problems(s)
        if not bad:
            return s
        print("  " + "\n  ".join(bad))
