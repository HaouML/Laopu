# 老普 · Laopu

> Dolphy 汉化版 —— 面向学习、研究与**授权**测试的 Android 移动渗透测试工具箱。

老普基于开源项目 Dolphy 深度汉化与定制：全界面中文、内置插件商店、Wi‑Fi 爆破字典、漏洞扫描与反入侵监测，并支持从 GitHub 自动更新（常规更新 / 强制更新）。

**仅供学习与授权测试使用。请勿用于任何未授权的设备、网络或他人系统。**

![icon](icon.png)

## 功能特性

- **全中文界面**：资源字符串与硬编码文案均已汉化，默认中文，无需切换语言。
- **红外**：Flipper-IRDB 遥控库、TV Be Gone、红外干扰器、万能遥控器。
- **蓝牙**：BLE 广播轰炸、配对轰炸、蓝牙干扰器、BadUSB / HID 键盘、音频相关工具。
- **Wi‑Fi**：网络扫描、DoS 测试、密码爆破；内置「Wi‑Fi 爆破字典」插件，可从 SecLists 等公开仓库爬取字典并导入密码组。
- **漏洞扫描**：局域网 / 路由器网关 / Wi‑Fi / 蓝牙风险扫描，按端口与公开特征匹配已知漏洞（含 CVE 提示），并提供带授权确认的攻击跳转。
- **反入侵监测**：检测 ARP 异常、网关 MAC 变化、BLE 广播轰炸等可疑迹象。
- **插件商店**：从 GitHub 抓取 `.dolphyplugin` 插件，安装前做静态安全扫描；下载支持多镜像，无需 VPN。
- **自动更新**：应用启动时检查 GitHub 仓库更新，支持常规更新与强制更新。

## 下载与安装

1. 前往 [Releases](https://github.com/HaouML/Laopu/releases) 下载最新 `Laopu-<版本>.apk`。
2. 若已安装旧版本，可直接覆盖安装（签名固定，支持原地升级）。
3. 首次启动需阅读并同意用户协议；随后按提示授予蓝牙、定位、通知等权限。

> 系统要求：Android 8.0（API 26）及以上。

## 更新机制

- 客户端读取仓库根目录的 [`update.json`](update.json)，与本地 `versionCode` 比较。
- `mandatory: false`：常规更新，用户可选择「稍后提醒」。
- `mandatory: true`：强制更新，界面不可取消，必须完成安装。
- 下载支持 `gh-proxy.com`、`ghproxy.net`、`ghfast.top`、`raw.gitmirror.com` 与直连多镜像回退，并校验 SHA-256。

`update.json` 格式：

```json
{
  "versionCode": 30,
  "versionName": "3.0",
  "mandatory": false,
  "url": "https://github.com/HaouML/Laopu/releases/download/v3.0/Laopu-3.0.apk",
  "sha256": "<apk sha256>",
  "changelog": "更新内容…"
}
```

## 开源组件

- Kotlin / AndroidX / Jetpack Compose
- Chaquopy（Python 运行时）
- OkHttp / Room
- Shizuku
- Flipper Zero 固件与 IRDB 红外数据库
- SecLists 密码字典
- Material Design 3 设计规范

## 免责声明

本应用仅供安全研究、教学与**已获得书面授权的**测试使用。使用者应遵守所在地法律法规；任何未经授权的扫描、干扰、劫持、爆破或攻击行为均可能违法，责任由使用者自行承担。项目维护者不对因使用本应用造成的任何直接或间接损失负责。

## 致谢

- 原项目 Dolphy 及其开发者
- Flipper Zero、IRDB、SecLists 等开源社区
- 汉化与定制：HaouML

## License

本仓库中的汉化文本、插件与构建脚本以 MIT 协议发布；原应用及其资源遵循其原始许可证（GNU GPL）。详见 [LICENSE](LICENSE)。

## 更新与发布

- 客户端启动时自动从 GitHub 拉取更新（常规 / 强制）。
- 发布流程与一键脚本见 [docs/RELEASING.md](docs/RELEASING.md)。
- 更新清单：[update.json](update.json)。
