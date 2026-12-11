import sqlite3
import tempfile
import unittest
from pathlib import Path
from app import Repository


class DatabaseLifecycleTests(unittest.TestCase):
    def test_commit_and_close(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'lifecycle.sqlite3'
            repo = Repository(path)
            with repo.connect() as conn:
                conn.execute('CREATE TABLE lifecycle_check (value TEXT)')
                conn.execute('INSERT INTO lifecycle_check VALUES (?)', ('saved',))
            with self.assertRaises(sqlite3.ProgrammingError):
                conn.execute('SELECT 1')
            with repo.connect() as reopened:
                self.assertEqual(reopened.execute('SELECT value FROM lifecycle_check').fetchone()[0], 'saved')
            with self.assertRaises(sqlite3.ProgrammingError):
                reopened.execute('SELECT 1')
            path.unlink()  # Must also succeed on Windows.

    def test_rollback_and_close_on_exception(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'rollback.sqlite3'
            repo = Repository(path)
            with repo.connect() as conn:
                conn.execute('CREATE TABLE lifecycle_check (value TEXT)')
            with self.assertRaisesRegex(RuntimeError, 'rollback'):
                with repo.connect() as conn:
                    conn.execute('INSERT INTO lifecycle_check VALUES (?)', ('discard',))
                    raise RuntimeError('rollback')
            with self.assertRaises(sqlite3.ProgrammingError):
                conn.execute('SELECT 1')
            with repo.connect() as reopened:
                self.assertEqual(reopened.execute('SELECT COUNT(*) FROM lifecycle_check').fetchone()[0], 0)
            path.unlink()
