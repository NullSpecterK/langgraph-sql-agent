import unittest
import sqlite3
from demo_sql import run


class Contract(unittest.TestCase):
    def test_read(self):
        self.assertIn('A', run('SELECT * FROM Cliente'))

    def test_restrictions(self):
        for query in ['DELETE FROM Cliente', 'CREATE TABLE x (n)', "ATTACH ':memory:' AS tmp", 'PRAGMA query_only=OFF', 'SELECT randomblob(5000000)']:
            with self.assertRaises(sqlite3.Error):
                run(query)

    def test_limit(self):
        self.assertEqual(run('SELECT 1 FROM sqlite_master a, sqlite_master b, sqlite_master c, sqlite_master d').count('(1,)'), 50)
        with self.assertRaises(sqlite3.Error):
            run('SELECT count(*) FROM ' + ','.join('sqlite_master a'+str(i) for i in range(16)))
