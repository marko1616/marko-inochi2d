# 用 cli.py 从头构建

**只想使用模型？** 构建一次后，`dist/preview.html` 可以单独复制到别处或离线打开，`dist/peach13.inp` 也可以单独取走。运行模型不需要 Python。教程中的“项目根目录”是含 `cli.py` 和隐藏 `.git` 的文件夹，不是 `source/`。

### 第一次

1. 准备标准 64 位 CPython 3.13（非 free-threaded），带标准库 `venv`。本项目锁定了 Linux x86-64、Windows x64 对应 wheel；以 Linux 为实测平台，不把 Windows 依赖记录当成 Windows 实机验证。
2. 在该目录的终端启动 **`python cli.py`**（Linux 的解释器也可能叫 `python3`）。先看即将创建的目录和联网提示；同意后，启动器在 **.peach-runtime/** 下准备私有环境，校验固定版本的 pip wheel、只安装带 SHA-256 锁的二进制依赖。首次通常需要访问 PyPI 和其文件站；不安装系统包，不要求管理员权限，不会上传模型。
3. 在菜单选 **Build and verify Peach 13**。首次可接受默认的 `dist/`；目标目录须尚不存在。确认后构建器在临时副本中运行，校验完成再交出 HTML 和 INP。看到两个哈希都匹配才是正式版构建成功。
4. 双击 HTML。要重新核对而不是再造一份，选 **Verify existing output**；只读校验允许目录已存在。已有私有环境能重复使用，普通构建和校验不需要联网。

### 非交互入口与修改画稿

| 入口（cli.py 参数） | 行为 |
|---|---|
| `--help` | 显示入口；未安装环境也能查看 |
| `setup` | 明确准备此项目的私有环境 |
| `build` / `verify` | 分别构建或核对正式版的两个文件 |
| `build --output PATH` | 交付到另一个**新目录**，父目录须存在；相对路径以项目根目录为准 |
| `build --modified --output PATH` / `verify --modified --output PATH` | 供改画和开发使用。检查原生结构与网页内嵌模型一致，不会冒充字节相同的正式版 |

把 `peach_cli/`、`requirements.lock`、`source/` 与启动器放在一起；不要单独复制启动器。依赖种类包括 NumPy/SciPy、Pillow、OpenCV headless、resvg 与界面库 Typer / Questionary / Rich。锁文件、系统 CPython 与底层压缩实现都会影响逐字节复现；不要在报告正式构建时改走 `--modified` 绕过差异。

### 恢复与验证

- **首次安装中止**：已识别的私有目录可重试 setup；遇到同名未知目录会拒绝。先检查归属，再用文件管理器将冲突目录另存，不要删除无关数据。
- **已有 dist**：想核对就选 Verify；想再构建就取另一个名字。构建或验签不需要 GitHub 身份。
- **模型校验失败**：保留失败证据，核对源码提交与依赖。正式值：HTML `d7654af7b0905f8d07e04d2dc6a98963c1690640dba0f42ef049308d2ca8f0db`；INP `19abe1f76f3609ca7b6298ccc4c90db6cddb0d464b89fca441356629b814d3fe`。
- **回归工具**：`tests/` 是启动器与构建边界的单元测试。`tools/check_mesh.py` 读生成的 INP，检查头向网格；`tools/verify_history.py` 检查提交和见证签名，`tools/check_imports.py` 对照历史映射验文件。签名通过不替代实际构建和浏览器复测。

浏览器回归工具 `tools/browser_qa.cjs` 是可选的维护工具，不随 Python 启动器下载浏览器。需要 Node.js、Playwright Core 与兼容的 Chromium；传入参数依次是预览 HTML、对应 INP、专用测试输出目录、可选的第五轮试镜 HTML。环境变量 `CHROME` 可指定浏览器，`PLAYWRIGHT_CORE` 可指定现有模块位置。只在空的测试输出目录中运行，它会生成或替换固定名称的截图和结果 JSON。测试以禁网浏览器上下文检查，完整视觉复核另见[制作与验收](authoring-and-qa.md)。
