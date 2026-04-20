# AI 代码风格与规范控制指南

## AI 生成代码的质量

AI 写的代码通常是"合理的"，但不等于"最佳实践"：

- 倾向于写能跑的代码，不一定是最优的
- 可能过度设计（加不需要的抽象）或设计不足
- 对项目特定的约定不了解（除非你告诉它）

## Python 默认风格

AI 默认会写比较 Pythonic 的代码：

- 列表推导代替显式循环
- 上下文管理器（`with` 语句）
- f-string 格式化
- Type hints

但不会严格遵循某个特定规范，风格可能不一致。

## 控制代码风格的三层方法

### 第一层：Linter + Formatter（自动化强制执行）

Python 社区的事实标准是 ruff，集 linter + formatter 于一体，替代 flake8/black/isort。

```bash
pip install ruff
```

在 `pyproject.toml` 里配规则：

```toml
[tool.ruff]
line-length = 88

[tool.ruff.lint]
select = ["E", "F", "I", "N", "UP"]
```

TypeScript 使用 ESLint + Prettier：

```bash
npm install -D eslint prettier
```

### 第二层：CLAUDE.md 写明规范（告诉 AI）

在 `CLAUDE.md` 里加入项目特定的风格约定：

```markdown
## Code Style
- Python: follow ruff defaults, Google docstring style
- Use type hints for all function signatures
- Prefer dataclass over plain dict for structured data
```

AI 每次对话都会读 CLAUDE.md，比装 skill 更直接。

### 第三层：Pre-commit hooks（最后防线）

commit 时自动检查，不合规就拦截：

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.8.0
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
```

安装：

```bash
pip install pre-commit
pre-commit install
```

## 各方式对比

| 方式 | 可靠性 | 适合场景 |
|---|---|---|
| Linter + Formatter | 最高，自动强制 | 所有项目必备 |
| CLAUDE.md 写规范 | 高，AI 会遵守 | 项目特定的约定 |
| Style skill/plugin | 中等 | 锦上添花 |
| 口头告诉 AI | 低，下次对话就忘了 | 临时需求 |

## 结论

不需要专门安装 style skill。正确的做法是：

1. 项目加 **ruff**（Python）/ **ESLint + Prettier**（TypeScript）
2. 配 **pre-commit hook**
3. 在 **CLAUDE.md** 里写明风格偏好

工具强制 > AI 自觉。三层下来，不管是 AI 还是人写的代码，风格都会一致。

## 参考：Java 对比

Java 生态中阿里巴巴 Java 开发手册是著名的规范。Python 生态中对应的是：

- **PEP 8** — Python 官方风格指南（相当于 Java 的 Code Conventions）
- **Google Python Style Guide** — Google 的 Python 规范（类似阿里规范的定位）
- **ruff** — 自动执行工具（类似 Java 的 Checkstyle / SpotBugs）
