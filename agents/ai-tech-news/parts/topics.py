"""Topic packs: what the videos are about. One folder per pack in topics/:

  topic.json      the words the roles use (see KEYS), and optionally where the two lists below are ("sources", "interests": paths from the pack's folder)
  sources.json    where the news comes from (same format as agents/ai-podcast/sources.json)
  interests.json  words that flag a lead as interesting

"avoid" adds topics this pack never touches. It can't remove the ones in memory/instructions.md.
"""
import json
import os
import re

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "topics")
KEYS = {   # name: (longest text, what it is)
    "label": (30, "what kind of news, as in 'one fresh ___ story'"),
    "news": (40, "the news in the operator's words, as in 'English ___'"),
    "matters": (300, "what most people care about in this topic"),
    "terms": (120, "names people search for, separated by commas"),
    "searches": (200, "searches for popular videos, separated by commas"),
    "major": (300, "whose own post is big news"),
    "hashtags": (80, "two hashtags that always fit"),
}


def names():
    return sorted(d for d in os.listdir(HERE) if os.path.exists(os.path.join(HERE, d, "topic.json"))) if os.path.isdir(HERE) else []


def raw(name):
    with open(os.path.join(HERE, name, "topic.json"), encoding="utf-8") as f:
        return json.load(f)


def get(name):
    t = raw(name)
    return dict(t, avoid=t.get("avoid", ""))


def file(name, kind):
    """The pack's sources or interests file. The installed copy always holds the file itself."""
    here = os.path.join(HERE, name, kind + ".json")
    other = raw(name).get(kind)
    return here if os.path.exists(here) or not other else os.path.normpath(os.path.join(HERE, name, other))


def problems(name):
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,30}", name):
        return ["a topic name has only small letters, digits and -"]
    if name not in names():
        return ["there is no folder topics/%s with a topic.json (there is: %s)" % (name, ", ".join(names()) or "none")]
    try:
        t = raw(name)
        out = ["topics/%s/topic.json needs \"%s\": %s (at most %d characters)" % (name, k, why, most) for k, (most, why) in KEYS.items()
               if not isinstance(t.get(k), str) or not 0 < len(t[k]) <= most]
        out += ["topics/%s/topic.json: no { or } in the texts" % name for v in t.values() if isinstance(v, str) and re.search(r"[{}]", v)][:1]
        with open(file(name, "sources"), encoding="utf-8") as f:
            src = json.load(f)["sources"]
        if not any(s.get("daily", True) for s in src) or not all(s.get("id") and s.get("kind") for s in src):
            out.append("topics/%s: sources.json needs at least one source, each with id and kind" % name)
        with open(file(name, "interests"), encoding="utf-8") as f:
            for k, v in json.load(f)["areas"].items():
                re.compile(v)
        return out
    except (OSError, ValueError, KeyError, TypeError, AttributeError, re.error) as e:
        return ["topics/%s can't be used: %s: %s" % (name, type(e).__name__, e)]
