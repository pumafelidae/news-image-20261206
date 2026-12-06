#!/usr/bin/env python3
"""Gemini vision call for the news-06 audit — same auth path as the
custom.gemini helper (dynamic_credentials surrogate).
Usage: gemini_vision06.py --model gemini-3.5-flash-lite --prompt "..." --image a.png [--image b.png] [--out result.json]
Prints JSON {text}. Never prints the key.
"""
import argparse, base64, json, os, sys

sys.path.insert(0, "/home/hatch/workspace/custom-connectors/custom.gemini/bin")
import gemini as g  # reuses call() + surrogate auth; __main__ guard prevents side effects


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    p.add_argument("--prompt", required=True)
    p.add_argument("--image", action="append", required=True)
    p.add_argument("--out")
    args = p.parse_args()
    parts = []
    for path in args.image:
        with open(path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        ext = os.path.splitext(path)[1].lower()
        mime = "image/png" if ext == ".png" else "image/jpeg"
        parts.append({"inline_data": {"mime_type": mime, "data": b64}})
    parts.append({"text": args.prompt})
    data = g.call(f"/models/{args.model}:generateContent", method="POST",
                  data={"contents": [{"parts": parts}]})
    text = ""
    try:
        text = data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        pass
    out = {"text": text, "raw": data}
    if args.out:
        with open(args.out, "w") as f:
            json.dump(out, f, indent=2)
    print(json.dumps({"text": text}, indent=2))


if __name__ == "__main__":
    main()
