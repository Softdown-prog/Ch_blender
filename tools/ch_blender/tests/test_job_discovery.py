import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"tools/ch_blender"))
from job_discovery import PREFIX, discover, read_tree, select_changed, select_manual, resolve_job_path


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name).resolve()
        self.git("init","-q")
        self.git("config","user.email","test@example.invalid")
        self.git("config","user.name","Test")
        self.queue=self.root/PREFIX
        self.queue.mkdir(parents=True)
        self.old=self.queue/"prop.example.job.json"
        self.old.write_text("{}")
        self.before=self.commit()

    def git(self,*args):
        return subprocess.check_output(["git",*args],cwd=self.root,text=True).strip()

    def commit(self):
        self.git("add","-A")
        self.git("commit","-qm","fixture")
        return self.git("rev-parse","HEAD")

    def relocate(self):
        dest=self.queue/"prop"/self.old.name
        dest.parent.mkdir()
        self.old.rename(dest)
        return dest

    def selection(self):
        after=self.commit()
        return select_changed(read_tree(self.root,self.before),read_tree(self.root,after))

    def test_pure_move_does_not_enqueue(self):
        dest=self.relocate()
        self.assertEqual(self.selection(),[])
        self.assertEqual(discover(self.queue),[dest])
        self.assertEqual(resolve_job_path(self.root,self.old),dest)
        self.assertEqual(select_manual(self.root,self.old.relative_to(self.root).as_posix()),[dest.relative_to(self.root).as_posix()])

    def test_move_and_edit_enqueues(self):
        dest=self.relocate()
        dest.write_text('{"new":true}')
        self.assertEqual(self.selection(),[dest.relative_to(self.root).as_posix()])

    def test_new_and_changed_select_both(self):
        self.old.write_text('{"new":true}')
        new=self.queue/"other.job.json"
        new.write_text("{}")
        self.assertEqual(len(self.selection()),2)

    def test_deletion_not_enqueued(self):
        self.old.unlink()
        self.assertEqual(self.selection(),[])

    def test_duplicate_filename_rejected(self):
        other=self.queue/"prop"/self.old.name
        other.parent.mkdir()
        other.write_text("{}")
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            read_tree(self.root,self.commit())

    def test_invalid_paths(self):
        for value in ("../secret.job.json", PREFIX+"../secret.job.json", PREFIX+"x//y.job.json", PREFIX+"x\\y.job.json"):
            with self.assertRaises(ValueError):
                select_manual(self.root,value)
        with self.assertRaises(ValueError):
            read_tree(self.root,"0"*39)

    def test_inventory_limits_and_unique_filenames(self):
        queue=ROOT/PREFIX
        entries=discover(queue)
        self.assertGreater(len(entries),300)
        self.assertEqual(len(entries),len(set(p.name for p in entries)))
        for directory in {p.parent for p in entries}|{queue}:
            self.assertLessEqual(len(list(directory.iterdir())),200)


if __name__=="__main__":
    unittest.main()
