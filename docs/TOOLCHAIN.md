# 老普 工具链说明（本地构建）

本仓库只分发成品与更新清单，构建工具与签名材料**仅保留在本地**（`G:\dsg\dolphy_work\`），不随仓库分发。

## 目录约定

| 路径 | 用途 |
| --- | --- |
| `decoded3\` | apktool 解码后的工程（smali、res、assets、AndroidManifest.xml、apktool.yml） |
| `java_src\com\droid\haouml\` | 原生 Java 页面：协议 Gate、关于页、公告/更新、捐赠、手势层、通知 |
| `java_dex\classes.dex` | `build_java.py` 产出的附加 dex（最终注入为 `classes4.dex`） |
| `plugins\*.dolphyplugin` | Python 插件源码（插件商店、字典、漏洞扫描、Root 工具等） |
| `decoded3\assets\plugins\` | 随包内置的插件副本（`PluginSeed` 首次启动复制到 `app_dolphy_plugins/sources`） |
| `keys\priv.der`、`keys\cert.der` | 固定发布密钥（务必长期保留，否则无法覆盖安装） |
| `publisher\LaopuPublisher.pyw` | 本地图形化发布工具（发版本 / 发公告 / 发协议） |
| `bt\`、`bt2\` | zipalign / apksigner / d8 / aapt2 等二进制 |
| `android.jar` | platform-36 的 android.jar（javac/d8 用） |

## 构建步骤

1. 改版本号：`decoded3\apktool.yml` 的 `versionInfo`（versionCode / versionName）与 `build_java.py` 的 `VERSION`。
2. 编译 Java 附加 dex：
   `python build_java.py` → `java_dex\classes.dex`
3. 重建 APK（资源/清单有改动时必须 `-f`）：
   `java -jar apktool3.jar b -f decoded3 -o Dolphy_<ver>_unsigned.apk`
4. 注入附加 dex（生成 `classes4.dex`）：
   `python inject_dex.py Dolphy_<ver>_unsigned.apk java_dex\classes.dex out.apk`
5. 4 字节对齐：
   `bt\zipalign.exe -p -f 4 out.apk aligned.apk`
6. 固定密钥签名（v2+v3）：
   `java -cp ".;apksig-9.5.3.jar;bcpkix-jdk18on.jar;bcprov-jdk18on.jar;bcutil-jdk18on.jar" SignApk3 aligned.apk signed.apk`
7. 装机验证：
   `adb install -r -d signed.apk`

> 只改了 Java（java_src）时，可跳过第 3 步：用 `replace_dex.py` 把新 dex 替换进已有 unsigned APK，再对齐签名，节省 2~3 分钟。

## 发布

- 图形化：双击 `publisher\启动发布工具.bat`，选 APK → 自动读版本 → 填日志 → 可选强制 → 发布。
- 命令行：`python publish_<ver>.py`（模板脚本会创建 Release、上传资产、写 `update.json` 与 `announcement.json`）。

## 更新清单格式（`update.json`）

```json
{
  "schema": 2,
  "channels": {
    "stable":  {"versionCode": 48, "versionName": "3.4.3", "mandatory": false,
                "url": "https://github.com/HaouML/Laopu/releases/download/v3.4.3/Laopu-3.4.3.apk",
                "sha256": "…", "changelog": "…"},
    "beta":    { … },
    "forced":  { … }
  }
}
```
旧客户端会读取顶层同名字段，因此 `stable` 同时保留在顶层。

## 注意事项

- 签名必须始终使用 `keys\` 中的同一份密钥；换钥匙会导致用户必须卸载重装。
- `assets\chaquopy\app.imy` 内的 `dolphy_runtime.py` 是插件 UI 运行时；改它需要重新打包并重编插件会话。
- 资源 id 由 aapt2 生成，新增字符串后需先构建一次、用 `aapt2 dump resources` 取 id，再改 smali 引用。
