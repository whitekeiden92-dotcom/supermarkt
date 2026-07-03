import argparse
import json
import sys

import requests


BASE_URL = "http://127.0.0.1:5000"


def list_items():
    response = requests.get(f"{BASE_URL}/inventory")
    response.raise_for_status()
    for item in response.json():
        print(f"{item['id']}: {item['name']} | qty={item['quantity']} | price={item['price']}")


def create_item(name, price, quantity, barcode):
    payload = {"name": name, "price": price, "quantity": quantity, "barcode": barcode}
    response = requests.post(f"{BASE_URL}/inventory", json=payload)
    response.raise_for_status()
    print(json.dumps(response.json(), indent=2))


def update_item(item_id, price=None, quantity=None, name=None, barcode=None):
    payload = {}
    if price is not None:
        payload["price"] = price
    if quantity is not None:
        payload["quantity"] = quantity
    if name is not None:
        payload["name"] = name
    if barcode is not None:
        payload["barcode"] = barcode
    response = requests.patch(f"{BASE_URL}/inventory/{item_id}", json=payload)
    response.raise_for_status()
    print(json.dumps(response.json(), indent=2))


def delete_item(item_id):
    response = requests.delete(f"{BASE_URL}/inventory/{item_id}")
    response.raise_for_status()
    print(json.dumps(response.json(), indent=2))


def fetch_external(name):
    response = requests.get(f"{BASE_URL}/external-product", params={"name": name})
    response.raise_for_status()
    print(json.dumps(response.json(), indent=2))


def main():
    parser = argparse.ArgumentParser(description="Inventory CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list")
    create_parser = subparsers.add_parser("create")
    create_parser.add_argument("--name", required=True)
    create_parser.add_argument("--price", type=float, required=True)
    create_parser.add_argument("--quantity", type=int, required=True)
    create_parser.add_argument("--barcode")

    update_parser = subparsers.add_parser("update")
    update_parser.add_argument("item_id", type=int)
    update_parser.add_argument("--name")
    update_parser.add_argument("--price", type=float)
    update_parser.add_argument("--quantity", type=int)
    update_parser.add_argument("--barcode")

    delete_parser = subparsers.add_parser("delete")
    delete_parser.add_argument("item_id", type=int)

    external_parser = subparsers.add_parser("external")
    external_parser.add_argument("name")

    args = parser.parse_args()

    try:
        if args.command == "list":
            list_items()
        elif args.command == "create":
            create_item(args.name, args.price, args.quantity, args.barcode)
        elif args.command == "update":
            update_item(args.item_id, args.price, args.quantity, args.name, args.barcode)
        elif args.command == "delete":
            delete_item(args.item_id)
        elif args.command == "external":
            fetch_external(args.name)
    except requests.RequestException as exc:
        print(f"Request failed: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
