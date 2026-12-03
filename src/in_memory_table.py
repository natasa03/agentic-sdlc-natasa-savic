"""Stands in for the DynamoDB table so the kata runs with only Docker."""


class InMemoryTable:
    """In-memory table keyed by (PK, SK) tuples.

    A second put_item with the same key overwrites the previous item.
    """

    def __init__(self):
        self.items = {}

    def put_item(self, item):
        self.items[(item["PK"], item["SK"])] = item

    def get_item(self, pk, sk):
        return self.items.get((pk, sk))
