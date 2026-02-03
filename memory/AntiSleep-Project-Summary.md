# Anti-Sleep for macOS - 项目总结

## 📋 项目概况

**项目名称**: Anti-Sleep  
**类型**: macOS 原生应用  
**功能**: 防止 MacBook 在盒盖时进入休眠状态  
**技术栈**: SwiftUI + Swift + AppKit  
**系统要求**: macOS 12.0+ (支持 Intel 和 Apple Silicon)  
**版本**: 1.0.0  
**GitHub**: https://github.com/kris2600/AntiSleep (私有仓库)

---

## ✨ 核心功能

### 已实现功能
- [x] **防休眠控制** - 一键开启/关闭，使用 `caffeinate` 系统命令
- [x] **定时关闭** - 预设 30分钟~8小时，支持自定义时长
- [x] **电源状态监测** - 显示电源/电池供电状态和电量
- [x] **电池保护** - 低电量自动关闭（可设置阈值）
- [x] **使用统计** - 总计/今日/本周/本月运行时长
- [x] **7种主题配色** - 经典紫蓝、深海蓝、日落橙、森林绿、午夜黑、樱桃粉、奢华金
- [x] **白色背景开关** - 可选主题色或纯白背景
- [x] **外观模式** - 跟随系统/浅色/深色
- [x] **菜单栏控制** - 顶部状态栏快速操作
- [x] **开机自动启动** - 使用 LaunchAgent
- [x] **系统通知** - 操作反馈
- [x] **VIP 标识** - 付费用户显示专属标识
- [x] **检查更新** - 内置更新检查页面

### 内购项目（模拟实现）
- 专业版 ¥18.00 - 解锁全部主题
- 主题包 ¥6.00 - 解锁全部 7 种主题

---

## 📁 项目结构

```
~/Desktop/AntiSleep/
├── AntiSleep.xcodeproj/          # Xcode 项目文件
├── AntiSleep/                    # 源代码目录
│   ├── AntiSleepApp.swift        # 应用入口 + 菜单栏管理
│   ├── ContentView.swift         # 主界面
│   ├── AntiSleepManager.swift    # 核心防休眠功能
│   ├── ThemeManager.swift        # 主题管理
│   ├── ThemePickerView.swift     # 主题选择器
│   ├── TimerManager.swift        # 定时器管理
│   ├── BatteryManager.swift      # 电池监测
│   ├── StatsManager.swift        # 使用统计
│   ├── StoreManager.swift        # 内购管理
│   ├── SettingsViews.swift       # 设置页面
│   ├── StatsView.swift           # 统计页面
│   ├── StoreView.swift           # 商店页面
│   ├── StatusBarView.swift       # 菜单栏弹窗
│   ├── LaunchAgentManager.swift  # 开机自启
│   ├── NotificationManager.swift # 系统通知
│   ├── Assets.xcassets/          # 图标资源
│   ├── Info.plist               # 应用配置
│   └── AntiSleep.entitlements   # 权限配置（关闭沙盒）
├── scripts/                      # 脚本工具
│   ├── build.sh                 # 构建脚本
│   ├── create-dmg.sh            # 打包 DMG
│   ├── install.sh               # 一键安装
│   ├── refresh-launchpad.sh     # 刷新 Launchpad
│   ├── add-to-dock.sh           # 添加到 Dock
│   ├── generate_icons.sh        # 生成图标
│   └── sign-and-notarize.sh     # 签名公证
├── build.sh                      # 主构建脚本
├── run.sh                        # 快速运行
├── install.sh                    # 安装脚本
├── README.md                     # 项目文档
├── .gitignore                    # Git 忽略配置
└── AntiSleep-1.0.0.dmg          # 分发包（876KB）
```

---

## 🔧 技术实现细节

### 核心命令
```swift
// 防休眠实现
let process = Process()
process.executableURL = URL(fileURLWithPath: "/usr/bin/caffeinate")
process.arguments = ["-d", "-i", "-s", "-u"]  // 显示器+空闲+系统睡眠+用户活动
```

### 异步初始化（解决崩溃问题）
```swift
private init() {
    Task {
        await initializeState()  // 后台线程检查状态
    }
}
```

### 主题系统
- 7 种预设主题，每种包含：主色、次色、强调色、背景色、卡片背景色、文本色
- 支持白色背景开关
- VIP 用户显示专属标识

---

## 🚀 构建和分发

### 构建命令
```bash
cd ~/Desktop/AntiSleep
./build.sh
```

### 创建 DMG
```bash
./scripts/create-dmg.sh
```

### 安装应用
```bash
# 方法 1: 一键安装
./install.sh

# 方法 2: 手动安装后刷新
./scripts/refresh-launchpad.sh
```

### 输出文件
- 应用: `build/Build/Products/Release/AntiSleep.app` (1.3MB)
- 分发包: `AntiSleep-1.0.0.dmg` (876KB)

---

## ⚠️ 已知限制

### App Store 不兼容
- **必须关闭 App Sandbox** 才能执行 `caffeinate`
- App Store 强制要求开启 Sandbox
- **无法上架 App Store**

### 推荐分发方式
1. GitHub Releases（当前使用）
2. 自建网站
3. Setapp 平台
4. 直接分享 DMG

---

## 📝 重要说明

### 首次安装后 Launchpad 不显示
需要刷新 Launch Services 数据库：
```bash
./scripts/refresh-launchpad.sh
```

### 深色模式字体颜色
已修复：使用 `.primary` 和 `.secondary` 系统颜色自动适配

### 电源状态检测
使用 `pmset -g batt` 命令检测，解析 "AC Power" 或 "Battery Power"

---

## 🎯 当前状态

- [x] 功能开发完成
- [x] 测试稳定
- [x] 已上传 GitHub 私有仓库
- [x] DMG 分发包已创建
- [ ] 签名和公证（需要 Apple Developer 账号）
- [ ] 实际分发

---

## 🔗 相关文件位置

- **项目目录**: `~/Desktop/AntiSleep/`
- **GitHub 仓库**: https://github.com/kris2600/AntiSleep
- **分发包**: `~/Desktop/AntiSleep/AntiSleep-1.0.0.dmg`
- **构建输出**: `~/Desktop/AntiSleep/build/Build/Products/Release/AntiSleep.app`

---

## 💡 下次继续开发时的建议

1. **读取项目**: `cd ~/Desktop/AntiSleep && git pull`
2. **打开 Xcode**: `open AntiSleep.xcodeproj`
3. **构建运行**: `./build.sh && open build/Build/Products/Release/AntiSleep.app`

如需签名分发，运行：
```bash
./scripts/sign-and-notarize.sh
```

---

*记录时间: 2026-02-02*  
*项目完成状态: 功能完成，待分发*