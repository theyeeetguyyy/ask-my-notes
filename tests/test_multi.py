import os
import tempfile
import unittest

from rag.loader import load_from_folders


def write(folder, name, text):
    with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
        f.write(text)


class MultiFolderTests(unittest.TestCase):
    def test_single_folder_keeps_plain_paths(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "a.md", "hello")
            self.assertEqual([x.path for x in load_from_folders([d])], ["a.md"])

    def test_two_folders_with_same_file_name(self):
        with tempfile.TemporaryDirectory() as root:
            one, two = os.path.join(root, "work"), os.path.join(root, "home")
            os.mkdir(one)
            os.mkdir(two)
            write(one, "todo.md", "work stuff")
            write(two, "todo.md", "home stuff")
            paths = sorted(d.path for d in load_from_folders([one, two]))
        self.assertEqual(paths, ["home/todo.md", "work/todo.md"])


if __name__ == "__main__":
    unittest.main()
