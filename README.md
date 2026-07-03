# Inventory Management System

This project provides a Flask-based REST API for inventory management with CRUD operations, an external product lookup integration, and a simple CLI client.

## Features

- Create, read, update, and delete inventory items
- Search inventory by name
- Query product details from the OpenFoodFacts API
- CLI for interacting with the API
- Unit tests covering the main API behaviors

## Setup

1. Install dependencies:
   ```bash
   pip install flask requests pytest
   ```
2. Start the Flask server:
   ```bash
   python app.py
   ```
3. Run the CLI:
   ```bash
   python cli.py list
   ```

## CLI Examples

List all inventory items:

```bash
python cli.py list
```

Add a new item:

```bash
python cli.py create --name "Keyboard" --price 30 --quantity 15 --barcode "987654321"
```

Update an item:

```bash
python cli.py update 1 --quantity 20 --price 35
```

Delete an item:

```bash
python cli.py delete 1
```

Fetch product details from the external API:

```bash
python cli.py external "milk"
```

## Testing

Run:

```bash
pytest -q
```
