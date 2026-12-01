import importlib
import importlib.metadata

import justext


def test_version_comes_from_package_metadata():
    assert justext.__version__ == importlib.metadata.version("jusText")


def test_import_works_without_package_metadata(monkeypatch):
    def missing_metadata(name):
        raise importlib.metadata.PackageNotFoundError(name)

    monkeypatch.setattr(importlib.metadata, "version", missing_metadata)
    try:
        assert importlib.reload(justext).__version__ == "unknown"
    finally:
        monkeypatch.undo()
        importlib.reload(justext)
