# 老普（Laopu）发布与更新指南

本文说明如何发布一个新版本，以及客户端如何拉取更新。

- 仓库：`https://github.com/HaouML/Laopu`
- 更新清单：`https://raw.githubusercontent.com/HaouML/Laopu/main/update.json`
- 客户端读取顺序：直连 raw → `gh-proxy.com` → `ghproxy.net` → `ghfast.top` → `raw.gitmirror.com`，并附带 `?t=<时间戳>` 防缓存。
- 客户端校验 APK 的 SHA-256 后，通过自带 `ApkProvider` 调起系统安装器。

## 一、版本号规则

| 位置 | 文件 | 说明 |
| --- | --- | --- |
| versionCode / versionName | `decoded3/apktool.yml` → `versionInfo` | 必须递增；Android 以 versionCode 判断新旧 |
| 关于页显示名 | `java_src/com/droid/haouml/BuildInfo.java` 的 `VERSION` | 由 `build_java.py` 自动写入 |
| 更新清单 | `update.json` 的 `versionCode` / `versionName` | 必须与 APK 一致 |

> 注意：apktool 3.0.3 没有命令行版本参数，且默认会命中缓存（输出 `AndroidManifest.xml and resources have not changed`）。**必须使用 `b -f` 强制重建**。

## 二、构建与签名

```powershell
cd G:\dsg\dolphy_work
# 1) 修改 decoded3\apktool.yml 的 versionCode / versionName
# 2) 强制重建（约 2-3 分钟）
java -jar apktool3.jar b -f decoded3 -o Dolphy_build_unsigned.apk

# 3) 编译 Java 侧（Gate / About / 更新器 / Provider）
python build_java.py

# 4) 注入 classes4.dex
python inject_dex.py Dolphy_build_unsigned.apk java_dex\classes.dex Dolphy_build_u2.apk

# 5) 4 字节对齐
.\bt\zipalign.exe -p -f 4 Dolphy_build_u2.apk Dolphy_build_aligned.apk

# 6) 稳定密钥签名（v2+v3）
java -cp ".;apksig-9.5.3.jar;bcpkix-jdk18on.jar;bcprov-jdk18on.jar;bcutil-jdk18on.jar" `
  SignApk3 Dolphy_build_aligned.apk Dolphy_build_signed.apk
```

签名密钥位于 `keys/priv.der` 与 `keys/cert.der`（CN=Laopu, O=HaouML）。**务必长期保存**：更换密钥后老用户无法覆盖安装，只能卸载重装。

## 三、自测

```powershell
adb install -r Dolphy_build_signed.apk
adb shell dumpsys package com.droid.dolphy | Select-String versionName
```

- 覆盖安装必须成功（证明签名一致）。
- 冷启动进入协议 Gate → 主界面；设置 → 关于页正常关闭；无安全模式卡片。

## 四、发布到 GitHub

1. 在仓库 Releases 新建 tag（例如 `v3.1`），标题 `老普 3.1`。
2. 上传签名后的 APK，资产名建议 `Laopu-3.1.apk`。
3. 发布后得到下载地址：
   `https://github.com/HaouML/Laopu/releases/download/v3.1/Laopu-3.1.apk`
4. 计算 SHA-256：
   ```powershell
   (Get-FileHash .\Dolphy_build_signed.apk -Algorithm SHA256).Hash.ToLower()
   ```
5. 更新仓库根目录的 `update.json`：

```json
{
  "versionCode": 31,
  "versionName": "3.1",
  "mandatory": false,
  "url": "https://github.com/HaouML/Laopu/releases/download/v3.1/Laopu-3.1.apk",
  "sha256": "<apk sha256>",
  "changelog": "更新内容：\n- 修复 …\n- 新增 …"
}
```

字段说明：

- `versionCode` 必须大于客户端当前值，否则不提示。
- `mandatory: true` → 强制更新：无「稍后提醒」，返回键无效，必须完成后才能继续使用。
- `mandatory: false` → 常规更新：用户可稍后提醒。
- `changelog` 支持 `\n` 换行，显示在更新弹窗中。

## 五、一键发布脚本（推荐）

仓库内 `scripts/release.ps1` 完成「创建 Release + 上传 APK + 写 update.json」。常规更新省略 `-Mandatory`，强制更新加上 `-Mandatory`：

```powershell
$env:GITHUB_TOKEN = "<你的 token>"
.\scripts\release.ps1 -Apk .\Dolphy_build_signed.apk -Version 3.1 -VersionCode 31 -Changelog "修复若干问题`n新增功能"
```

脚本会：计算 SHA-256 → 创建 tag/Release → 上传资产 → 通过 Contents API 更新 `update.json`。

## 六、客户端更新流程

1. 启动 2.5 秒后，`AppCtx` 触发 `UpdateManager.checkOnLaunch()`（关于页「检查更新」也会触发）。
2. `UpdateManager` 依次尝试镜像拉取 `update.json`（带时间戳防缓存）。
3. 若远端 `versionCode` 大于当前：
   - 常规：弹出「发现新版本」，可「立即更新 / 稍后提醒」。
   - 强制：无取消入口，返回键被拦截。
4. 下载到 `cache/updates/`，校验 SHA-256，经 `content://com.droid.haouml.apk/…` 调起系统安装器。
5. 覆盖安装使用同一签名，用户数据（插件、字典、设置）保留。

## 七、常见问题

- **不弹更新**：确认 `versionCode` 已增大；确认 `update.json` 已提交到 `main`；gh-proxy 有缓存，客户端已带 `?t=` 时间戳规避，若仍异常可稍后重试或换镜像。
- **安装失败（签名不一致）**：APK 不是用 `keys/` 下稳定密钥签的，或用户装的是更早的临时签名版本；需卸载重装一次。
- **安装被拦截**：Android 需要「安装未知应用」权限，首次更新会跳转系统设置授权。
- **强制更新无法跳过**：这是设计行为，由 `mandatory: true` 控制；发版时请谨慎使用。

## 八、本地图形化发布工具（LaopuPublisher）

仓库 `tools/` 下提供 Windows 图形化发布工具，适合不想手敲命令的场景：

- 文件：`tools/LaopuPublisher.pyw`（Python 3 + tkinter，无需第三方库），双击 `tools/启动发布工具.bat` 即可运行。
- 使用流程：
  1. 点击「选择 APK」，工具会解析 APK 内 `AndroidManifest.xml` 的原始二进制，自动读取 `versionCode` 与 `versionName`（无需 aapt）。
  2. 勾选「强制更新」可发布强制更新版本（不勾选为常规更新）。
  3. 填写更新说明（每行一条）与 GitHub Token（classic，需 `repo` 权限）。
  4. 点击「发布到 GitHub」。

- 工具自动完成：计算 SHA-256 → 创建 tag/Release → 上传 `Laopu-<版本>.apk` → 更新仓库根目录 `update.json`。
- Token 建议只保存在本机；不要把 Token 提交进仓库。仓库自带脚本 `scripts/release.ps1` 与 GUI 工具功能等价，二选一即可。
