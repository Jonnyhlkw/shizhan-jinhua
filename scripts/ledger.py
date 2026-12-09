#!/usr/bin/env python3
"""实战进化论 · 方法账本计数工具。

用法:
  ledger.py add <账本文件> <方法名>           # 登记新方法
  ledger.py use <账本文件> <方法名>           # 成功使用一次,计数+1
  ledger.py improve <账本文件> <方法名> <说明>  # 记一笔改进
  ledger.py report <账本文件>                 # 输出可提议升级的方法(>=5次且>=2改)

账本是 Markdown 表格,本工具只改表格行与改进记录区,不动其它内容。
"""
import re
import sys
from datetime import date

ROW = re.compile(r"^\| (.+?) \| (\S+) \| (\d+) \| (\d+) \| (.+?) \|$")


def load(path):
    return open(path, encoding="utf-8").read().splitlines()


def save(path, lines):
    open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")


def find_row(lines, name):
    for i, ln in enumerate(lines):
        m = ROW.match(ln)
        if m and m.group(1).strip() == name:
            return i, m
    return None, None


def status(uses, improves):
    if uses >= 5 and improves >= 2:
        return "可提议升级"
    return "在役"


def rewrite(lines, i, m, uses, improves):
    lines[i] = f"| {m.group(1).strip()} | {m.group(2)} | {uses} | {improves} | {status(uses, improves)} |"


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    cmd, path = sys.argv[1], sys.argv[2]
    lines = load(path)
    if cmd == "report":
        ready = []
        for ln in lines:
            m = ROW.match(ln)
            if m and int(m.group(3)) >= 5 and int(m.group(4)) >= 2:
                ready.append(m.group(1).strip())
        print("可提议升级:", ", ".join(ready) if ready else "无")
        return 0
    name = sys.argv[3]
    i, m = find_row(lines, name)
    if cmd == "add":
        if m:
            print(f"已存在: {name}")
            return 1
        # insert after last table row
        last = max(j for j, ln in enumerate(lines) if ROW.match(ln))
        lines.insert(last + 1, f"| {name} | {date.today().isoformat()} | 0 | 0 | 在役 |")
        save(path, lines)
        print(f"已登记: {name}")
        return 0
    if not m:
        print(f"账本里没有这个方法: {name}（先用 add 登记）")
        return 1
    uses, improves = int(m.group(3)), int(m.group(4))
    if cmd == "use":
        uses += 1
        rewrite(lines, i, m, uses, improves)
        save(path, lines)
        print(f"{name}: 使用 {uses} 次,改进 {improves} 次 → {status(uses, improves)}")
        return 0
    if cmd == "improve":
        note = " ".join(sys.argv[4:]) or "（未写说明）"
        improves += 1
        rewrite(lines, i, m, uses, improves)
        marker = "## 改进记录"
        idx = lines.index(marker) if marker in lines else len(lines) - 1
        lines.insert(idx + 1, f"- {date.today().isoformat()} {name}：{note}")
        save(path, lines)
        print(f"{name}: 使用 {uses} 次,改进 {improves} 次 → {status(uses, improves)}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
