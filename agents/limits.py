"""How much of today's Groq free tier is left: one tiny request per model.

  python limits.py
  python limits.py qwen/qwen3.8-27b openai/gpt-oss-20b

Prints what Groq's response headers say: requests left today (RPD) and tokens left
this minute (TPM). Daily token limits are not in the headers; see the Limits page in
the Groq console for those. Each check costs one request of a few tokens.
"""
import json
import os
import sys
import urllib.error
import urllib.request

MODELS = sys.argv[1:] or ["qwen/qwen3.8-27b", "openai/gpt-oss-20b", "openai/gpt-oss-120b"]
key = os.environ.get("GROQ_API_KEY")
if not key:
    sys.exit("Set GROQ_API_KEY first.")
for model in MODELS:
    body = json.dumps({"model": model, "max_completion_tokens": 1,
                       "messages": [{"role": "user", "content": "hi"}]}).encode()
    req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", data=body,
                                 headers={"Content-Type": "application/json", "User-Agent": "limits.py",
                                          "Authorization": f"Bearer {key}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            h = resp.headers
            status = "ok"
    except urllib.error.HTTPError as exc:
        h = exc.headers
        status = f"HTTP {exc.code}: " + exc.read().decode("utf-8", "replace")[:160]
    g = lambda name: h.get(name, "?")
    print(f"{model}\n  requests today: {g('x-ratelimit-remaining-requests')} left of "
          f"{g('x-ratelimit-limit-requests')} (resets in {g('x-ratelimit-reset-requests')})\n"
          f"  tokens this minute: {g('x-ratelimit-remaining-tokens')} left of "
          f"{g('x-ratelimit-limit-tokens')}\n  {status}")
