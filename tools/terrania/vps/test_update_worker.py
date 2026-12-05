import unittest
from unittest.mock import patch
import update_worker as worker

REV = "a" * 40


def good_run():
    return {
        "head_sha": REV, "head_branch": "main", "head_repository": {"full_name": worker.REPO},
        "path": ".github/workflows/" + worker.WORKFLOW, "event": "push",
        "status": "completed", "conclusion": "success", "id": 123,
    }


class WorkerUpdateTest(unittest.TestCase):
    def test_only_exact_successful_main_run_is_accepted(self):
        def read(run, publish="success"):
            job = {"name": "capacity", "conclusion": "success", "steps": [{
                "name": "Publish only the tested candidate image by digest", "conclusion": publish}]}
            with patch.object(worker, "github", side_effect=[
                {"commit": {"sha": REV}}, {"workflow_runs": [run]}, {"jobs": [job]},
            ]):
                return worker.approved_revision()
        self.assertEqual(read(good_run()), REV)
        self.assertIsNone(read(good_run(), "skipped"))
        for key, value in {
            "head_sha": "b" * 40, "head_branch": "other", "head_repository": {"full_name": "other/fork"},
            "path": ".github/workflows/other.yml", "event": "pull_request",
            "status": "in_progress", "conclusion": "failure",
        }.items():
            with self.subTest(key=key):
                self.assertIsNone(read(dict(good_run(), **{key: value})))

    def test_running_worker_defers_before_network_or_docker_changes(self):
        with patch.object(worker, "inspect", return_value={"State": {"Status": "running"}}), \
             patch.object(worker, "compatible", return_value=True), \
             patch.object(worker, "approved_revision") as check, patch.object(worker, "docker") as docker:
            worker.update(False)
            check.assert_not_called()
            docker.assert_not_called()

    def test_race_restores_the_name_without_stopping_the_old_worker(self):
        with patch.object(worker, "inspect", return_value={"State": {"Status": "running"}}), \
             patch.object(worker, "docker") as docker:
            with self.assertRaises(RuntimeError):
                worker.swap(None, worker.CANDIDATE)
            self.assertEqual([c.args for c in docker.call_args_list], [
                ("container", "rename", worker.NAME, worker.BACKUP),
                ("container", "rename", worker.BACKUP, worker.NAME),
            ])

    def test_failed_promotion_restores_previous_name(self):
        with patch.object(worker, "inspect", return_value={"State": {"Status": "exited"}}), \
             patch.object(worker, "docker", side_effect=[None, RuntimeError("promotion rejected"), None]) as docker:
            with self.assertRaisesRegex(RuntimeError, "promotion rejected"):
                worker.swap(None, worker.CANDIDATE)
            self.assertEqual(docker.call_args_list[-1].args, ("container", "rename", worker.BACKUP, worker.NAME))


if __name__ == "__main__":
    unittest.main()
