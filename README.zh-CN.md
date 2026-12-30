<div align="center">

<img src="assets/banner.zh-CN.svg" alt="FieldPresenceForge · 两条响应中的三处错误与相应 JSON Pointer 位置" width="100%">

**用 JSON Pointer 定位嵌套响应中的缺失键、空数组、空字符串和意外字段。**

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/FieldPresenceForge/actions/workflows/ci.yml)

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

</div>

字段存在时，值仍可能为空。可要求数组至少包含一项、限制名称长度，并在禁止额外字段的对象内找出错拼的键。

## 一分钟上手 · 必填数组仍可能为空

响应 `{"items":[]}` 提供了所有顶层必填字段。为 `items` 设置 `"minItems":1`，为每个名称设置 `"minLength":1`，即可发现空数组和空字符串。

在仓库根目录使用 Python 3.11+，无需安装。

```bash
python fieldpresenceforge.py examples/nonempty_fields.json --json
```

[完整输入](examples/nonempty_fields.json) · [完整报告](examples/nonempty_fields.report.json) · 退出码 `1` · `details.outputs[0].errors`

```json
[{"path": "/items", "reason": "minItems", "limit": 1, "actual": 0}]
```

数组的 `minItems` 和 `maxItems` 按元素计数。字符串的 `minLength` 和 `maxLength` 按 Unicode 码点计数，空白也计入。上下限均为非负整数，包含边界。对象设置 `additionalProperties:false` 后会标出未声明的键。默认允许额外字段，仅支持布尔形式。错误路径对应原始数据，字段名按指针规则转义。

<img src="assets/demo.zh-CN.svg" alt="nonempty_fields.json 的终端结果及退出码 1" width="100%">

## 为什么用 FieldPresenceForge

- 嵌套项缺少名称。
- 必填字符串变成空值。
- 数组元素类型与约定不符。

<img src="assets/concept.zh-CN.svg" alt="两条响应中的三处错误与相应 JSON Pointer 位置" width="100%">

`note/id` 中的斜杠属于**同一个键名**。报告将它编码为 `note~1id`，因此指针仍会指向数组第 0 项中的意外字段。

## 快速开始

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python fieldpresenceforge.py examples/clean.json
python -m pip install .
fieldpresenceforge examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
fieldpresenceforge examples/flagged.json
```

## 工作原理

先列出模式中的必需路径，数组元素位置用 `*` 表示。按输出分别报告字段缺失、类型错误或约束不满足的情况。错误路径采用 JSON Pointer 转义及具体数组下标。

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

```python
import json
from pathlib import Path
from fieldpresenceforge import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["outputs"][0]["value"]["items"][0] = {}
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

预期摘要

```json
{
  "outputs": 1,
  "required_patterns": 2,
  "violations": 1
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
fieldpresenceforge examples/clean.json --json > report.json
```

## 输入与输出

`schema` 的每个节点都要显式指定 `type`，可选 `object`、`array`、`string`、`number`、`integer`、`boolean` 或 `null`。对象的 `required` 只能列出 `properties` 中已声明且不重复的字段名。数组需提供 `items`。从根节点算起最多向下嵌套 40 层。非空列表 `outputs` 中每项含唯一非空字符串 `id` 和 JSON 值 `value`。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `schema` | 对象 (3) | 对象 (3) |
| `outputs` | 数组 (1) | 数组 (1) |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `outputs` | `1` | `1` |
| `required_patterns` | `2` | `2` |
| `violations` | `0` | `2` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
fieldpresenceforge [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

没有小数部分的有限数值（包括 `1.0`）满足 `integer`，布尔值不满足。`additionalProperties` 仅支持布尔值。未支持的关键字会被拒绝。若需引用、组合、模式匹配或条件规则，请用完整校验器。

## 开发验证

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，零运行依赖，版本 0.1.0，Ruff 0.17.8，0BSD" height="22">

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
