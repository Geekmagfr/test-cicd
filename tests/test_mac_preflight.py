import pathlib
import plistlib
import sys
import unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
import mac_preflight as p

class PreflightTests(unittest.TestCase):
    def disk(self, path, **changes):
        data = {"MountPoint": path, "FilesystemType": "apfs", "Internal": False,
                "SolidState": False, "BusProtocol": "USB"}
        data.update(changes)
        return p.inspect_disk(path, data, lambda _: {"capacity_bytes": 100*p.GIB, "free_bytes": 80*p.GIB}, lambda x:x)

    def test_exact_mount(self):
        self.assertTrue(self.disk("/Volumes/Partage")["mounted"])

    def test_parent_mount_refused(self):
        self.assertFalse(self.disk("/Volumes/Partage", MountPoint="/")["mounted"])

    def test_symlink_refused(self):
        self.assertFalse(p.inspect_disk("/Volumes/Partage", {"MountPoint":"/Volumes/Partage"},
                                         realpath=lambda _: "/Volumes/Other")["mounted"])

    def test_missing_mount_no_space_probe(self):
        self.assertFalse(p.inspect_disk("/Volumes/Partage", {}, lambda _: self.fail("unexpected probe"))["mounted"])

    def status(self, external=None, internal=None, machine="arm64", memory=16*p.GIB):
        return p.assess(machine, memory, internal or self.disk("/System/Volumes/Data", Internal=True, SolidState=True),
                        external or self.disk("/Volumes/Partage"))

    def test_ready_is_not_authorization(self):
        result = self.status()
        self.assertEqual(result["status"], "preflight_ok")
        self.assertFalse(result["deployment_authorized"])

    def test_exfat_blocked(self):
        self.assertIn("external_filesystem_not_approved", self.status(self.disk("/Volumes/Partage", FilesystemType="exfat"))["blockers"])

    def test_missing_volume_blocked(self):
        self.assertIn("external_volume_not_mounted", self.status(self.disk("/Volumes/Partage", MountPoint="/"))["blockers"])

    def test_low_ssd(self):
        disk = self.disk("/System/Volumes/Data", Internal=True, SolidState=True)
        disk["free_bytes"] = 39*p.GIB
        self.assertIn("internal_free_below_pilot_budget", self.status(internal=disk)["blockers"])

    def test_unknown_internal(self):
        self.assertEqual(self.status(internal=self.disk("/System/Volumes/Data", Internal=None))["status"], "review_required")

    def test_unknown_usb(self):
        self.assertIn("external_usb_not_confirmed", self.status(self.disk("/Volumes/Partage", BusProtocol=None))["unknowns"])

    def test_unknown_memory(self):
        self.assertEqual(self.status(memory=None)["status"], "review_required")

    def test_wrong_architecture(self):
        self.assertIn("arm64_required", self.status(machine="x86_64")["blockers"])

    def test_plist_whitelist(self):
        info = {"MountPoint":"/Volumes/Partage", "SerialNumber":"secret"}
        data = p.disk_info("/Volumes/Partage", lambda *args: plistlib.dumps(info))
        self.assertNotIn("SerialNumber", p.inspect_disk("/Volumes/Partage", data, lambda _: {}, lambda x:x))

    def test_invalid_plist(self):
        self.assertEqual(p.disk_info("/", lambda *args: b"bad"), {})

    def test_unsupported_host(self):
        self.assertEqual(p.collect("/Volumes/Partage", system=lambda: "Linux")["status"], "unsupported_host")

    def test_volume_path_validation(self):
        self.assertEqual(p.volume_arg("/Volumes/Partage"), "/Volumes/Partage")
        for value in ("/", "/Volumes", "/Volumes/Partage/sub", "/Volumes/../Other", "/Volumes/Partage/"):
            with self.subTest(value=value), self.assertRaises(Exception):
                p.volume_arg(value)

if __name__ == "__main__":
    unittest.main()
