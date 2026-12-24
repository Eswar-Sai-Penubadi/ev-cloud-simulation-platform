import unittest
import sys
from pathlib import Path
from unittest.mock import MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "simulator"))
import worker


class LostLease(Exception):
    pass


class AlreadyWritten(Exception):
    response = {"ResponseMetadata": {"HTTPStatusCode": 412}}


class Recovery(unittest.TestCase):
    def setUp(self):
        self.db = MagicMock()
        self.db.meta.client.exceptions.ConditionalCheckFailedException = LostLease
        self.s3 = MagicMock()
        self.s3.get_object.return_value = {"Body": MagicMock()}
        self.s3.get_object.return_value["Body"].read.return_value = b'{"duration_s":60}'
        self.s3.exceptions.ClientError = AlreadyWritten

    def test_duplicate(self):
        self.db.update_item.side_effect = LostLease()
        self.assertFalse(worker.process(self.db, self.s3, "bucket", "id"))
        self.s3.put_object.assert_not_called()

    def test_interrupted_after_put(self):
        self.s3.put_object.side_effect = AlreadyWritten()
        self.assertTrue(worker.process(self.db, self.s3, "bucket", "id"))
        claim, complete = self.db.update_item.call_args_list
        self.assertEqual(self.s3.put_object.call_args.kwargs["IfNoneMatch"], "*")
        self.assertEqual(
            claim.kwargs["ExpressionAttributeValues"][":owner"],
            complete.kwargs["ExpressionAttributeValues"][":owner"],
        )
        self.assertIn("leaseOwner=:owner", complete.kwargs["ConditionExpression"])

    def test_lost_lease_cannot_mark_failed(self):
        self.db.update_item.side_effect = [None, LostLease()]
        with self.assertRaises(LostLease):
            worker.process(self.db, self.s3, "bucket", "id")
        self.assertEqual(self.db.update_item.call_count, 2)

    def test_recovery_across_pages(self):
        self.db.scan.side_effect = [
            {
                "Items": [
                    dict(runId="a", status="QUEUED", updatedAt=30),
                    dict(runId="b", status="COMPLETED", updatedAt=1),
                ],
                "LastEvaluatedKey": {"runId": "b"},
            },
            {
                "Items": [
                    dict(runId="c", status="RUNNING", leaseUntil=199),
                    dict(runId="d", status="RUNNING", leaseUntil=201),
                    dict(runId="e", status="RUNNING", updatedAt=5),
                ]
            },
        ]
        self.assertEqual(list(worker.recoverable(self.db, 200)), ["a", "c", "e"])
