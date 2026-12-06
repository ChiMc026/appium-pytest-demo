# appium_demo

基于 Appium 2 + pytest 的安卓 UI 自动化最小项目。被测对象是安卓计算器，覆盖加法流程。
定位是“合格抓手”：能跑通、能复现、每一行都能解释，不做过度设计。

## 技术栈

- Python 3.12 + Appium-Python-Client 6.7.0
- Appium 2.19.0 + UiAutomator2 驱动 2.45.1
- pytest 9.0.3 + pytest-html（报告）+ pytest-rerunfailures（失败重跑）
- 被测应用：`com.ibox.calculators`（安卓计算器）
- 设备：逍遥模拟器，Android 9，720×1280

## 项目结构

```
appium_demo/
├── conftest.py               # driver 的创建与销毁（session 级 fixture）
├── pages/
│   └── calculator_page.py    # 页面对象：元素定位 + 页面操作
├── tests/
│   └── test_calculator.py    # 用例：参数化加法，只写步骤和断言
├── pytest.ini                # 收集规则、HTML 报告、失败重跑配置
├── requirements.txt          # Python 依赖
└── reports/report.html       # 运行后生成的报告
```

分层原则：元素定位只出现在 pages，用例只调方法不碰定位表达式。

## 环境准备

### 1. Appium 服务端

```powershell
# 需要 Node.js 20+，Appium 是 Node 程序
npm install -g appium@2

# Appium 2 的驱动要单独装，这是和 1.x 最大的区别
appium driver install uiautomator2
appium driver list   # 确认列表里有 uiautomator2
```

### 2. Android SDK 与 Java

- JDK 17（`java -version` 能输出版本）
- Android SDK 至少包含 `platform-tools`（adb）和 `build-tools`（内含 apksigner）
  - 只装 platform-tools 不够：驱动安装手机端 server 时要用 apksigner 校验签名
- 设置 `ANDROID_HOME` 指向 SDK 根目录

本项目机器上的 SDK 根目录是 `C:\develop`，结构如下：

```
C:\develop\
├── platform-tools\adb.exe
└── build-tools\33.0.2\apksigner.jar
```

### 3. Python 依赖

```powershell
pip install -r requirements.txt
```

### 4. 设备

```powershell
adb connect 127.0.0.1:21503
adb devices   # 确认设备在线
```

设备号、包名、启动 Activity 写在 `conftest.py` 里，换设备或换 App 时改这里：

- `udid`：来自 `adb devices`
- `app_package`：来自 `adb shell pm list packages`
- `app_activity`：来自 `adb shell cmd package resolve-activity --brief <包名>`
- `app_wait_activity`：启动后要等到的主界面。计算器有约 4 秒启动页，
  这里必须写主界面全名，写成 `包名.*` 会在启动页就返回，后续定位会失败

## 运行

先启动 Appium server（保持窗口开着）：

```powershell
$env:ANDROID_HOME="C:\develop"; $env:ANDROID_SDK_ROOT="C:\develop"; appium
```

另开一个终端，在项目目录执行：

```powershell
pytest
```

预期输出：

```
tests/test_calculator.py::test_add[8-5-13] PASSED
tests/test_calculator.py::test_add[0-0-0] PASSED
tests/test_calculator.py::test_add[99-1-100] PASSED
3 passed
```

报告生成在 `reports/report.html`，浏览器直接打开。

## pytest.ini 配置说明

```ini
addopts = -v --html=reports/report.html --self-contained-html --reruns 1 --reruns-delay 1
```

- `--html`：报告路径
- `--self-contained-html`：样式和脚本内嵌，单文件可直接分享
- `--reruns 1`：失败后自动重跑，最多 1 次
- `--reruns-delay 1`：重跑前等待 1 秒

报告和重跑都是 pytest 插件能力，只需配置，不需要改用例代码。

## 已知限制

- 单设备，未做多设备并发
- 只覆盖加法，未覆盖其他运算和异常分支
- `0+0=0` 是弱断言：清屏后屏幕本来就是 0，即使没点等号也可能通过
- 未做失败截图自动挂报告
- 未接 CI
- 依赖第三方计算器的 resource-id，App 改版后需要重新核对定位

## Appium 方案 vs 自研裸 ADB 方案

配套的自研裸 ADB 项目（[android-text-automation](https://github.com/ChiMc026/android-text-automation)）是裸 ADB + uiautomator dump 的实现，两者操作同一台设备。

| 维度 | 裸 ADB 版 | Appium 版 |
|---|---|---|
| 通信方式 | 直接 `adb shell input tap` / `uiautomator dump` | HTTP → Appium server → 手机端 uiautomator2 server |
| 元素定位 | 自己解析 XML，按 text 匹配算坐标 | ID / accessibility id / XPath，由驱动查找 |
| 等待机制 | `time.sleep` 死等 | `WebDriverWait` 显式等待，条件满足立刻继续 |
| 手机端依赖 | 无需安装任何组件 | 需要安装并常驻 uiautomator2 server |
| 页面结构获取 | dump 到手机再 pull，可能不完整导致 XML 解析失败 | `page_source` 直接返回 |
| 生态 | 全部自己写 | 直接对接 pytest、报告、重跑等插件 |
| 代码量 | 少，链路短 | 多一层封装，但结构更清晰 |
| 优点 | 轻、快、无额外依赖，适合接 LLM 做动作执行 | 定位抽象统一、等待可靠、工程化生态成熟 |
| 缺点 | 定位脆、等待粗糙、工程能力要自建 | 环境重、链路长、排查问题跨多层 |

结论：裸 ADB 适合作为自研自然语言驱动引擎的执行层；Appium 适合作为标准化 UI 自动化框架的执行层。
两者可以抽象成同一套 Backend 接口的两种实现。
