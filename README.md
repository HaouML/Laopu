# 老普 · Laopu

> Dolphy 汉化增强版 · 面向安全研究者与无线电爱好者的 Android 移动渗透测试工具箱  
> **仅供学习、研究与已授权测试使用**

![icon](icon.png)

[![Release](https://img.shields.io/github/v/release/HaouML/Laopu?label=release&color=blue)](https://github.com/HaouML/Laopu/releases)
[![License: CC BY-NC 4.0](https://img.shields.io/badge/license-CC%20BY--NC%204.0-lightgrey)](https://creativecommons.org/licenses/by-nc/4.0/)
[![Platform](https://img.shields.io/badge/platform-Android%208.0%2B-green)](https://www.android.com/)

---

## 简介

老普基于 **Dolphy** 深度汉化与功能增强，保留原版的红外、BLE、NFC、Wi‑Fi 与局域网测试能力，并加入了插件商店、密码字典、漏洞扫描、反入侵监测、Root 工具与自动更新通道。

- 默认中文，首页即功能磁贴大厅
- 内置插件商店与 Wi‑Fi 爆破字典（多镜像、免 VPN）
- 漏洞扫描：局域网 / 路由器网关 / Wi‑Fi / 蓝牙
- Root 工具：Root 增强、临时 Root 评估（不含漏洞利用代码）
- 协议强制阅读、独立关于页、CC BY‑NC 4.0 授权
- 稳定版 / 测试版双通道更新，强制更新独立通道

## 功能

| 模块 | 说明 |
| --- | --- |
| 红外 | Flipper‑IRDB 遥控库、万能遥控器、红外干扰 |
| 蓝牙 | BLE 广播轰炸、配对轰炸、音频劫持、HID 键盘、NRF 扫描、干扰器 |
| Wi‑Fi | 网络扫描、DoS、密码爆破、密码字典导入 |
| 网络 | 局域网扫描、SmartTV 投屏、漏洞扫描、反入侵监测 |
| 插件 | GitHub 插件商店、插件安全扫描、Wi‑Fi 字典插件 |
| Root | Root 增强、临时 Root 评估（三层安全确认） |

## 更新通道

- **稳定版（stable）**：正式发布，默认通道
- **测试版（beta）**：版本号带 `beta` 后缀，功能更早但不保证稳定
- **强制通道（forced）**：独立于前两者，检测到即强制更新

在「设置 → 关于老普 → 更新」中切换稳定版 / 测试版。

## 安装

1. 从 [Releases](https://github.com/HaouML/Laopu/releases) 下载最新 APK
2. 卸载旧版（签名不同）后安装
3. 首次启动阅读并同意用户协议

## 构建

```bash
python build_java.py                     # 编译 Java 扩展并生成 classes4.dex
java -jar apktool3.jar b -f decoded3 -o out.apk
python inject_dex.py out.apk java_dex/classes.dex out2.apk
zipalign -p -f 4 out2.apk out_aligned.apk
java -cp ... SignApk3 out_aligned.apk out_signed.apk
```

## 发布更新

见 [docs/RELEASING.md](docs/RELEASING.md)，或使用本地图形工具 `tools/LaopuPublisher.pyw`：
选择 APK → 自动读取版本号 → 选择通道 / 强制更新 → 发布（自动建 Release、上传资产、写入 `update.json`）。

## 用户协议

本项目的原创界面文案、文档与构建脚本采用 **CC BY‑NC 4.0** 授权；上游开源组件遵循各自许可。  
协议全文见 [`agreement.json`](agreement.json)，应用内与仓库保持同步。

## 免责声明

本项目仅用于合法的安全研究、教学与授权测试。使用者需对自己的一切行为负责，严禁用于未授权目标。
