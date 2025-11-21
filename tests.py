import unittest
import os
import sqlite3
from pharmacy_system.backend import Backend
from pharmacy_system.database import initialize_db, DB_NAME

class TestPharmacySystem(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Setup a test database
        if os.path.exists(DB_NAME):
            os.remove(DB_NAME)
        initialize_db()

    def setUp(self):
        self.backend = Backend()

    def test_login(self):
        self.assertTrue(self.backend.login("admin", "1234"))
        self.assertFalse(self.backend.login("admin", "wrong"))

    def test_add_pharmacy(self):
        self.backend.add_pharmacy("Test Pharm", "Dist", "City", "Town")
        pharms = self.backend.get_pharmacies()
        self.assertEqual(len(pharms), 1)
        self.assertEqual(pharms[0]['name'], "Test Pharm")

    def test_barcode_parsing(self):
        # Standard
        res = self.backend.parse_barcode("123456789012") # 12 chars
        self.assertEqual(res['barcode'], "123456789012")
        self.assertFalse(res['is_qr'])

        # QR / Long
        long_code = "010123456789012321SERIAL123"
        res = self.backend.parse_barcode(long_code)
        self.assertTrue(res['is_qr'])
        self.assertEqual(res['barcode'], "01234567890123") # Extracted GTIN

    def test_inventory_flow(self):
        self.backend.login("admin", "1234")
        self.backend.add_pharmacy("Inv Pharm", "D", "C", "T")
        pharms = self.backend.get_pharmacies()
        pharm_id = pharms[-1]['id']

        session_id = self.backend.create_session(pharm_id)

        # Add item 1 (Standard)
        item1 = self.backend.parse_barcode("10001")
        self.backend.add_inventory_item(session_id, item1)

        # Add same item (should increment)
        self.backend.add_inventory_item(session_id, item1)

        items = self.backend.get_session_items(session_id)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]['quantity'], 2)

        # Add item 2 (QR - Unique)
        item2 = self.backend.parse_barcode("010000000000000021SN1")
        self.backend.add_inventory_item(session_id, item2)

        items = self.backend.get_session_items(session_id)
        self.assertEqual(len(items), 2) # 1 standard row, 1 qr row

        # Update quantity bulk
        self.backend.update_last_item_quantity(session_id, 50)
        items = self.backend.get_session_items(session_id)
        # Last added was item2 (QR). It had 1, added 50 -> 51
        self.assertEqual(items[0]['quantity'], 51)

if __name__ == '__main__':
    unittest.main()
