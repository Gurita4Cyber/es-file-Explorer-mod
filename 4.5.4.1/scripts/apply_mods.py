#!/usr/bin/env python3
"""Apply the ES File Explorer 4.5.4.1 mod patches to an apktool-decoded tree.

Usage: python3 apply_mods.py <decoded_dir>

Edits:
  - com/estrongs/android/pop/app/account/model/AccountInfo.smali
        getIsVip() -> true   (account always VIP)
  - es/c40.smali
        a(AdType) and b(AdType) -> empty ArrayList (kills every mediated ad)
"""
import os
import sys

TRUE_METHOD = """.method public {sig}
    .locals 1

    # MOD: always true
    const/4 v0, 0x1

    return v0
.end method"""

AD_METHOD = (".method public static %s(Lcom/estrongs/android/pop/app/ad/cn/AdType;)"
             "Ljava/util/List;\n"
             "    .locals 1\n"
             "    .annotation system Ldalvik/annotation/Signature;\n"
             "        value = {\n"
             "            \"(\",\n"
             "            \"Lcom/estrongs/android/pop/app/ad/cn/AdType;\",\n"
             "            \")\",\n"
             "            \"Ljava/util/List<\",\n"
             "            \"Lcom/estrongs/android/pop/app/ad/cn/AdChannel;\",\n"
             "            \">;\"\n"
             "        }\n"
             "    .end annotation\n"
             "\n"
             "    # MOD: empty ad channel list\n"
             "    new-instance v0, Ljava/util/ArrayList;\n\n"
             "    invoke-direct {v0}, Ljava/util/ArrayList;-><init>()V\n\n"
             "    return-object v0\n"
             ".end method")


def replace_method(path, sig, new_body):
    s = open(path).read()
    start = s.index(sig)
    end = s.index(".end method", start) + len(".end method")
    open(path, "w").write(s[:start] + new_body + s[end:])


def main(root):
    replace_method(
        os.path.join(root, "smali_classes4/com/estrongs/android/pop/app/account/model/AccountInfo.smali"),
        ".method public getIsVip()Z",
        TRUE_METHOD.format(sig="getIsVip()Z"))
    c40 = os.path.join(root, "smali_classes4/es/c40.smali")
    replace_method(c40, ".method public static a(Lcom/estrongs/android/pop/app/ad/cn/AdType;)",
                   AD_METHOD % "a")
    replace_method(c40, ".method public static b(Lcom/estrongs/android/pop/app/ad/cn/AdType;)",
                   AD_METHOD % "b")
    print("mods applied to", root)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src")
