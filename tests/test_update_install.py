"""In-app updates: only an installed, Standard-mode copy updates itself; the Mac swap puts the new app in place."""
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import maintain  # noqa: E402


class UpdateInstallTest(unittest.TestCase):
    def test_source_copy_cannot_install(self):
        self.assertFalse(maintain.can_install())  # running from source in the tests
        r = maintain.install_update()
        self.assertEqual(r["state"], "error")
        maintain.INSTALL.update(state="", error="")

    def test_status_reports_install(self):
        u = maintain.status()["update"]
        self.assertIn("can_install", u)
        self.assertIn("state", u["install"])

    def test_finds_the_mac_bundle(self):
        d = tempfile.mkdtemp()
        app = os.path.join(d, "GRIT AI Office.app")
        code = os.path.join(app, "Contents", "Resources", "app")
        os.makedirs(code)
        old = (maintain.IS_MAC, maintain.IS_WIN, maintain.OFFICIAL)
        try:
            maintain.IS_MAC, maintain.IS_WIN, maintain.OFFICIAL = True, False, code
            self.assertEqual(maintain.app_bundle(), app)
            maintain.OFFICIAL = d
            self.assertEqual(maintain.app_bundle(), "")
        finally:
            maintain.IS_MAC, maintain.IS_WIN, maintain.OFFICIAL = old

    @unittest.skipIf(os.name == "nt" or not maintain.__file__.endswith(".py"), "shell script, read from the source")
    def test_mac_swap_script(self):
        d = tempfile.mkdtemp()
        dest = os.path.join(d, "GRIT AI Office's.app")
        for root, tag in ((dest, "old"), (dest + ".new", "new")):
            os.makedirs(os.path.join(root, "Contents", "Resources", "python", "bin"))
            py = os.path.join(root, "Contents", "Resources", "python", "bin", "python3")
            with open(py, "w") as f:
                f.write("#!/bin/sh\necho %s \"$@\" > '%s/ran'\n" % (tag, d))
            os.chmod(py, 0o755)
        # the part of _prepare_mac that writes the script (the disk image steps need a Mac)
        src = open(maintain.__file__).read()
        start = src.index('    script = os.path.join(folder, "swap.sh")')
        end = src.index('    return ["/bin/sh", script]')
        gone = subprocess.Popen([sys.executable, "-c", "pass"])
        gone.wait()

        class OS:
            path = os.path
            chmod = staticmethod(os.chmod)
            getpid = staticmethod(lambda: gone.pid)
        ns = {"os": OS, "folder": d, "dest": dest, "new": dest + ".new", "open": open}
        exec("def write():\n" + src[start:end] + "    return script\n", ns)
        subprocess.run(["/bin/sh", ns["write"]()], timeout=30, check=True)
        self.assertTrue(open(os.path.join(d, "ran")).read().startswith("new "))
        self.assertTrue(os.path.isdir(dest))
        self.assertFalse(os.path.exists(dest + ".new") or os.path.exists(dest + ".old"))


if __name__ == "__main__":
    unittest.main()
