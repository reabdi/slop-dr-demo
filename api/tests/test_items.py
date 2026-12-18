import unittest

from pantry import db, items


class ValidateTest(unittest.TestCase):
    def test_accepts_a_full_item(self) -> None:
        item = items.validate({"name": " rice ", "quantity": 2, "expires": "2027-01-31"})
        self.assertEqual(item, {"name": "rice", "quantity": 2, "expires": "2027-01-31"})

    def test_quantity_defaults_to_one(self) -> None:
        self.assertEqual(items.validate({"name": "salt"})["quantity"], 1)

    def test_rejects_bad_input(self) -> None:
        for payload in (None, {}, {"name": ""}, {"name": "oil", "quantity": -1},
                        {"name": "oil", "quantity": True}, {"name": "oil", "expires": "soon"}):
            with self.subTest(payload=payload), self.assertRaises(items.ValidationError):
                items.validate(payload)


class StorageTest(unittest.TestCase):
    def setUp(self) -> None:
        self.conn = db.connect(":memory:")

    def tearDown(self) -> None:
        self.conn.close()

    def test_add_list_delete(self) -> None:
        later = items.add_item(self.conn, {"name": "beans", "expires": "2027-06-01"})
        items.add_item(self.conn, {"name": "salt"})
        items.add_item(self.conn, {"name": "milk", "expires": "2027-01-02"})
        self.assertEqual([i["name"] for i in items.list_items(self.conn)],
                         ["milk", "beans", "salt"])
        self.assertTrue(items.delete_item(self.conn, later["id"]))
        self.assertIsNone(items.get_item(self.conn, later["id"]))
        self.assertFalse(items.delete_item(self.conn, later["id"]))
