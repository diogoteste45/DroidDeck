import importlib.machinery
import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / "linuxfs/overlay/usr/local/bin/droiddeck-perf-profile"
loader = importlib.machinery.SourceFileLoader("perf_profile", str(path))
spec = importlib.util.spec_from_loader(loader.name, loader)
profile = importlib.util.module_from_spec(spec)
loader.exec_module(profile)


class PerfProfileTest(unittest.TestCase):
    def test_stat_with_spaces_and_parentheses(self):
        fields = ["0"] * 22
        fields[0] = "S"
        fields[1] = "12"
        fields[11:13] = ["30", "10"]
        fields[17] = "3"
        fields[19] = "999"
        fields[21] = "200"
        self.assertEqual(profile.parse_stat("42 (a b) c) " + " ".join(fields)),
                         ("a b) c", 12, 999, 40, 3, 200))

    def test_groups_cpu_by_delta_and_ignores_reused_pid(self):
        old = {(2, 11): ("gamescope", 0, 2, 100), (3, 22): ("gamescope", 10000, 1, 50)}
        new = {(2, 11): ("gamescope", profile.HZ * 5, 2, 100),
               (3, 23): ("gamescope", 10000, 1, 50)}
        row = profile.aggregate(old, new, 5)["gamescope"]
        self.assertEqual(row, [100.0, 150 * profile.PAGE, 3, 2, 1])

    def test_webhelper_roles(self):
        self.assertEqual(profile.role("steamwebhelper", ["steamwebhelper", "--type=gpu-process"]),
                         "webhelper-gpu-process")
        self.assertEqual(profile.role("iddeck.launcher", ["com.droiddeck.launcher"]),
                         "android-app")
