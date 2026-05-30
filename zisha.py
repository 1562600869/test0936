#!/usr/bin/env python3
import argparse
import json
import os
import sys
from datetime import datetime

DATA_FILE = os.path.expanduser("~/.zisha.json")

VALID_CLAY = ["紫泥", "红泥", "绿泥", "段泥", "朱泥"]
VALID_ERA = ["现代", "民国", "清代", "明代"]
VALID_CONDITION = ["全品", "轻微使用", "有修复"]


def load_data():
    if not os.path.exists(DATA_FILE):
        return {"pots": [], "next_id": 1}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def add_pot(args):
    if args.price <= 0:
        print("错误：入手价必须是正整数")
        sys.exit(1)

    data = load_data()
    pot = {
        "id": data["next_id"],
        "name": args.name,
        "maker": args.maker,
        "clay": args.clay,
        "capacity": args.capacity,
        "era": args.era,
        "condition": args.condition,
        "price": args.price,
        "current_value": args.price,
        "value_notes": [],
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
    }
    data["pots"].append(pot)
    data["next_id"] += 1
    save_data(data)
    print(f"已添加：{pot['name']} (ID: {pot['id']})")


def appraise_pot(args):
    data = load_data()
    pot = next((p for p in data["pots"] if p["id"] == args.id), None)
    if not pot:
        print(f"错误：未找到 ID 为 {args.id} 的紫砂壶")
        sys.exit(1)

    note = {
        "value": args.value,
        "notes": args.notes,
        "date": datetime.now().isoformat(),
    }
    pot["current_value"] = args.value
    pot["value_notes"].append(note)
    pot["updated_at"] = datetime.now().isoformat()
    save_data(data)
    print(f"已更新估值：{pot['name']} (ID: {pot['id']}) 估值: {args.value}分 = {args.value / 100:.2f}元")


def show_stats(args):
    data = load_data()
    pots = data["pots"]
    if not pots:
        print("暂无收藏数据")
        return

    clay_count = {}
    era_count = {}
    total_value = 0
    total_price = 0

    for pot in pots:
        clay_count[pot["clay"]] = clay_count.get(pot["clay"], 0) + 1
        era_count[pot["era"]] = era_count.get(pot["era"], 0) + 1
        total_value += pot["current_value"]
        total_price += pot["price"]

    print("=" * 50)
    print("紫砂壶收藏统计")
    print("=" * 50)
    print(f"收藏总数：{len(pots)} 把")
    print(f"总入手价：{total_price / 100:.2f} 元")
    print(f"当前总估值：{total_value / 100:.2f} 元")
    print(f"整体收益：{(total_value - total_price) / 100:.2f} 元 ({(total_value / total_price - 1) * 100:.2f}%)")
    print()
    print("--- 各泥料数量 ---")
    for clay in VALID_CLAY:
        count = clay_count.get(clay, 0)
        print(f"  {clay}: {count} 把")
    print()
    print("--- 各年代分布 ---")
    for era in VALID_ERA:
        count = era_count.get(era, 0)
        print(f"  {era}: {count} 把")
    print("=" * 50)


def search_pots(args):
    data = load_data()
    keyword = args.keyword
    results = []
    for pot in data["pots"]:
        if (keyword in pot["clay"] or
            keyword in pot["maker"] or
            keyword in pot["name"]):
            results.append(pot)

    if not results:
        print(f"未找到包含 '{keyword}' 的紫砂壶")
        return

    print(f"找到 {len(results)} 把紫砂壶：")
    print("-" * 70)
    for pot in results:
        print(f"ID: {pot['id']} | {pot['name']}")
        print(f"  作者: {pot['maker']} | 泥料: {pot['clay']} | 容量: {pot['capacity']}ml")
        print(f"  年代: {pot['era']} | 品相: {pot['condition']}")
        print(f"  入手价: {pot['price'] / 100:.2f} 元 | 当前估值: {pot['current_value'] / 100:.2f} 元")
        print("-" * 70)


def show_roi(args):
    data = load_data()
    pot = next((p for p in data["pots"] if p["id"] == args.id), None)
    if not pot:
        print(f"错误：未找到 ID 为 {args.id} 的紫砂壶")
        sys.exit(1)

    if not pot["value_notes"]:
        print("暂无估值记录，无法计算ROI")
        sys.exit(1)

    roi = (pot["current_value"] / pot["price"]) - 1
    profit = pot["current_value"] - pot["price"]

    print("=" * 50)
    print(f"投资回报率 - {pot['name']} (ID: {pot['id']})")
    print("=" * 50)
    print(f"入手价：{pot['price'] / 100:.2f} 元")
    print(f"当前估值：{pot['current_value'] / 100:.2f} 元")
    print(f"收益金额：{profit / 100:.2f} 元")
    print(f"投资回报率：{roi * 100:.2f}%")
    print()
    if pot["value_notes"]:
        print("--- 估值历史 ---")
        for i, note in enumerate(pot["value_notes"], 1):
            date_str = note["date"][:10]
            print(f"  {i}. [{date_str}] {note['value'] / 100:.2f} 元 - {note['notes']}")
    print("=" * 50)


def main():
    parser = argparse.ArgumentParser(description="紫砂壶收藏管理工具")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="添加紫砂壶")
    add_parser.add_argument("name", help="壶名")
    add_parser.add_argument("--maker", required=True, help="制作者")
    add_parser.add_argument("--clay", required=True, choices=VALID_CLAY, help=f"泥料 ({'/'.join(VALID_CLAY)})")
    add_parser.add_argument("--capacity", type=int, required=True, help="容量(ml)")
    add_parser.add_argument("--era", required=True, choices=VALID_ERA, help=f"年代 ({'/'.join(VALID_ERA)})")
    add_parser.add_argument("--condition", required=True, choices=VALID_CONDITION, help=f"品相 ({'/'.join(VALID_CONDITION)})")
    add_parser.add_argument("--price", type=int, required=True, help="入手价(分)")
    add_parser.set_defaults(func=add_pot)

    appraise_parser = subparsers.add_parser("appraise", help="更新估值")
    appraise_parser.add_argument("id", type=int, help="紫砂壶ID")
    appraise_parser.add_argument("--value", type=int, required=True, help="当前估值(分)")
    appraise_parser.add_argument("--notes", required=True, help="估值说明")
    appraise_parser.set_defaults(func=appraise_pot)

    stats_parser = subparsers.add_parser("stats", help="查看收藏统计")
    stats_parser.set_defaults(func=show_stats)

    search_parser = subparsers.add_parser("search", help="搜索紫砂壶")
    search_parser.add_argument("keyword", help="搜索关键词（泥料或作者）")
    search_parser.set_defaults(func=search_pots)

    roi_parser = subparsers.add_parser("roi", help="查看投资回报率")
    roi_parser.add_argument("id", type=int, help="紫砂壶ID")
    roi_parser.set_defaults(func=show_roi)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
