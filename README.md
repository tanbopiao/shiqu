# 石渠·藏书阁（shiqu）· v1

> 藏书阁：上架编目、借出归还、逾期稽查、按题按类检索。

铭文：石渠秘阁，图籍攸归。

- 纯标准库实现，零第三方依赖。
- 行为测试：`python -m pytest shiqu/tests -q` 或 `python -m unittest discover -s shiqu/tests`。
- 自检：`python -m shiqu`。


---

## 原占位页存档（保留原说明页）

### GitHub 原页

<!-- mcp-name: io.github.tanbopiao/shiqu -->

[![Listed on mcpservers.org](https://mcpservers.org/badge.svg)](https://mcpservers.org/servers/tanbopiao/shiqu)

# 石渠 shiqu —— 智能体项目记忆库 MCP server

> 铭文：**藏之名山，传之其人**。出自司马迁《报任安书》。
> 石渠阁为汉代皇家藏书之所，对应「项目记忆库」：把项目的文档、决策、笔记藏进一个目录，随取随用。

> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
一个纯标准库、单文件、零第三方依赖的 MCP server：把任意目录变成智能体的项目记忆库，
按「项目 / 文件」两级结构读写 `.md` / `.txt` / `.json` 记忆文件。

## 功能

五个核心工具：

- `list_projects`：列出记忆库中的全部项目（目录）；
- `list_project_files`：列出指定项目下的全部记忆文件；
- `read_file`：读取项目下某个记忆文件的全文；
- `write_file`：新建或覆盖记忆文件（仅 `.md` / `.txt` / `.json`）；
- `update_file`：更新已存在的记忆文件（不存在则报错，避免误建）。

安全设计：所有路径先 `realpath` 再校验必须落在根目录内，
符号链接逃逸与 `../` 穿越一律拒绝（修复上游 issue #40）。

## 用法

```bash
python3 shiqu.py --root /path/to/memory-bank
# 默认根目录取环境变量 SHIQU_ROOT，再退到 ./memory-bank
```

### MCP 客户端配置示例

```json
{
  "mcpServers": {
    "shiqu": {
      "command": "python3",
      "args": ["/path/to/shiqu.py", "--root", "/path/to/memory-bank"]
    }
  }
}
```

## 与上游的取舍

上游 [alioshr/memory-bank-mcp](https://github.com/alioshr/memory-bank-mcp)（MIT）为
TypeScript + MCP SDK + fs-extra，分层约 1415 行。本算子的取舍：

| 维度 | 上游 | 本算子 |
| --- | --- | --- |
| 规模 | TypeScript，分层 1415 行 | 单文件约 200 行 |
| 依赖 | MCP SDK、fs-extra、zod | 零依赖，纯标准库 |
| 结构 | 类分层、协议抽象、zod 校验 | 砍掉；保留项目/文件两级结构与五个读写工具 |
| 安全 | 存在符号链接逃逸（issue #40） | realpath 校验，穿越与逃逸一律拒绝 |

修复上游 issue [#40](https://github.com/alioshr/memory-bank-mcp/issues/40)：
路径拼接后先 `realpath` 再校验必须仍在根目录内，杜绝符号链接逃逸与目录穿越。

## 边界（如实声明）

- 记忆库只收文本类文件（`.md` / `.txt` / `.json`），不收二进制；
- 单进程顺序读写，无文件锁；多个 MCP 客户端同时写同一根目录时请自行协调；
- 无内置全文检索，按项目名与文件名定位。

## 致谢与理念

- 上游项目：[alioshr/memory-bank-mcp](https://github.com/alioshr/memory-bank-mcp)（MIT License），感谢其开源探索；
- 本算子为**独立重写、无代码血缘**：未复制上游任何代码，仅借鉴其公开文档中的功能语义与已知问题；
- 复刻哲学：轻量化——单文件、零依赖、纯标准库，把一个功能做对、做小、可审计；
- 铭文出处：司马迁《报任安书》。

## License

MIT © tanbopiao


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is shiqu?**
石渠 shiqu —— 智能体项目记忆库 MCP server (shiqu) — 一个纯标准库、单文件、零第三方依赖的 MCP server：把任意目录变成智能体的项目记忆库， 按「项目 / 文件」两级结构读写 .md / .txt / .json 记忆文件。. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.

<!-- ECOSYSTEM:START -->
---
**生态导航**：本作品属于 [元枢工具货架](https://github.com/tanbopiao)（32 件 MCP，自动聚合）。
同门：[tanze](https://github.com/tanbopiao/tanze)（深研） · [pialuo](https://github.com/tanbopiao/pialuo)（网页提取） · [wengu](https://github.com/tanbopiao/wengu)（跨会话记忆） · [jiwei](https://github.com/tanbopiao/jiwei)（像素特效） · [constraint-runtime](https://github.com/tanbopiao/constraint-runtime)（约束治理） · [agent-eval-engine](https://github.com/tanbopiao/agent-eval-engine)（可验证评测） · [全部作品](https://github.com/tanbopiao)
<!-- ECOSYSTEM:END -->

## Agent 一键接入

```bash
python3 shiqu.py --root /path/to/memory-bank
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)