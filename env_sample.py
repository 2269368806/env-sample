#!/usr/bin/env python3
"""从 .env 生成一份能提交的 .env.example。值换成占位，键留下来。"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SECRET_KEYS = ("password", "secret", "token", "key", "dsn", "url", "uri", "private")


def placeholder(key: str) -> str:
    lowered = key.lower()
    if any(word in lowered for word in ("password", "secret", "token", "private", "key")):
        return "换成你自己的，不要提交真值"
    if any(word in lowered for word in ("port",)):
        return "5432"
    if any(word in lowered for word in ("host",)):
        return "127.0.0.1"
    if any(word in lowered for word in ("user", "name")):
        return "your-name"
    if any(word in lowered for word in ("url", "uri", "dsn")):
        return "https://example.com"
    return ""


def convert(text: str) -> str:
    lines = []
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            lines.append(raw.rstrip())
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'").strip('"')
        if not value:
            lines.append(f"{key}=")
            continue
        lines.append(f"{key}={placeholder(key)}")
    return "\n".join(lines).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="把 .env 收成能提交的示例，不留下真值。")
    parser.add_argument("file", type=Path)
    parser.add_argument("-o", "--output", type=Path, default=None)
    args = parser.parse_args(argv)
    path = args.file.expanduser().resolve()
    if not path.is_file():
        print(f"文件不存在：{path}", file=sys.stderr)
        return 2
    dest = args.output or path.with_name(path.name + ".example" if path.name.startswith(".env") else path.stem + ".example.env")
    if dest.resolve() == path:
        print("不要覆盖原来的 env 文件。", file=sys.stderr)
        return 2
    sample = convert(path.read_text(encoding="utf-8"))
    original_values = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        if "=" in raw and not raw.strip().startswith("#"):
            value = raw.split("=", 1)[1].strip().strip("'").strip('"')
            if len(value) >= 6:
                original_values.append(value)
    leaked = [value for value in original_values if value in sample]
    if leaked:
        print("占位后仍能看到原值，已停下，没有写文件。", file=sys.stderr)
        return 2
    dest.write_text(sample, encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"写入 {dest}")
    print("原文件没动。示例里没有保留长度超过 5 的原值。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
