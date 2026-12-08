import argparse
from zomboid_core import InventoryService


def print_items(items):
    if not items:
        print("No items found.")
        return
    print(f"{'ID':<6} | {'Name':<20} | {'Type':<15} | {'Condition':<10} | {'Amount':<8}")
    print("-" * 70)
    for item in items:
        print(f"{item.id:<6} | {item.name:<20} | {item.item_type:<15} | {item.condition:<10} | {item.amount:<8}")


def print_stats(stats, label: str):
    print(f"Condition Breakdown ({label}) — Total Units: {stats.total_amount}")
    if not stats.percentages:
        print("No data available.")
        return
    for condition, pct in stats.percentages.items():
        print(f"{condition} {pct:g}%")


def main():
    parser = argparse.ArgumentParser(description="Zomboid Accounting System CLI")
    parser.add_argument("--file", default="data/items.csv", help="Path to CSV inventory file")

    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list", help="List items with pagination")
    list_parser.add_argument("--page", type=int, default=1, help="Page number")
    list_parser.add_argument("--page-size", type=int, default=10, help="Items per page")

    get_parser = subparsers.add_parser("get", help="Get item(s) by ID")
    get_parser.add_argument("--id", type=int, required=True, help="Item ID")

    search_parser = subparsers.add_parser("search", help="Search items by name")
    search_parser.add_argument("--name", type=str, required=True, help="Item name substring")

    stats_parser = subparsers.add_parser("stats", help="Get condition percentage breakdown")
    stats_parser.add_argument("--name", type=str, default=None, help="Optional exact item name")

    args = parser.parse_args()
    service = InventoryService(source=args.file)

    if args.command == "list":
        items, total_items, total_pages = service.get_paginated_items(page=args.page, page_size=args.page_size)
        print_items(items)
        print(f"\nPage {args.page}/{total_pages} (Total records: {total_items})")
    elif args.command == "get":
        items = service.get_item_by_id(args.id)
        print_items(items)
    elif args.command == "search":
        items = service.search_items_by_name(args.name)
        print_items(items)
    elif args.command == "stats":
        if args.name:
            stats = service.get_item_condition_percentages(args.name)
            print_stats(stats, f"Item: {args.name}")
        else:
            stats = service.get_all_condition_percentages()
            print_stats(stats, "All Items")


if __name__ == "__main__":
    main()
