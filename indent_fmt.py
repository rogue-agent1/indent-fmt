#!/usr/bin/env python3
"""indent_fmt - Indentation formatter."""
import sys, argparse, json, re

def detect_indent(text):
    lines = text.splitlines()
    tab_count = space_count = 0
    space_sizes = []
    for line in lines:
        if line.startswith("\t"): tab_count += 1
        elif line.startswith(" "):
            space_count += 1
            indent = len(line) - len(line.lstrip(" "))
            if indent > 0: space_sizes.append(indent)
    if tab_count > space_count: return "tabs", 1
    if space_sizes:
        from collections import Counter
        common = Counter(space_sizes).most_common(1)[0][0]
        return "spaces", common
    return "spaces", 4

def convert(text, from_style, from_size, to_style, to_size):
    lines = text.splitlines()
    result = []
    for line in lines:
        if from_style == "tabs":
            indent = len(line) - len(line.lstrip("\t"))
            rest = line.lstrip("\t")
        else:
            indent = (len(line) - len(line.lstrip(" "))) // from_size
            rest = line.lstrip(" ")
        if to_style == "tabs":
            result.append("\t" * indent + rest)
        else:
            result.append(" " * (indent * to_size) + rest)
    return "\n".join(result)

def main():
    p = argparse.ArgumentParser(description="Indent formatter")
    p.add_argument("file", help="File to format")
    p.add_argument("--to-tabs", action="store_true")
    p.add_argument("--to-spaces", type=int, help="Convert to N spaces")
    p.add_argument("--detect", action="store_true")
    args = p.parse_args()
    with open(args.file) as f: text = f.read()
    style, size = detect_indent(text)
    if args.detect:
        print(json.dumps({"style": style, "size": size}))
    elif args.to_tabs:
        result = convert(text, style, size, "tabs", 1)
        with open(args.file, "w") as f: f.write(result)
        print(json.dumps({"converted": "tabs", "from": f"{style} ({size})"}))
    elif args.to_spaces:
        result = convert(text, style, size, "spaces", args.to_spaces)
        with open(args.file, "w") as f: f.write(result)
        print(json.dumps({"converted": f"spaces ({args.to_spaces})", "from": f"{style} ({size})"}))
    else: p.print_help()

if __name__ == "__main__": main()
