from importlib.metadata import version

import justext


def test_package_version_matches_module_version():
    assert version("jusText") == justext.__version__
