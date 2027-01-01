#!/usr/bin/env python3
"""Local mechanical audit for a Chinese novel draft.

The output is a diagnostic aid only. It does not judge literary quality,
originality, or copyright status.
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree


CHAPTER_RE = re.compile(
    r"^\s*(第[0-9零〇一二三四五六七八九十百千万两]+[章节回卷部]|Chapter\s+\d+|CHAPTER\s+\d+)\b.*$",
    re.MULTILINE,
)
SENTENCE_RE = re.compile(r"[^。！？!?…]+[。！？!?…]*")
DIALOGUE_RE = re.compile(r"“([^”]*)”|「([^」]*)」|\"([^\"]*)\"")
AI_PATTERNS = [
    ("not_but_construction", "review", re.compile(r"不是[^。！？\n]{0,30}而是")),
    ("trailer_ending", "review", re.compile(r"才刚刚开始|没人知道|真正的较量|好戏才刚刚")),
    ("abstract_realization", "review", re.compile(r"这一刻[，,]?[他她]?(?:才)?(?:明白|意识到|懂了)")),
    ("fate_gear", "review", re.compile(r"命运的齿轮|命运的洪流|时代的洪流")),
    ("frozen_air", "advisory", re.compile(r"空气仿佛凝固|空气瞬间凝固|气氛瞬间凝固")),
    ("eye_flash", "advisory", re.compile(r"眼中闪过一丝|眼底闪过一丝|眸中闪过一丝")),
    ("mouth_arc", "advisory", re.compile(r"嘴角勾起一抹|唇角勾起一抹")),
    ("heart_shock", "advisory", re.compile(r"心中一震|心头一震|浑身一震")),
    ("soft_adverb_cluster", "advisory", re.compile(r"缓缓|微微|轻轻|仿佛|似乎|不禁")),
]
ENGINEERING_RE = re.compile(r"TODO|TBD|待补充|待完善|细纲|本章目标|情节点|作者真相|读者已知|伏笔编号|state_revision", re.IGNORECASE)
UNFINISHED_RE = re.compile(r"(?:未完待续|下章再续|……\s*$|——\s*$)", re.MULTILINE)


def read_docx(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        xml = archive.read("word/document.xml")
    root = ElementTree.fromstring(xml)
    namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    paragraphs: list[str] = []
    for paragraph in root.findall(".//w:p", namespace):
        text = "".join(node.text or "" for node in paragraph.findall(".//w:t", namespace))
        if text.strip():
            paragraphs.append(text)
    return "\n".join(paragraphs)


def read_text(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        return read_docx(path)
    raw = path.read_bytes()
    for encoding in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def compact(text: str) -> str:
    return re.sub(r"\s+", "", text)


def ngrams(text: str, size: int) -> set[str]:
    value = compact(text)
    if len(value) < size:
        return set()
    return {value[index : index + size] for index in range(len(value) - size + 1)}


def repeated_phrases(text: str, size: int = 8, limit: int = 15) -> list[dict[str, object]]:
    value = compact(text)
    counts = Counter(value[index : index + size] for index in range(max(0, len(value) - size + 1)))
    items = [(phrase, count) for phrase, count in counts.most_common(200) if count >= 3]
    # Prefer longer-looking distinct phrases by removing phrases contained in an
    # already selected phrase with the same or higher count.
    selected: list[tuple[str, int]] = []
    for phrase, count in items:
        if any(phrase in chosen and count <= chosen_count for chosen, chosen_count in selected):
            continue
        selected.append((phrase, count))
        if len(selected) >= limit:
            break
    return [{"phrase": phrase, "count": count} for phrase, count in selected]


def chapter_stats(text: str) -> list[dict[str, object]]:
    matches = list(CHAPTER_RE.finditer(text))
    if not matches:
        return []
    chapters: list[dict[str, object]] = []
    for index, match in enumerate(matches):
        start = match.start()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        body = text[start:end]
        chapters.append(
            {
                "title": match.group(0).strip()[:80],
                "characters": len(compact(body)),
            }
        )
    return chapters


def audit(path: Path, source: Path | None, examples: int = 10) -> dict[str, object]:
    text = read_text(path)
    value = compact(text)
    paragraphs = [item.strip() for item in re.split(r"\n\s*\n|\n", text) if item.strip()]
    sentences = [item.strip() for item in SENTENCE_RE.findall(text) if len(compact(item)) >= 2]
    sentence_lengths = [len(compact(item)) for item in sentences]
    dialogue_characters = 0
    for match in DIALOGUE_RE.finditer(text):
        dialogue_characters += len(compact(next(group for group in match.groups() if group is not None)))

    paragraph_lengths = [len(compact(item)) for item in paragraphs]
    ai_pattern_hits = []
    for name, severity, pattern in AI_PATTERNS:
        matches = list(pattern.finditer(text))
        if matches:
            ai_pattern_hits.append(
                {
                    "pattern": name,
                    "severity": severity,
                    "count": len(matches),
                    "examples": [match.group(0)[:80] for match in matches[:3]],
                }
            )
    engineering_hits = [match.group(0) for match in ENGINEERING_RE.finditer(text)]
    result: dict[str, object] = {
        "file": str(path),
        "characters_without_whitespace": len(value),
        "paragraphs": len(paragraphs),
        "average_paragraph_characters": round(
            sum(paragraph_lengths) / len(paragraph_lengths), 2
        )
        if paragraph_lengths
        else 0,
        "short_paragraph_ratio": round(
            sum(1 for length in paragraph_lengths if length <= 30) / len(paragraph_lengths), 4
        )
        if paragraph_lengths
        else 0,
        "sentences": len(sentences),
        "average_sentence_characters": round(sum(sentence_lengths) / len(sentence_lengths), 2)
        if sentence_lengths
        else 0,
        "median_sentence_characters": statistics.median(sentence_lengths)
        if sentence_lengths
        else 0,
        "dialogue_character_ratio": round(dialogue_characters / len(value), 4) if value else 0,
        "chapters_detected": len(chapter_stats(text)),
        "chapters": chapter_stats(text),
        "repeated_8_char_phrases": repeated_phrases(text),
        "ai_pattern_hits": ai_pattern_hits,
        "engineering_marker_hits": {
            "count": len(engineering_hits),
            "examples": engineering_hits[:10],
        },
        "possible_unfinished_markers": len(UNFINISHED_RE.findall(text)),
    }

    if source is not None:
        source_text = read_text(source)
        overlap: dict[str, object] = {"source_file": str(source)}
        for size in (8, 12, 20, 30):
            draft_set = ngrams(text, size)
            source_set = ngrams(source_text, size)
            shared = draft_set & source_set
            overlap[f"shared_{size}_char_ngrams"] = len(shared)
            overlap[f"draft_{size}_char_containment"] = round(
                len(shared) / len(draft_set), 6
            ) if draft_set else 0
            if size in (12, 20, 30):
                overlap[f"shared_{size}_char_examples"] = sorted(shared)[:examples]
        result["source_overlap"] = overlap

    return result


def print_human(result: dict[str, object]) -> None:
    print(f"文件：{result['file']}")
    print(f"去空白字符：{result['characters_without_whitespace']}")
    print(f"段落：{result['paragraphs']}")
    print(f"句子：{result['sentences']}")
    print(f"平均段长：{result['average_paragraph_characters']} 字，短段占比：{result['short_paragraph_ratio']:.2%}")
    print(
        f"平均句长：{result['average_sentence_characters']} 字，"
        f"句长中位数：{result['median_sentence_characters']} 字"
    )
    print(f"对话字符占比：{result['dialogue_character_ratio']:.2%}")
    print(f"识别章节：{result['chapters_detected']}")

    chapters = result["chapters"]
    if isinstance(chapters, list) and chapters:
        lengths = [int(item["characters"]) for item in chapters if isinstance(item, dict)]
        print(
            f"章节字数范围：{min(lengths)} 到 {max(lengths)}，"
            f"平均 {sum(lengths) / len(lengths):.0f}，中位数 {statistics.median(lengths):.0f}"
        )

    ai_hits = result.get("ai_pattern_hits")
    if isinstance(ai_hits, list) and ai_hits:
        print("\nAI 腔句式扫描（只作定位，需结合语境判断）：")
        for item in ai_hits:
            if isinstance(item, dict):
                print(f"- {item['pattern']} [{item['severity']}]：{item['count']} 处")
    engineering = result.get("engineering_marker_hits")
    if isinstance(engineering, dict) and engineering.get("count"):
        print(f"\n工程词/占位标记：{engineering['count']} 处，例子：{engineering['examples']}")
    if result.get("possible_unfinished_markers"):
        print(f"疑似未完标记：{result['possible_unfinished_markers']} 处")

    repeated = result["repeated_8_char_phrases"]
    if isinstance(repeated, list) and repeated:
        print("\n重复出现的 8 字片段：")
        for item in repeated:
            if isinstance(item, dict):
                print(f"- {item['phrase']}：{item['count']} 次")

    overlap = result.get("source_overlap")
    if isinstance(overlap, dict):
        print(f"\n对照文件：{overlap['source_file']}")
        for size in (8, 12, 20, 30):
            print(
                f"- 共同 {size} 字片段：{overlap[f'shared_{size}_char_ngrams']}，"
                f"占改写稿片段集合 {overlap[f'draft_{size}_char_containment']:.4%}"
            )
        print("说明：片段重合只是排查线索，不等于文学相似度或法律结论。")


def main() -> int:
    parser = argparse.ArgumentParser(description="中文小说改写稿机械审计")
    parser.add_argument("draft", type=Path, help="改写稿路径，支持 TXT、Markdown、DOCX")
    parser.add_argument("--source", type=Path, help="可选的原著或参照文本路径")
    parser.add_argument("--examples", type=int, default=10, help="每种重合片段最多输出的例子数")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args()

    if not args.draft.is_file():
        parser.error(f"找不到改写稿：{args.draft}")
    if args.source is not None and not args.source.is_file():
        parser.error(f"找不到对照文件：{args.source}")

    try:
        result = audit(args.draft, args.source, max(0, args.examples))
    except Exception as error:
        print(f"审计失败：{error}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_human(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
