"""Validate design.json and optionally compare it with a second normalized design."""

import json
import re
import sys
from pathlib import Path


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"JSON 字段重复：{key}")
        result[key] = value
    return result


def fields(obj, path, *required):
    if not isinstance(obj, dict):
        raise ValueError(f"{path} 应为对象")
    for key in required:
        if key not in obj:
            raise ValueError(f"{path} 缺少字段 {key}")
    for key in obj:
        if key not in required:
            raise ValueError(f"{path} 含未知字段 {key}")


def label(value, path):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{path} 应为非空字符串")
    return value


def items(value, path):
    if not isinstance(value, list) or not value:
        raise ValueError(f"{path} 应为非空数组")
    return value


def identifier(value, path):
    if not re.fullmatch(r"[^.\s]+", label(value, path)):
        raise ValueError(f"{path} 不能含空白或点号")
    return value


def validate(data):
    fields(data, "design", "project", "components", "nets")
    fields(data["project"], "project", "name")
    label(data["project"]["name"], "project.name")

    components = {}
    endpoints = set()
    for i, part in enumerate(items(data["components"], "components")):
        path = f"components[{i}]"
        fields(part, path, "ref", "value", "footprint", "pins")
        ref = identifier(part["ref"], f"{path}.ref")
        if ref in components:
            raise ValueError(f"位号重复：{ref}")
        pins = items(part["pins"], f"{ref}.pins")
        for pin in pins:
            endpoint = f"{ref}.{identifier(pin, ref + '.pins')}"
            if endpoint in endpoints:
                raise ValueError(f"引脚定义重复：{endpoint}")
            endpoints.add(endpoint)
        components[ref] = {
            "value": label(part["value"], f"{ref}.value"),
            "footprint": label(part["footprint"], f"{ref}.footprint"),
            "pins": sorted(pins),
        }

    nets = {}
    connected = {}
    for i, net in enumerate(items(data["nets"], "nets")):
        path = f"nets[{i}]"
        fields(net, path, "name", "pins")
        name = label(net["name"], f"{path}.name")
        if name in nets:
            raise ValueError(f"网络名重复：{name}")
        pins = items(net["pins"], f"{path}.pins")
        for endpoint in pins:
            label(endpoint, f"{path}.pins")
            if endpoint not in endpoints:
                raise ValueError(f"网络 {name} 引用了未定义的引脚 {endpoint}")
            if endpoint in connected:
                raise ValueError(f"引脚 {endpoint} 重复连接：{connected[endpoint]}、{name}")
            connected[endpoint] = name
        nets[name] = sorted(pins)

    missing = endpoints - connected.keys()
    if missing:
        raise ValueError(f"未连接的引脚：{', '.join(sorted(missing))}")
    return components, nets


def compare(expected, actual):
    errors = []
    for kind, before, after in zip(("器件", "网络"), expected, actual):
        for key in sorted(before.keys() - after.keys()):
            errors.append(f"缺少{kind} {key}")
        for key in sorted(after.keys() - before.keys()):
            errors.append(f"多出{kind} {key}")
        for key in sorted(before.keys() & after.keys()):
            if before[key] == after[key]:
                continue
            if kind == "网络":
                errors.append(f"网络 {key} 期望 {before[key]}，实际 {after[key]}")
            else:
                for field, old in before[key].items():
                    new = after[key][field]
                    if old != new:
                        errors.append(f"器件 {key} 的 {field} 期望 {old}，实际 {new}")
    return errors


def run(paths):
    if len(paths) not in (1, 2):
        return 2, ["用法：python scripts/validation/netlist.py EXPECTED.json [ACTUAL.json]"]
    models = []
    for path in paths:
        try:
            with Path(path).open(encoding="utf-8-sig") as file:
                models.append(validate(json.load(file, object_pairs_hook=unique_keys)))
        except (OSError, ValueError, RecursionError) as exc:
            return 2, [f"{path}：{exc}"]
    errors = compare(*models) if len(models) == 2 else []
    return (1 if errors else 0), errors


if __name__ == "__main__":
    status, errors = run(sys.argv[1:])
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    print(json.dumps({"ok": status == 0, "errors": errors}, ensure_ascii=False))
    sys.exit(status)
