# -*- coding: utf-8 -*-

import subprocess
import sys

import pytest

TEXT = "Café se trouve près de la gare et le thé est très bon, vraiment. " * 10
HTML = '<html><head><meta charset="iso-8859-1"></head><body><p>%s</p></body></html>' % TEXT


def run_cli(*args, stdin=None, check=True):
    return subprocess.run(
        [sys.executable, "-m", "justext", "-s", "French", *args],
        input=stdin,
        capture_output=True,
        check=check,
    )


def test_file_in_declared_encoding(tmp_path):
    path = tmp_path / "page.html"
    path.write_bytes(HTML.encode("iso-8859-1"))

    assert TEXT.strip() in run_cli(str(path)).stdout.decode("utf8")


def test_stdin_in_declared_encoding():
    assert TEXT.strip() in run_cli(stdin=HTML.encode("iso-8859-1")).stdout.decode("utf8")


@pytest.mark.parametrize("enc_errors", ["strict", "ignore", "replace"])
def test_enc_errors_applies_to_invalid_bytes(tmp_path, enc_errors):
    path = tmp_path / "page.html"
    path.write_bytes(b"<p>" + TEXT.encode("utf8") + b"\xff</p>")

    result = run_cli("--enc-errors=" + enc_errors, str(path), check=False)

    assert (result.returncode != 0) == (enc_errors == "strict")
    assert b"Traceback" not in result.stderr
