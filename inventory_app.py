from __future__ import annotations

import requests
from flask import Flask, jsonify, request


class InventoryStore:
    def __init__(self):
        self._items = []
        self._next_id = 1

    def list_items(self):
        return [item.copy() for item in self._items]

    def add_item(self, payload):
        item = {
            "id": self._next_id,
            "name": payload["name"],
            "price": float(payload.get("price", 0)),
            "quantity": int(payload.get("quantity", 0)),
            "barcode": payload.get("barcode", ""),
        }
        self._items.append(item)
        self._next_id += 1
        return item.copy()

    def get_item(self, item_id):
        for item in self._items:
            if item["id"] == item_id:
                return item.copy()
        return None

    def update_item(self, item_id, payload):
        for item in self._items:
            if item["id"] == item_id:
                if "name" in payload:
                    item["name"] = payload["name"]
                if "price" in payload:
                    item["price"] = float(payload["price"])
                if "quantity" in payload:
                    item["quantity"] = int(payload["quantity"])
                if "barcode" in payload:
                    item["barcode"] = payload["barcode"]
                return item.copy()
        return None

    def delete_item(self, item_id):
        for index, item in enumerate(self._items):
            if item["id"] == item_id:
                del self._items[index]
                return True
        return False

    def search_items(self, query):
        if not query:
            return self.list_items()
        needle = query.lower()
        return [item for item in self._items if needle in item["name"].lower()]


def fetch_product_details(query: str):
    params = {"search_terms": query, "search_simple": 1, "action": "process", "json": 1}
    response = requests.get("https://world.openfoodfacts.org/cgi/search.pl", params=params, timeout=10)
    response.raise_for_status()
    data = response.json()
    products = data.get("products", [])
    if not products:
        return {}
    product = products[0]
    return {
        "name": product.get("product_name", query),
        "brand": product.get("brands", ""),
        "barcode": product.get("code", ""),
        "description": product.get("ingredients_text", ""),
    }


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(TESTING=False)
    if test_config:
        app.config.update(test_config)

    store = InventoryStore()

    @app.route("/inventory", methods=["GET"])
    def list_inventory():
        return jsonify(store.list_items())

    @app.route("/inventory", methods=["POST"])
    def create_inventory_item():
        payload = request.get_json(silent=True) or {}
        item = store.add_item(payload)
        return jsonify(item), 201

    @app.route("/inventory/<int:item_id>", methods=["GET"])
    def get_inventory_item(item_id):
        item = store.get_item(item_id)
        if item is None:
            return jsonify({"error": "Item not found"}), 404
        return jsonify(item)

    @app.route("/inventory/<int:item_id>", methods=["PATCH"])
    def update_inventory_item(item_id):
        payload = request.get_json(silent=True) or {}
        item = store.update_item(item_id, payload)
        if item is None:
            return jsonify({"error": "Item not found"}), 404
        return jsonify(item)

    @app.route("/inventory/<int:item_id>", methods=["DELETE"])
    def delete_inventory_item(item_id):
        deleted = store.delete_item(item_id)
        if not deleted:
            return jsonify({"error": "Item not found"}), 404
        return jsonify({"message": "Item deleted"})

    @app.route("/inventory/search", methods=["GET"])
    def search_inventory_items():
        query = request.args.get("name", "")
        return jsonify(store.search_items(query))

    @app.route("/external-product", methods=["GET"])
    def external_product():
        query = request.args.get("name", "")
        if not query:
            return jsonify({"error": "Query is required"}), 400
        details = fetch_product_details(query)
        return jsonify(details)

    return app


app = create_app()
