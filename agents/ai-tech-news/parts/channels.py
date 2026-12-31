"""How the agent reports to its owner. Telegram is two-way (buttons, changes, live chat) and lives in agent.py, because it also listens.
Here are the one-way channels: they only send. Their webhook address is a secret: it sits in the private folder, which no role can read.
A new one-way channel: a name in NAMES, an address pattern in HOOKS, and a branch in send()."""
import json
import os
import re
import time
import urllib.error
import urllib.request

NAMES = {
    "telegram": "Telegram: messages, videos, buttons and live chat",
    "slack": "Slack: messages only; you decide in the Terminal",
    "discord": "Discord: messages and videos; you decide in the Terminal",
    "log": "no app: messages go to log/messages.md on this computer",
}
HOOKS = {
    "slack": re.compile(r"https://hooks\.slack\.com/services/[\w/-]{20,}"),
    "discord": re.compile(r"https://(?:\w+\.)?discord(?:app)?\.com/api/webhooks/\d+/[\w-]{20,}"),
}
WHERE = {
    "slack": "api.slack.com/apps > your app > Incoming Webhooks > Add New Webhook",
    "discord": "your server > channel settings > Integrations > Webhooks > New Webhook > Copy URL",
}
FILE_MAX = 9.5e6            # Discord takes 10 MB from a server without boosts


def post(url, data, kind):
    req = urllib.request.Request(url, data=data, headers={"Content-Type": kind, "User-Agent": "news-agent/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            r.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError("HTTP %d" % e.code) from None      # never the address: it is a password
    except urllib.error.URLError as e:
        raise RuntimeError("no connection: %s" % e.reason) from None


def multipart(payload, file):
    b = "newsagent%d" % time.time_ns()
    head = '--%s\r\nContent-Disposition: form-data; name="payload_json"\r\nContent-Type: application/json\r\n\r\n%s\r\n' % (b, payload)
    head += '--%s\r\nContent-Disposition: form-data; name="files[0]"; filename="video.mp4"\r\nContent-Type: video/mp4\r\n\r\n' % b
    with open(file, "rb") as f:
        return head.encode() + f.read() + ("\r\n--%s--\r\n" % b).encode(), "multipart/form-data; boundary=" + b


def send(channel, text, file=None, hook=None, log_dir=None):
    """Sends one message or raises. Text can hold a stranger's comment, so it can't ping anyone or make a link."""
    there = bool(file and os.path.exists(file))
    if channel == "log":
        with open(os.path.join(log_dir, "messages.md"), "a", encoding="utf-8") as f:
            f.write("\n## %s\n%s\n%s" % (time.strftime("%Y-%m-%d %H:%M"), text, "Video: %s\n" % file if there else ""))
        return
    if not hook or not HOOKS[channel].fullmatch(hook):
        raise RuntimeError("%s is not connected. Run: agent.py connect %s" % (channel, channel))
    if channel == "slack":
        if there:
            text += "\nVideo on the Mac: %s" % file
        safe = text[:3900].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return post(hook, json.dumps({"text": safe, "unfurl_links": False}).encode(), "application/json")
    fits = there and os.path.getsize(file) <= FILE_MAX
    if there and not fits:
        text = text[:1700] + "\nVideo on the Mac: %s" % file
    body = json.dumps({"content": text[:1950], "allowed_mentions": {"parse": []}})
    if fits:
        return post(hook, *multipart(body, file))
    post(hook, body.encode(), "application/json")
