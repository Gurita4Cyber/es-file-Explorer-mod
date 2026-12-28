#!/usr/bin/env python3
"""Apply the ES File Explorer 4.4.3.9 mod patches to an apktool-decoded tree.

Usage: python3 apply_mods.py <decoded_dir>

Edits (all smali method/string replacements):
  1. Premium unlocked
       es/vl4.smali  E2(), G2(), n2() -> true
       es/po4.smali  t() -> true
       com/estrongs/android/pop/app/account/model/AccountInfo.smali getIsVip() -> true
  2. Ads removed
       es/uz.smali   a(AdType), b(AdType) -> empty ArrayList
  3. Google Drive / Google sign-in works with the re-signed APK and the now
     disabled ES OAuth client:
       es/v62.smali  o(Activity,int) -> q(Activity)  (always use the app's
                     WebView OAuth flow instead of Play Services GoogleSignIn)
       GoogleAccountHelper.o(...) -> always the GoogleWebSignIn web flow
       OAuth client id/secret -> GNOME Online Accounts public client
       redirect_uri -> http://localhost/oauth2callback
       drop the drive.metadata scope (not allowed for the GNOME client)
"""
import os
import sys

OLD_ID = "1033052592302-dh9bgum85ac61bd4keltlbpk0vqh5hdn.apps.googleusercontent.com"
NEW_ID = "44438659992-7kgjeitenc16ssihbtdjbgguch7ju55s.apps.googleusercontent.com"
OLD_SEC = "PA31HP-HTZyOVgAvp_HusYp_"
NEW_SEC = "-gMLuQyDiI0XrQS_vx_mhuYF"
OLD_RED = "http://localhost"
NEW_RED = "http://localhost/oauth2callback"
OLD_SCOPE = ("https://www.googleapis.com/auth/drive "
             "https://www.googleapis.com/auth/drive.metadata "
             "https://www.googleapis.com/auth/drive.file "
             "https://www.googleapis.com/auth/userinfo.profile")
NEW_SCOPE = ("https://www.googleapis.com/auth/drive "
             "https://www.googleapis.com/auth/drive.file "
             "https://www.googleapis.com/auth/userinfo.profile")

REDIRECT_FILES = {
    "smali_classes5/es/kz1.smali",
    "smali_classes5/com/estrongs/android/pop/app/account/util/GoogleWebSignIn.smali",
    "smali_classes5/com/estrongs/android/pop/app/account/util/GoogleAccountHelper.smali",
}

TRUE_METHOD = """.method public {sig}
    .locals 1

    # MOD: always true
    const/4 v0, 0x1

    return v0
.end method"""


def replace_method(path, sig, new_body):
    s = open(path).read()
    start = s.index(sig)
    end = s.index(".end method", start) + len(".end method")
    open(path, "w").write(s[:start] + new_body + s[end:])


def main(root):
    def p(rel):
        return os.path.join(root, rel)

    for rel, sig in [("smali/es/vl4.smali", ".method public E2()Z"),
                     ("smali/es/vl4.smali", ".method public G2()Z"),
                     ("smali/es/vl4.smali", ".method public n2()Z"),
                     ("smali/es/po4.smali", ".method public t()Z"),
                     ("smali_classes5/com/estrongs/android/pop/app/account/model/AccountInfo.smali",
                      ".method public getIsVip()Z")]:
        replace_method(p(rel), sig, TRUE_METHOD.format(sig=sig[15:]))

    def ad_list_method(method_name):
        return (".method public static %s(Lcom/estrongs/android/pop/app/ad/cn/AdType;)"
                "Ljava/util/List;\n"
                "    .locals 3\n"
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
                "    # MOD: empty ad channel list (callers see isEmpty())\n"
                "    new-instance v0, Ljava/util/ArrayList;\n\n"
                "    invoke-direct {v0}, Ljava/util/ArrayList;-><init>()V\n\n"
                "    return-object v0\n"
                ".end method") % method_name

    replace_method(p("smali_classes5/es/uz.smali"),
                   ".method public static a(Lcom/estrongs/android/pop/app/ad/cn/AdType;)",
                   ad_list_method("a"))
    replace_method(p("smali_classes5/es/uz.smali"),
                   ".method public static b(Lcom/estrongs/android/pop/app/ad/cn/AdType;)",
                   ad_list_method("b"))

    replace_method(
        p("smali_classes5/es/v62.smali"),
        ".method public o(Landroid/app/Activity;I)V",
        ".method public o(Landroid/app/Activity;I)V\n    .locals 1\n\n"
        "    # MOD: Play Services Google Sign-In fails (DEVELOPER_ERROR) under the\n"
        "    # re-signed cert; always use the app's own WebView OAuth flow.\n"
        "    invoke-virtual {p0, p1}, Les/v62;->q(Landroid/app/Activity;)V\n\n"
        "    return-void\n.end method")

    gah = p("smali_classes5/com/estrongs/android/pop/app/account/util/GoogleAccountHelper.smali")
    s = open(gah).read()
    assert s.count("    if-nez p3, :cond_2") == 1
    open(gah, "w").write(s.replace("    if-nez p3, :cond_2", "    goto :cond_2"))

    for dp, dn, fn in os.walk(root):
        for f in fn:
            if not f.endswith(".smali"):
                continue
            path = os.path.join(dp, f)
            rel = os.path.relpath(path, root)
            s = o = open(path).read()
            if OLD_ID in s:
                s = s.replace(OLD_ID, NEW_ID)
            if OLD_SEC in s:
                s = s.replace(OLD_SEC, NEW_SEC)
            if rel in REDIRECT_FILES:
                for reg in ("v0", "v2", "v3"):
                    s = s.replace('const-string %s, "%s"' % (reg, OLD_RED),
                                  'const-string %s, "%s"' % (reg, NEW_RED))
            if rel == "smali_classes5/es/kz1.smali" and OLD_SCOPE in s:
                s = s.replace(OLD_SCOPE, NEW_SCOPE)
            if s != o:
                open(path, "w").write(s)

    print("mods applied to", root)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src4439")
