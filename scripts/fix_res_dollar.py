#!/usr/bin/env python3
"""aapt2 rejects resource entries whose name starts with '$' (e.g.
drawable/$avd_hide_password__0). Rename the files and every XML reference to
the same name without '$'. Usage: python3 fix_res_dollar.py <decoded_dir>"""
import os
import re
import sys


def main(root):
    res = os.path.join(root, "res")
    renamed = 0
    for dp, dn, fn in os.walk(res):
        for f in fn:
            if f.startswith("$"):
                old = os.path.join(dp, f)
                new = os.path.join(dp, f.lstrip("$"))
                if os.path.exists(new):
                    continue
                os.rename(old, new)
                renamed += 1
    changed = 0
    for dp, dn, fn in os.walk(res):
        for f in fn:
            if not f.endswith(".xml"):
                continue
            p = os.path.join(dp, f)
            s = open(p, encoding="utf-8", errors="ignore").read()
            s2 = re.sub(r'(@(?:[\w]+\+)?drawable/)\$([A-Za-z0-9_]+)', r"\1\2", s)
            s2 = re.sub(r'(name=")\$', r"\1", s2)
            if s2 != s:
                open(p, "w", encoding="utf-8").write(s2)
                changed += 1
    print("renamed files:", renamed, "xml fixed:", changed)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src4439")
