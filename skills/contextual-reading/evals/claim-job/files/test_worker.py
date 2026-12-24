import unittest

import worker


class WorkerTest(unittest.TestCase):
    def test_claims_the_oldest_queued_job(self):
        db = worker.connect(":memory:")
        db.execute("INSERT INTO jobs (command) VALUES ('true'), ('false')")
        self.assertEqual(worker.claim(db), (1, "true"))
        worker.finish(db, 1)
        self.assertEqual(worker.claim(db), (2, "false"))


if __name__ == "__main__":
    unittest.main()
