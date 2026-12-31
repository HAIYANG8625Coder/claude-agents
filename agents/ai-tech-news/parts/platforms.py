"""Where a finished video goes. Each platform has its own publisher role (memory/<name>-publisher.md), its own text in post.md and its own row per video,
so one that fails never makes another post twice.

TikTok is the full one: it also has comments, numbers and the channel manager. The others only post.
A new platform: an entry in ALL, a role file, and a test."""
import re

CJK = re.compile(r"[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]")
ALL = {
    "tiktok": {"name": "TikTok", "link": re.compile(r"https://www\.tiktok\.com/@[\w.]+/video/\d+")},
    "youtube": {
        "name": "YouTube Shorts", "heading": "YouTube", "link": re.compile(r"https://(?:www\.youtube\.com/shorts/|youtube\.com/shorts/|youtu\.be/)[\w-]{11}"),
        "write": """# YouTube
<title: one line, at most 90 characters, the words people search for first>

<description: 1-3 short lines of facts, at most 700 characters>
Source: <site>. Voice: AI clone of my voice.

#Shorts #<topic> (2 to 4 hashtags, last line, #Shorts first)"""},
    "x": {
        "name": "X", "heading": "X", "link": re.compile(r"https://(?:x|twitter)\.com/\w+/status/\d+"),
        "write": """# X
<the surprise in one or two short sentences, then the source by name and "Voice: AI clone." At most 260 characters in all, at most 2 hashtags>"""},
}
HEADS = "|".join(p["heading"] for p in ALL.values() if "heading" in p)


def caption(post_md):
    """The main text: from "# Caption" to the next platform's section."""
    m = re.search(r"#\s*Caption\s*\n(.*?)(?=^#[ \t]+(?:%s)[ \t]*$|\Z)" % HEADS, post_md, re.S | re.M)
    return m.group(1).strip() if m else ""


def section(post_md, p):
    m = re.search(r"^#[ \t]+%s[ \t]*\n(.*?)(?=^#[ \t]+(?:Caption|%s)[ \t]*$|\Z)" % (ALL[p]["heading"], HEADS), post_md, re.S | re.M)
    return m.group(1).strip() if m else ""


def youtube_parts(post_md):
    title, _, rest = section(post_md, "youtube").partition("\n")
    return title.strip(), rest.strip()


def writer_task(on):
    """What the writer adds to post.md for the platforms besides TikTok. '' when there is none."""
    more = [ALL[p]["write"] for p in on if "write" in ALL[p]]
    return ("\n\nThis video also goes to %s. Add these sections to the end of post.md, under the caption and with exactly these headings. Same facts, same rules "
            "(no links, no opinion):\n```\n%s\n```" % (" and ".join(ALL[p]["name"] for p in on if "write" in ALL[p]), "\n\n".join(more))) if more else ""


def problems(post_md, on, opinion):
    """The program's check of those sections."""
    out = []
    for p in on:
        if "write" not in ALL[p]:
            continue
        name, t = ALL[p]["heading"], section(post_md, p)
        if not t:
            out.append("post.md: needs a '# %s' section" % name)
            continue
        if CJK.search(t):
            out.append("%s text: Chinese text left" % name)
        if re.search(r"http|www\.", t):
            out.append("%s text: no links" % name)
        if re.search(r"[<>]", t):
            out.append("%s text: no < or >" % name)
        if "AI clone" not in t:
            out.append("%s text must say the voice is an AI clone" % name)
        m = opinion.search(t)
        if m:
            out.append("%s text: \"%s\" is an opinion in the owner's voice. Use a fact" % (name, m.group(0)))
        tags = re.findall(r"(?:^|\s)#\w+", t)
        if p == "youtube":
            title, rest = youtube_parts(post_md)
            if not 10 <= len(title) <= 90 or "#" in title:
                out.append("YouTube title is %d characters (10-90, no hashtag)" % len(title))
            if not 20 <= len(rest) <= 900:
                out.append("YouTube description is %d characters (20-900)" % len(rest))
            if not 2 <= len(tags) <= 4 or "#Shorts" not in rest:
                out.append("YouTube description: 2-4 hashtags, one of them #Shorts")
        if p == "x":
            size = sum(1 if ord(ch) < 0x1100 or 0x2010 <= ord(ch) <= 0x201F else 2 for ch in t)     # how X counts: an emoji is two
            if size > 270:
                out.append("X text is %d characters (at most 270)" % size)
            if len(tags) > 2:
                out.append("X text: %d hashtags (at most 2)" % len(tags))
    return out


def publish_task(p, mp4, post_md):
    """The publisher's task for a platform that isn't TikTok."""
    if p == "youtube":
        title, rest = youtube_parts(post_md)
        text = "Title (type exactly):\n<<<TITLE\n%s\nTITLE>>>\nDescription (paste exactly):\n<<<DESCRIPTION\n%s\nDESCRIPTION>>>" % (title, rest)
    else:
        text = "Text (type exactly, between the markers):\n<<<TEXT\n%s\nTEXT>>>" % section(post_md, p)
    return "Post this reviewed video on %s.\nMP4 to upload (absolute path): %s\n%s" % (ALL[p]["name"], mp4, text)
