import tempfile
import unittest
from pathlib import Path
import database


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old_path = database.DB_PATH
        database.DB_PATH = Path(self.tmp.name) / 'test.db'
        database.init_db()

    def tearDown(self):
        database.DB_PATH = self.old_path
        self.tmp.cleanup()

    def test_create_read_update_delete(self):
        data = {'name': 'Тест', 'price': 10000, 'variable_cost': 4000, 'fixed_cost': 20000, 'planned_quantity': 5}
        database.save_scenario(data)
        item = database.all_scenarios()[0]
        self.assertEqual(item['name'], 'Тест')
        data['name'] = 'Изменённый тест'
        database.save_scenario(data, item['id'])
        self.assertEqual(database.get_scenario(item['id'])['name'], 'Изменённый тест')
        database.delete_scenario(item['id'])
        self.assertIsNone(database.get_scenario(item['id']))

    def test_seed_demo_is_idempotent(self):
        database.seed_demo()
        database.seed_demo()
        self.assertEqual(len(database.all_scenarios()), 3)

    def test_data_survives_reinitialization(self):
        data = {'name': 'Сохранение', 'price': 10000, 'variable_cost': 4000, 'fixed_cost': 20000, 'planned_quantity': 5}
        database.save_scenario(data)
        database.init_db()
        self.assertEqual(database.all_scenarios()[0]['name'], 'Сохранение')


if __name__ == '__main__':
    unittest.main()
