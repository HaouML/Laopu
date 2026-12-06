#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""老普本地发布工具：选择 APK -> 自动读取版本 -> 可选强制更新 -> 上传 GitHub 并写入 update.json"""

import base64
import hashlib
import json
import os
import re
import struct
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import urllib.request
import urllib.error
import urllib.parse

OWNER = "HaouML"
REPO = "Laopu"
API = "https://api.github.com"
TOKEN_FILE = r"G:\dsg\dolphy_work\.gh_token2"

# ---------------------------------------------------------------- AXML parser
ANDROID_NS = "http://schemas.android.com/apk/res/android"
RES_VERSION_CODE = 0x0101021B
RES_VERSION_NAME = 0x0101021C


class Axml:
    def __init__(self, data):
        self.d = data
        self.strings = []
        self.pos = 8

    def u16(self, off):
        return struct.unpack_from("<H", self.d, off)[0]

    def u32(self, off):
        return struct.unpack_from("<I", self.d, off)[0]

    def read_strings(self, off):
        chunk_type = self.u16(off)
        if chunk_type != 0x0001:
            raise ValueError("no string pool")
        header_size = self.u16(off + 2)
        size = self.u32(off + 4)
        count = self.u32(off + 8)
        flags = self.u32(off + 16)
        strings_start = self.u32(off + 20)
        utf8 = bool(flags & 0x100)
        offsets = [self.u32(off + header_size + i * 4) for i in range(count)]
        base = off + strings_start
        out = []
        for so in offsets:
            p = base + so
            if utf8:
                n = self.d[p]
                p += 2 if (n & 0x80) else 1
                n = self.d[p]
                p += 2 if (n & 0x80) else 1
                out.append(self.d[p:p + n].decode("utf-8", "replace"))
            else:
                n = self.u16(p)
                p += 2
                out.append(self.d[p:p + n * 2].decode("utf-16-le", "replace"))
        return out

    def parse(self):
        off = 8
        while off < len(self.d):
            ctype = self.u16(off)
            csize = self.u32(off + 4)
            if ctype == 0x0001:
                self.strings = self.read_strings(off)
            elif ctype == 0x0102:
                ext = off + 16
                attr_start = self.u16(ext + 8)
                attr_size = self.u16(ext + 10)
                attr_count = self.u16(ext + 12)
                attrs = {}
                for i in range(attr_count):
                    a = ext + attr_start + i * attr_size
                    ns = self.u32(a)
                    name = self.u32(a + 4)
                    raw = self.u32(a + 8)
                    dtype = self.d[a + 15]
                    data = self.u32(a + 16)
                    key = self.strings[name] if name < len(self.strings) else ""
                    val = None
                    if dtype == 0x03:
                        val = self.strings[data] if data < len(self.strings) else ""
                    elif dtype == 0x10:
                        val = data
                    elif dtype == 0x12:
                        val = bool(data)
                    attrs[key] = (data, val, raw)
                return attrs
            off += csize
            if csize <= 0:
                break
        return {}


def read_apk_version(path):
    import zipfile
    with zipfile.ZipFile(path) as z:
        data = z.read("AndroidManifest.xml")
    attrs = Axml(data).parse()
    vc = attrs.get("versionCode")
    vn = attrs.get("versionName")
    code = vc[0] if vc else None
    name = vn[1] if vn else None
    return code, name


