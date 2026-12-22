"""Send six public code-reading prompts. Never execute or save model text."""
import json
import os
from pathlib import Path
from time import monotonic
from urllib.parse import urlsplit
from urllib.request import Request, HTTPRedirectHandler, build_opener
from urllib.error import URLError

PROBES = json.loads(Path(__file__).with_name("probes.json").read_text())


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def check_answer(text, expected):
    if not isinstance(text, str):
        return False
    try:
        answer = json.loads(text)
    except ValueError:
        return False
    return json.dumps(answer) == json.dumps(expected)


def run(base, model, timeout=120):
    url = urlsplit(base)
    if (url.scheme not in ("https", "http") or not url.hostname
            or url.username is not None or url.query or url.fragment):
        raise ValueError("Use an API base URL without credentials, query or fragment")
    headers = {"Content-Type": "application/json"}
    key = os.getenv("LAB_API_KEY")
    if key:
        if url.scheme != "https" and url.hostname not in ("localhost", "127.0.0.1", "::1"):
            raise ValueError("Use HTTPS or loopback with a key")
        headers["Authorization"] = "Bearer " + key
    client = build_opener(NoRedirect())
    errors = 0
    for p in PROBES:
        start = monotonic()
        body = {"model": model, "messages": [{"role": "user", "content":
                p["prompt"] + " Output only the JSON array without formatting or prose."}],
                "max_tokens": 1024, "stream": False}
        request = Request(base.rstrip("/") + "/chat/completions",
                          json.dumps(body).encode(), headers)
        try:
            with client.open(request, timeout=timeout) as response:
                data = json.load(response)
            content = data["choices"][0]["message"]["content"]
            status = "ok" if check_answer(content, p["expected"]) else "wrong_or_format"
        except (URLError, OSError, ValueError, KeyError, TypeError, IndexError) as exc:
            status = "error:" + type(exc).__name__
        errors += status != "ok"
        print(json.dumps({"probe": p["id"], "status": status,
                          "seconds": round(monotonic()-start, 3)}), flush=True)
    return int(errors > 0)
