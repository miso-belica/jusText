import subprocess
import sys

import pytest

TEXT = "Café se trouve près de la gare et le thé est très bon, vraiment. " * 10
HTML = f'<html><head><meta charset="iso-8859-1"></head><body><p>{TEXT}</p></body></html>'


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


def test_url_in_declared_encoding(tmp_path):
    path = tmp_path / "page.html"
    path.write_bytes(HTML.encode("iso-8859-1"))

    assert TEXT.strip() in run_cli(path.as_uri()).stdout.decode("utf8")


def test_stdin_in_declared_encoding():
    assert TEXT.strip() in run_cli(stdin=HTML.encode("iso-8859-1")).stdout.decode("utf8")


@pytest.mark.parametrize("enc_errors", ["strict", "ignore", "replace"])
def test_enc_errors_applies_to_invalid_bytes(tmp_path, enc_errors):
    path = tmp_path / "page.html"
    path.write_bytes(b"<p>" + TEXT.encode("utf8") + b"\xff</p>")

    result = run_cli("--enc-errors=" + enc_errors, str(path), check=False)

    assert (result.returncode != 0) == (enc_errors == "strict")
    assert b"Traceback" not in result.stderr
    if enc_errors == "strict":
        return
    output = result.stdout.decode("utf8")
    assert TEXT.strip() in output
    # "replace" keeps a replacement character for the invalid byte, "ignore" drops it
    assert ("\ufffd" in output) == (enc_errors == "replace")


def test_encoding_option_for_a_page_without_charset_meta(tmp_path):
    path = tmp_path / "page.html"
    path.write_bytes((f"<html><body><p>{TEXT}</p></body></html>").encode("iso-8859-1"))

    result = run_cli("--encoding=iso-8859-1", str(path))

    assert TEXT.strip() in result.stdout.decode("utf8")


def test_enc_force_overrides_the_declared_encoding(tmp_path):
    # the page claims to be utf-8 but really is iso-8859-1
    html = f'<html><head><meta charset="utf-8"></head><body><p>{TEXT}</p></body></html>'
    path = tmp_path / "page.html"
    path.write_bytes(html.encode("iso-8859-1"))

    result = run_cli("--encoding=iso-8859-1", "--enc-force", str(path))

    assert TEXT.strip() in result.stdout.decode("utf8")


def test_stoplist_file_and_output_file(tmp_path):
    stoplist = tmp_path / "stoplist.txt"
    stoplist.write_text("se\nde\nla\net\nle\nest\ntrès\n", encoding="utf8")
    page = tmp_path / "page.html"
    page.write_bytes(HTML.encode("iso-8859-1"))
    output = tmp_path / "output.txt"

    run_cli("-s", str(stoplist), "-o", str(output), str(page))

    assert output.read_text(encoding="utf8").startswith("<p> " + TEXT.strip())


def test_stoplist_file_not_in_utf8(tmp_path):
    stoplist = tmp_path / "stoplist.txt"
    stoplist.write_bytes("très\n".encode("utf-16"))

    result = run_cli("-s", str(stoplist), stdin=HTML.encode("iso-8859-1"), check=False)

    assert result.returncode == 1
    assert b"probably not in UTF-8" in result.stderr


def test_stdin_without_element_prints_nothing():
    result = run_cli(stdin=b"")

    assert result.stdout == b""


def test_stoplist_file_with_byte_order_mark(tmp_path):
    words = tmp_path / "words.txt"
    words.write_text("the\nand\non\nto\nwith\nin\n", encoding="utf-8-sig")
    page = tmp_path / "page.html"
    sentence = "the cat sat on the mat and the dog ran to the park with the ball in the sun "
    page.write_text(f"<html><body><p>{sentence * 4}</p></body></html>", encoding="utf8")

    result = subprocess.run(
        [sys.executable, "-m", "justext", "-s", str(words), "--format=detailed", str(page)],
        capture_output=True,
        check=True,
    )

    assert b'class="good"' in result.stdout
