#!/usr/bin/env python3
"""Validate tracking-state and state-delta JSON structure.

This checks structure only. It does not judge whether a plot change is
reasonable, whether evidence really supports a change, or whether a
manuscript is original.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HOOK_STATUSES = {"open", "progressing", "deferred", "resolved"}
VISIBILITIES = {"author_truth", "reader_known", "character_known"}


def is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def check_state(data: dict) -> list[str]:
    errors: list[str] = []
    if not is_int(data.get("state_revision")):
        errors.append("state_revision 必须是整数")
    current = data.get("current", {})
    if not isinstance(current, dict):
        errors.append("current 必须是对象")
    elif "chapter" in current and not is_int(current["chapter"]):
        errors.append("current.chapter 必须是整数")
    hooks = data.get("hooks", [])
    if not isinstance(hooks, list):
        errors.append("hooks 必须是数组")
    else:
        for index, hook in enumerate(hooks):
            if not isinstance(hook, dict):
                errors.append(f"hooks[{index}] 必须是对象")
                continue
            if not hook.get("id"):
                errors.append(f"hooks[{index}].id 缺失")
            if hook.get("status") not in HOOK_STATUSES:
                errors.append(
                    f"hooks[{index}].status 必须是 {sorted(HOOK_STATUSES)} 之一"
                )
            for field in ("planted_chapter", "expected_chapter", "last_advanced_chapter"):
                if field in hook and not is_int(hook[field]):
                    errors.append(f"hooks[{index}].{field} 必须是整数")
    for field in ("author_truth", "reader_known"):
        if field in data and not isinstance(data[field], list):
            errors.append(f"{field} 必须是数组")
    return errors


def check_delta(data: dict, state: dict | None) -> list[str]:
    errors: list[str] = []
    if not is_int(data.get("chapter")):
        errors.append("chapter 必须是整数")
    if not is_int(data.get("base_state_revision")):
        errors.append("base_state_revision 必须是整数")
    elif state is not None and data["base_state_revision"] != state.get("state_revision"):
        errors.append(
            "base_state_revision 与当前 state_revision 不一致："
            f"{data['base_state_revision']} != {state.get('state_revision')}"
        )
    changes = data.get("changes")
    if not isinstance(changes, list):
        errors.append("changes 必须是数组")
        return errors
    for index, change in enumerate(changes):
        if not isinstance(change, dict):
            errors.append(f"changes[{index}] 必须是对象")
            continue
        if not change.get("type"):
            errors.append(f"changes[{index}].type 缺失")
        if not str(change.get("evidence", "")).strip():
            errors.append(f"changes[{index}].evidence 缺失：状态变化必须有正文证据")
        if change.get("type") == "hook":
            if not change.get("id"):
                errors.append(f"changes[{index}].id 缺失")
            if change.get("to") not in HOOK_STATUSES:
                errors.append(f"changes[{index}].to 必须是 {sorted(HOOK_STATUSES)} 之一")
            if "last_advanced_chapter" in change and not is_int(
                change["last_advanced_chapter"]
            ):
                errors.append(f"changes[{index}].last_advanced_chapter 必须是整数")
        if change.get("type") == "knowledge":
            if change.get("visibility") not in VISIBILITIES:
                errors.append(
                    f"changes[{index}].visibility 必须是 {sorted(VISIBILITIES)} 之一"
                )
            if not change.get("fact"):
                errors.append(f"changes[{index}].fact 缺失")
    return errors


def load_json(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("JSON 根节点必须是对象")
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description="追踪主数据与状态增量结构校验")
    parser.add_argument("state", type=Path, help="_tracking-state.json 路径")
    parser.add_argument("--delta", type=Path, help="可选的 state-delta.json 路径")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args()

    try:
        state = load_json(args.state)
        errors = check_state(state)
        if args.delta is not None:
            delta = load_json(args.delta)
            errors.extend(check_delta(delta, state))
    except Exception as error:
        print(f"校验失败：{error}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    elif errors:
        print("结构校验未通过：")
        for error in errors:
            print(f"- {error}")
    else:
        print("结构校验通过。说明：只查结构，不判断剧情合理性或证据真伪。")
    return 0 if not errors else 2


if __name__ == "__main__":
    raise SystemExit(main())
