"""Unit tests for package structure"""

import importlib
from pathlib import Path
import unittest


class TestProjectStructure(unittest.TestCase):
    PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent

    def test_packages_are_importable(self) -> None:
        packages: tuple[str, ...] = (
            "src",
            "src.auth",
            "src.core",
            "src.devices",
            "src.engine",
            "src.integrity",
            "src.logging",
            "src.storage",
        )
        for package_name in packages:
            with self.subTest(package=package_name):
                module = importlib.import_module(package_name)
                self.assertIsNotNone(module)

    def test_version_matches_current(self) -> None:
        src_module = importlib.import_module("src")
        self.assertEqual(src_module.__version__, "0.0.3")

    def test_renamed_modules_are_importable(self) -> None:
        modules: tuple[str, ...] = (
            "src.engine.transfer_engine",
            "src.integrity.integrity_supervisor",
            "src.logging.transaction_logs",
        )
        for module_name in modules:
            with self.subTest(module=module_name):
                module = importlib.import_module(module_name)
                self.assertIsNotNone(module)

    def test_no_stray_init_py_files(self) -> None:
        for folder_name in ("src", "test"):
            folder: Path = self.PROJECT_ROOT / folder_name
            stray_files: list[Path] = list(folder.rglob("init.py"))
            with self.subTest(folder=folder_name):
                self.assertEqual(
                    stray_files,
                    [],
                    f"Found misspelled init.py files: {stray_files}",
                )


if __name__ == "__main__":
    unittest.main()
