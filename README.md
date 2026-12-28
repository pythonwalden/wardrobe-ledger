<div align="center">
<img src="assets/banner.png" width="100%" alt="衣橱档案 Wardrobe Ledger：暖燕麦色纸感背景，右侧是两件衣物的档案卡片，左侧大字写着衣橱档案">

# 衣橱档案 · Wardrobe Ledger

**面向个人使用的本地衣物管理工具，提供桌面端和浏览器界面。**

按照片、类别和收纳位置查找衣物。每次登记穿着，系统会累加次数并将该件衣物列入待洗清单。标记洗净后，程序记录清洗日期并重置穿着次数。

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Storage](https://img.shields.io/badge/SQLite-local%20first-3c5c49?style=flat-square&logo=sqlite&logoColor=white)](db.py)
[![Tests](https://img.shields.io/badge/tests-34%20passing-7a9b76?style=flat-square)](tests/)
[![License](https://img.shields.io/badge/license-MIT-b75438?style=flat-square)](LICENSE)

[功能](#它能做什么) · [快速开始](#30-秒开始) · [架构](#一眼看懂架构) · [限制](#诚实的边界) · [AI 说明](#开发方式)

</div>

---

| 全部衣物 | 干净 | 已穿待洗 | 洗涤中 | 需要处理 |
|:---:|:---:|:---:|:---:|:---:|
| 9 | 6 | 2 | 1 | 2 |

## 先看看它长什么样

![衣橱档案的 Web 界面：左侧是类别目录，上方是统计卡片和筛选栏，下方是带衣物插画、位置与清洗状态的卡片。](assets/screenshot.png)

<sub>真实运行的 Web UI。截图使用临时数据库和 9 件**合成衣物**（插画由 Pillow 生成），不包含任何人的真实照片或实际衣物记录。</sub>

## 它解决什么

衣物的类别、颜色、位置和穿洗状态存放在本机 SQLite 数据库，照片单独保存在本地目录。查询可以组合多个条件，例如筛出放在同一收纳箱、需要清洗的浅色衣物。

数据结构和状态转换见 [models.py](models.py)，照片的读写由 [storage.py](storage.py) 处理。

## 它能做什么

- **给每件衣物建档**：名称、照片、类别、子类型、深浅色、位置、状态、上次清洗日期、穿着次数。支持 JPG / PNG / WEBP，单张不超过 10 MB。
- **按当下需要找**：顶部统计卡片可点；可以按名称或位置搜索，也可以组合类别、子类型、深浅色和状态筛选。侧边栏还支持自定义类别和类型。
- **把每天的动作变得很轻**：卡片上的「穿一次」记一次穿着；「开始洗涤」「标记干净」更新状态和日期；位置可以直接在卡片里改。
- **把该处理的放进同一个篮子**：`需要处理` 会汇总已穿待洗的衣服，不需要自己一个个翻。
- **本地运行**：一个 Python 进程、一个 SQLite 文件、一个照片目录。默认只监听 `127.0.0.1`，不上传任何照片。

实现上的几个小选择：

| 位置 | 做了什么 |
|---|---|
| [`web.py`](web.py) | 用标准库 `ThreadingHTTPServer` 提供页面和动作路由；服务端直接生成 HTML/CSS，没有前端构建链。 |
| [`db.py`](db.py) | `ClothingRepository` 封装 SQLite 的建表、查询与统计；衣物、类别、类型都落在同一个本地库。 |
| [`models.py`](models.py) | `ClothingItem` 与状态规则放在一处；穿一次、洗完后的状态变化由这里统一维护。 |
| [`storage.py`](storage.py) | 照片写入用白名单 MIME + 10 MB 限制，文件名随机化；删除前确认路径仍在照片目录内。 |
| [`desktop_app.py`](desktop_app.py) | 可选的 Windows 桌面壳：用 pywebview 打开同一套本地页面，关闭窗口时一并关闭本地服务。 |

## 30 秒开始

**前置条件：** Python 3.10+（本次验证为 3.11.6），Windows 10/11 或任何能运行 Python 的系统。桌面壳还需要 `pywebview` 对应的 WebView2 运行环境。

```powershell
git clone https://github.com/pythonwalden/wardrobe-ledger.git
cd wardrobe-ledger

python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 浏览器模式：打开 http://127.0.0.1:8765
python app.py --data-dir data --port 8765

# 或者独立桌面窗口（Windows）
python desktop_app.py
```

首次打开是空衣橱；截图里的 9 件衣物只是用于截图的临时数据，**没有随仓库发布**。你自己的数据会写到 `data/clothing.db` 和 `data/photos/`。

运行测试：

```powershell
python -B -m unittest discover -s tests -v
# Ran 34 tests ... OK
```

## 一眼看懂架构

```mermaid
flowchart LR
    U["浏览器 / pywebview 窗口"] --> W["web.py · ThreadingHTTPServer"]
    W --> R["db.py · ClothingRepository"]
    R --> S[("data/clothing.db")]
    W --> P["storage.py · data/photos"]
    W --> M["models.py · 衣物与状态"]
```

<details>
<summary><b>目录地图</b>（点开）</summary>

```text
wardrobe-ledger/
├─ app.py                 # 命令行入口：本地 Web 服务
├─ desktop_app.py         # 可选桌面窗口（pywebview）
├─ web.py                 # 页面、筛选、上传与动作路由
├─ db.py                  # SQLite Repository 与统计
├─ models.py              # 衣物模型、状态与分类
├─ storage.py             # 照片保存/删除
├─ tests/                 # 34 个 unittest
├─ assets/                # README 横幅与合成数据截图
├─ requirements.txt
└─ LICENSE
```

</details>

## 测试与数据

- **34 个测试通过**：`python -B -m unittest discover -s tests -v`，2026-12-22 在 Python 3.11.6 上运行。测试覆盖 SQLite 存取、状态变化、Web 筛选/路由、脚本入口，以及「洗涤中」状态文案。
- **测试不碰你的真实数据**：测试使用临时数据库或内存数据；README 的截图使用另外生成的临时演示库。
- **数据都在本机**：SQLite 数据与照片默认位于 `--data-dir` 指定的目录；本仓库 `.gitignore` 忽略 `data/`、`work/`、构建产物和缓存。
- 想备份的话，退出程序后复制整个 `data/` 目录即可；当前没有自动备份或导入导出命令。

## 诚实的边界

- 本地单用户原型，默认只绑定本机；**没有登录鉴权、云同步、多人协作或手机 App**。
- **没有 AI 图像识别**：衣物的名称、类别和颜色都需要手动填写。
- `需要洗涤` 目前对所有 `已穿待洗` 的衣物都会出现；数据库里虽然保留了 `reminder_threshold` 字段，但阈值/提醒调度还没有真正接入。不要把它当作「按天数自动提醒」来用。
- 照片格式只按上传时声明的 MIME 类型、扩展名和大小做白名单校验，没有解码内容或做病毒扫描；只导入自己信任的图片。
- 没有自动备份、导入导出、撤销历史或回收站；删除衣物会同时删除它的照片文件。
- 功能是围绕个人宿舍衣物记录做的，没有针对成百上千件衣物或高并发场景设计。
- 桌面壳依赖 Windows WebView2；如果窗口启动失败，可先直接用 `python app.py` 的浏览器模式。

## 开发方式

> **本项目为个人作品。开发过程使用 AI 编程助手辅助编码；产品本身不包含 LLM 功能，运行时不会调用外部模型或需要任何 API Key。**

源码和 34 个测试都在这里，功能与限制可以直接对照代码验证。截图、横幅中的衣物图形与插画均由项目自行生成，不来自真实衣物或第三方 UI 素材。

## License

[MIT](LICENSE) © 2026 pythonwalden

如果你也用 Python 做些解决自己小麻烦的东西，欢迎拿走这份代码，改成适合你宿舍/衣柜的版本。
