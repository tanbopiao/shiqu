#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""石渠 shiqu —— 智能体项目记忆库 MCP server（轻量复刻自 alioshr/memory-bank-mcp）。

铭文：藏之名山，传之其人（司马迁《报任安书》）。石渠阁为汉代皇家藏书之所，
对应「项目记忆库」：把项目的文档、决策、笔记藏进一个目录，随取随用。
独立重写、无代码血缘；纯标准库单文件，零第三方依赖。

与上游取舍：
- 上游 TypeScript + MCP SDK + fs-extra，分层 1415 行；本算子单文件约 200 行，功能对齐五个核心工具；
- 修复上游 issue #40：所有路径先 realpath 再校验必须落在根目录内，
  符号链接逃逸与 ../ 穿越一律拒绝；
- 砍掉：类分层、协议抽象、zod 校验；保留：项目/文件两级结构与五个读写工具。

用法：
  python3 shiqu.py --root /path/to/memory-bank
  # 默认根目录取环境变量 SHIQU_ROOT，再退到 ./memory-bank
MCP stdio 协议（JSON-RPC 2.0）：initialize → tools/list → tools/call。
"""

import argparse
import json
import os
import sys

MCP_VERSION = "1.0"
SERVER_NAME = "shiqu"
ALLOWED_EXT = (".md", ".txt", ".json")  # 记忆库只收文本类文件，防二进制滥用


class Vault:
    def __init__(self, root):
        self.root = os.path.realpath(os.path.expanduser(root))
        os.makedirs(self.root, exist_ok=True)

    def _safe(self, project, name=None):
        """realpath 校验：拼接后必须仍在根目录内，拒绝穿越与符号链接逃逸。"""
        rel = os.path.join(self.root, project) if name is None else os.path.join(self.root, project, name)
        real = os.path.realpath(rel)
        if real != self.root and not real.startswith(self.root + os.sep):
            raise ValueError(f"path escapes vault root: {project}" + (f"/{name}" if name else ""))
        return real

    def list_projects(self):
        return sorted(d for d in os.listdir(self.root)
                      if os.path.isdir(os.path.join(self.root, d)) and not d.startswith("."))

    def list_files(self, project):
        pdir = self._safe(project)
        if not os.path.isdir(pdir):
            return []
        return sorted(f for f in os.listdir(pdir)
                      if os.path.isfile(os.path.join(pdir, f)) and not f.startswith("."))

    def read(self, project, name):
        path = self._safe(project, name)
        if not os.path.isfile(path):
            raise FileNotFoundError(f"{project}/{name} not found")
        with open(path, "r", encoding="utf-8") as fh:
            return fh.read()

    def write(self, project, name, content):
        if not name.endswith(ALLOWED_EXT):
            raise ValueError(f"only {ALLOWED_EXT} allowed, got: {name}")
        path = self._safe(project, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        existed = os.path.exists(path)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
        return {"written": f"{project}/{name}", "bytes": len(content.encode("utf-8")), "existed": existed}

    def update(self, project, name, content):
        """update_file：存在则覆盖（上游同语义），不存在报错，避免误建。"""
        path = self._safe(project, name)
        if not os.path.isfile(path):
            raise FileNotFoundError(f"{project}/{name} not found; use write_file to create")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
        return {"updated": f"{project}/{name}", "bytes": len(content.encode("utf-8"))}


TOOLS = [
    {"name": "list_projects", "description": "列出记忆库中的全部项目（目录）",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "list_project_files", "description": "列出指定项目下的全部记忆文件",
     "inputSchema": {"type": "object", "properties": {
         "project": {"type": "string", "description": "项目名（目录名）"}}, "required": ["project"]}},
    {"name": "read_file", "description": "读取项目下某个记忆文件的全文",
     "inputSchema": {"type": "object", "properties": {
         "project": {"type": "string"}, "name": {"type": "string"}}, "required": ["project", "name"]}},
    {"name": "write_file", "description": "新建或覆盖记忆文件（仅 .md/.txt/.json）",
     "inputSchema": {"type": "object", "properties": {
         "project": {"type": "string"}, "name": {"type": "string"},
         "content": {"type": "string"}}, "required": ["project", "name", "content"]}},
    {"name": "update_file", "description": "更新已存在的记忆文件（不存在则报错）",
     "inputSchema": {"type": "object", "properties": {
         "project": {"type": "string"}, "name": {"type": "string"},
         "content": {"type": "string"}}, "required": ["project", "name", "content"]}},
]


def dispatch(vault, name, args):
    if name == "list_projects":
        return vault.list_projects()
    if name == "list_project_files":
        return vault.list_files(args["project"])
    if name == "read_file":
        return vault.read(args["project"], args["name"])
    if name == "write_file":
        return vault.write(args["project"], args["name"], args["content"])
    if name == "update_file":
        return vault.update(args["project"], args["name"], args["content"])
    raise KeyError(f"unknown tool: {name}")


def mcp_serve(vault):
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        method = req.get("method", "")
        rid = req.get("id")
        result = None
        if method == "initialize":
            result = {
                "protocolVersion": req.get("params", {}).get("protocolVersion", "2024-11-05"),
                "capabilities": {"tools": {}},
                "serverInfo": {"name": SERVER_NAME, "version": MCP_VERSION},
            }
        elif method == "tools/list":
            result = {"tools": TOOLS}
        elif method == "tools/call":
            name = req.get("params", {}).get("name")
            args = req.get("params", {}).get("arguments", {}) or {}
            try:
                out = dispatch(vault, name, args)
                result = {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False)}]}
            except (ValueError, FileNotFoundError, KeyError) as exc:
                result = {"content": [{"type": "text", "text": str(exc)}], "isError": True}
        elif method in ("ping",):
            result = {}
        elif method == "notifications/initialized":
            continue
        if rid is not None:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": rid, "result": result}, ensure_ascii=False) + "\n")
            sys.stdout.flush()


def main():
    ap = argparse.ArgumentParser(description="石渠 shiqu：智能体项目记忆库 MCP server")
    ap.add_argument("--root", default=os.environ.get("SHIQU_ROOT", "./memory-bank"),
                    help="记忆库根目录（默认 SHIQU_ROOT 或 ./memory-bank）")
    args = ap.parse_args()
    vault = Vault(args.root)
    sys.stderr.write(f"shiqu: vault at {vault.root}\n")
    mcp_serve(vault)


if __name__ == "__main__":
    main()
