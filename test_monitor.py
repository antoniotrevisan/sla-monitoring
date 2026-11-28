import unittest
from datetime import datetime, timedelta, timezone
from store import connect, publish
from notifier import drain

class MonitorTests(unittest.TestCase):
    def setUp(self):
        self.db = connect(':memory:')
        self.now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    def tearDown(self):
        self.db.close()
    def rows(self, status='ESTANCADO', hours=8):
        return [{'id':'DEMO-001','group':'Suporte','state':status,
                 'due':(self.now + timedelta(hours=hours)).isoformat()}]
    def publish(self, rows, total=1):
        return publish(self.db, rows, total, self.now)
    def test_first_snapshot_no_alert(self):
        self.assertEqual(self.publish(self.rows('ATIVO'))['alerts'], 0)
    def test_reactivation_and_no_duplicate(self):
        self.publish(self.rows())
        self.assertEqual(self.publish(self.rows('ATIVO'))['alerts'], 1)
        self.assertEqual(self.publish(self.rows('ATIVO'))['alerts'], 0)
        messages = []
        self.assertEqual(drain(self.db, messages.append)['sent'], 1)
        self.assertEqual(drain(self.db, messages.append)['sent'], 0)
        self.assertEqual(len(messages), 1)
    def test_outside_window(self):
        for hours in (48, -1):
            self.publish(self.rows(hours=hours))
            self.assertEqual(self.publish(self.rows('ATIVO', hours))['alerts'], 0)
    def test_incomplete_preserves_state(self):
        self.publish(self.rows())
        with self.assertRaises(ValueError): self.publish(self.rows('ATIVO'), 2)
        self.assertEqual(self.db.execute('SELECT status FROM state').fetchone()[0], 'ESTANCADO')
    def test_duplicate_id_rejected(self):
        with self.assertRaises(ValueError): self.publish(self.rows()*2, 2)
        self.assertEqual(self.db.execute('SELECT count(*) FROM state').fetchone()[0], 0)
    def test_failed_send_can_retry(self):
        self.publish(self.rows()); self.publish(self.rows('ATIVO'))
        def fail(_): raise OSError('simulated')
        self.assertEqual(drain(self.db, fail)['failed'], 1)
        self.assertEqual(drain(self.db, lambda _: None)['sent'], 1)
        self.assertEqual(self.db.execute('SELECT attempts FROM outbox').fetchone()[0], 2)
    def test_second_reactivation_new_event(self):
        for status in ('ESTANCADO','ATIVO','ESTANCADO','ATIVO'):
            self.publish(self.rows(status))
        self.assertEqual(self.db.execute('SELECT count(*) FROM outbox').fetchone()[0], 2)

if __name__ == '__main__': unittest.main()