# ---------------------------------------------------------------- GitHub API
def gh(method, url, token, body=None, raw=False, content_type="application/json"):
    headers = {
        "Authorization": "token " + token,
        "User-Agent": "LaopuPublisher",
        "Accept": "application/vnd.github+json",
    }
    data = None
    if body is not None:
        if raw:
            data = body
            headers["Content-Type"] = content_type
        else:
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json; charset=utf-8"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.status, r.read()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- GUI
class App:
    def __init__(self, root):
        self.root = root
        root.title("老普 发布工具")
        root.geometry("760x640")
        root.configure(bg="#0f1115")
        self.token_var = tk.StringVar(value=self.load_token())
        self.apk_var = tk.StringVar()
        self.vcode_var = tk.StringVar(value="—")
        self.vname_var = tk.StringVar(value="—")
        self.sha_var = tk.StringVar(value="—")
        self.mandatory = tk.BooleanVar(value=False)
        self.build_ui()

    def load_token(self):
        try:
            with open(TOKEN_FILE, "r", encoding="utf-8") as f:
                return f.read().strip()
        except Exception:
            return ""

    def style(self):
        st = ttk.Style()
        try:
            st.theme_use("clam")
        except Exception:
            pass
        st.configure(".", background="#0f1115", foreground="#dfe5ee", fieldbackground="#1a1e26")
        st.configure("TLabel", background="#0f1115", foreground="#dfe5ee")
        st.configure("TFrame", background="#0f1115")
        st.configure("TButton", background="#232a35", foreground="#e8edf6")
        st.configure("TCheckbutton", background="#0f1115", foreground="#dfe5ee")

    def build_ui(self):
        self.style()
        frm = ttk.Frame(self.root, padding=14)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="老普 发布工具", font=("Microsoft YaHei UI", 16, "bold")).pack(anchor="w")
        ttk.Label(frm, text="选择 APK 后会从 AndroidManifest 读取版本号，并可选择是否为强制更新。",
                  foreground="#9aa4b2").pack(anchor="w", pady=(2, 12))

        row = ttk.Frame(frm)
        row.pack(fill="x")
        ttk.Entry(row, textvariable=self.apk_var).pack(side="left", fill="x", expand=True)
        ttk.Button(row, text="选择 APK", command=self.pick_apk).pack(side="left", padx=(8, 0))

        info = ttk.Frame(frm)
        info.pack(fill="x", pady=(10, 4))
        ttk.Label(info, text="版本名：").grid(row=0, column=0, sticky="w")
        ttk.Label(info, textvariable=self.vname_var, foreground="#bfd3ff").grid(row=0, column=1, sticky="w", padx=(0, 18))
        ttk.Label(info, text="版本码：").grid(row=0, column=2, sticky="w")
        ttk.Label(info, textvariable=self.vcode_var, foreground="#bfd3ff").grid(row=0, column=3, sticky="w")
        ttk.Label(frm, text="SHA-256：" + " " * 0).pack(anchor="w")
        ttk.Label(frm, textvariable=self.sha_var, foreground="#7f8a9c").pack(anchor="w")

        ttk.Checkbutton(frm, text="强制更新（用户无法取消，检测到即强制安装）",
                        variable=self.mandatory).pack(anchor="w", pady=(8, 0))

        ttk.Label(frm, text="更新说明（每行一条）").pack(anchor="w", pady=(10, 2))
        self.changelog = scrolledtext.ScrolledText(frm, height=6, bg="#151922", fg="#dfe5ee",
                                                   insertbackground="#dfe5ee", relief="flat")
        self.changelog.pack(fill="x")
        self.changelog.insert("1.0", "- 修复若干问题\n- 优化体验")

        ttk.Label(frm, text="GitHub Token（classic，需 repo 权限）").pack(anchor="w", pady=(10, 2))
        ttk.Entry(frm, textvariable=self.token_var, show="*").pack(fill="x")

        btns = ttk.Frame(frm)
        btns.pack(fill="x", pady=(12, 6))
        self.publish_btn = ttk.Button(btns, text="发布到 GitHub", command=self.publish)
        self.publish_btn.pack(side="left")
        ttk.Button(btns, text="清空日志", command=lambda: self.log.delete("1.0", "end")).pack(side="left", padx=8)

        self.log = scrolledtext.ScrolledText(frm, height=12, bg="#0b0d11", fg="#9fe6a0",
                                             insertbackground="#dfe5ee", relief="flat")
        self.log.pack(fill="both", expand=True, pady=(6, 0))

    def msg(self, text):
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.root.update_idletasks()

    def pick_apk(self):
        path = filedialog.askopenfilename(title="选择要发布的 APK", filetypes=[("APK", "*.apk")])
        if not path:
            return
        self.apk_var.set(path)
        try:
            code, name = read_apk_version(path)
            self.vcode_var.set(str(code))
            self.vname_var.set(str(name))
            self.sha_var.set(sha256_file(path))
            self.msg("读取 APK：%s" % os.path.basename(path))
            self.msg("  版本名=%s  版本码=%s" % (name, code))
        except Exception as e:
            messagebox.showerror("读取失败", "无法读取 APK 版本信息：\n%s" % e)

    def publish(self):
        apk = self.apk_var.get().strip()
        token = self.token_var.get().strip()
        if not apk or not os.path.isfile(apk):
            messagebox.showwarning("提示", "请先选择 APK 文件")
            return
        if not token:
            messagebox.showwarning("提示", "请填写 GitHub Token")
            return
        try:
            code, name = read_apk_version(apk)
        except Exception as e:
            messagebox.showerror("读取失败", str(e))
            return
        changelog = self.changelog.get("1.0", "end").strip()
        self.publish_btn.config(state="disabled")
        threading.Thread(target=self.do_publish, args=(apk, token, code, name, changelog, self.mandatory.get()),
                         daemon=True).start()

    def do_publish(self, apk, token, code, name, changelog, mandatory):
        try:
            ver = str(name).strip()
            tag = "v" + ver
            self.msg("开始发布 %s（versionCode=%s，强制=%s）" % (ver, code, mandatory))
            sha = sha256_file(apk)
            self.msg("SHA-256: " + sha)

            body = {
                "tag_name": tag,
                "name": "老普 " + ver,
                "body": changelog or ("老普 " + ver),
                "draft": False,
                "prerelease": False,
            }
            status, resp = gh("POST", "%s/repos/%s/%s/releases" % (API, OWNER, REPO), token, body)
            rel = json.loads(resp.decode("utf-8"))
            rid = rel["id"]
            self.msg("已创建 Release：%s (id=%s)" % (tag, rid))

            asset_name = "Laopu-%s.apk" % ver
            with open(apk, "rb") as f:
                data = f.read()
            upload_url = "https://uploads.github.com/repos/%s/%s/releases/%s/assets?name=%s" % (
                OWNER, REPO, rid, urllib.parse.quote(asset_name))
            status, resp = gh("POST", upload_url, token, data, raw=True,
                              content_type="application/vnd.android.package-archive")
            self.msg("已上传资产：%s (%s)" % (asset_name, status))

            url = "https://github.com/%s/%s/releases/download/%s/%s" % (OWNER, REPO, tag, asset_name)
            manifest = {
                "versionCode": int(code),
                "versionName": ver,
                "mandatory": bool(mandatory),
                "url": url,
                "sha256": sha,
                "changelog": changelog,
            }
            payload = json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8")

            status, resp = gh("GET", "%s/repos/%s/%s/contents/update.json" % (API, OWNER, REPO), token)
            cur = json.loads(resp.decode("utf-8"))
            body = {
                "message": "update manifest to " + ver,
                "content": base64.b64encode(payload).decode("ascii"),
                "sha": cur["sha"],
            }
            gh("PUT", "%s/repos/%s/%s/contents/update.json" % (API, OWNER, REPO), token, body)
            self.msg("已写入 update.json：versionCode=%s versionName=%s" % (code, ver))
            self.msg("发布完成：%s" % url)
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")
            self.msg("HTTP %s：%s" % (e.code, detail[:500]))
        except Exception as e:
            self.msg("发布失败：%s" % e)
        finally:
            self.publish_btn.config(state="normal")


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
