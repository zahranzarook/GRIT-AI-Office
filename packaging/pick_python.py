"""Print the download URL of the newest portable CPython 3.12 build for a platform (python-build-standalone).
Usage: python pick_python.py aarch64-apple-darwin | x86_64-apple-darwin | x86_64-pc-windows-msvc"""
import json
import os
import re
import sys
import urllib.request

triple = sys.argv[1]
req = urllib.request.Request("https://api.github.com/repos/astral-sh/python-build-standalone/releases?per_page=8",
                             headers={"Accept": "application/vnd.github+json", "User-Agent": "grit-ai-office-build"})
if os.environ.get("GITHUB_TOKEN"):
    req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
pat = re.compile(r"^cpython-3\.12\.\d+\+\d+-%s-install_only\.tar\.gz$" % re.escape(triple))
for rel in json.load(urllib.request.urlopen(req, timeout=60)):
    for a in rel.get("assets", []):
        if pat.match(a["name"]):
            print(a["browser_download_url"])
            sys.exit(0)
sys.exit("No CPython 3.12 build found for " + triple)
