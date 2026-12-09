#!/usr/bin/env python3
"""实战进化论 · 方法账本计数工具。

用法:
  ledger.py add <账本文件> <方法名> [备注]        # 登记新方法
  ledger.py use <账本文件> <方法名>               # 成功使用一次,计数+1
  ledger.py improve <账本文件> <方法名> <说明>    # 记一笔改进
  ledger.py report <账本文件>                     # 输出可提议升级的方法(>=5次且>=2改)

账本格式(5 列 Markdown 表格):
  | 方法 | 状态 | 计数 | 改进记录 | 备注 |
计数列为整数或「—」(已升级技能不计数);改进记录以「N 次(...)」开头时 N 为改进次数,
否则按其中日期条目数估算。工具只改目标行,不动其它内容。
"""
import re
import sys
from datetime import date


def load(path):
    return open(path, encoding="utf-8").read().splitlines()


def save(path, lines):
    open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")


def split_row(ln):
    if not ln.startswith("|"):
        return None
    cells = [c.strip() for c in ln.strip().strip("|").split("|")]
    if len(cells) != 5:
        return None
    if cells[0] in ("方法", "") or set(cells[0]) <= {"-", " "}:
        return None
    return cells


def join_row(cells):
    return "| " + " | ".join(cells) + " |"


def find_row(lines, name):
    for i, ln in enumerate(lines):
        cells = split_row(ln)
        if cells and cells[0] == name:
            return i, cells
    return None, None


def improve_count(cell):
    m = re.match(r"(\d+)\s*次", cell)
    if m:
        return int(m.group(1))
    if cell in ("—", "-", ""):
        return 0
    return max(1, len(re.findall(r"20\d\d-\d\d-\d\d", cell)))


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    cmd, path = sys.argv[1], sys.argv[2]
    lines = load(path)
    if cmd == "report":
        ready = []
        for ln in lines:
            cells = split_row(ln)
            if not cells:
                continue
            try:
                uses = int(cells[2])
            except ValueError:
                continue
            if uses >= 5 and improve_count(cells[3]) >= 2:
                ready.append(cells[0])
        print("可提议升级:", ", ".join(ready) if ready else "无")
        return 0
    name = sys.argv[3]
    i, cells = find_row(lines, name)
    if cmd == "add":
        if cells:
            print(f"已存在: {name}")
            return 1
        note = sys.argv[4] if len(sys.argv) > 4 else f"{date.today().isoformat()} 登记"
        last = max(j for j, ln in enumerate(lines) if split_row(ln))
        lines.insert(last + 1, join_row([name, "方法", "0", "—", note]))
        save(path, lines)
        print(f"已登记: {name}")
        return 0
    if cells is None:
        print(f"未找到方法: {name}(先 add)")
        return 1
    if cmd == "use":
        try:
            uses = int(cells[2])
        except ValueError:
            print(f"{name} 计数列为「{cells[2]}」,已升级方法不计数")
            return 1
        cells[2] = str(uses + 1)
        lines[i] = join_row(cells)
        save(path, lines)
        print(f"{name}: 计数 {uses + 1}")
        return 0
    if cmd == "improve":
        note = sys.argv[4] if len(sys.argv) > 4 else ""
        n = improve_count(cells[3]) + 1
        entry = f"{date.today().isoformat()}：{note}" if note else date.today().isoformat()
        old = cells[3]
        if old in ("—", "-", ""):
            cells[3] = f"{n} 次（{entry}）"
        else:
            m = re.match(r"\d+\s*次（(.*)）$", old, re.S)
            inner = m.group(1) if m else old
            cells[3] = f"{n} 次（{inner}；{entry}）"
        lines[i] = join_row(cells)
        save(path, lines)
        print(f"{name}: 改进 {n} 次")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
