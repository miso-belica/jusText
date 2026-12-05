import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlencode

import pytest

SCRIPT = Path(__file__).parent.parent / "web_demo" / "index.cgi"


def run_demo(query_string=""):
    env = dict(os.environ, QUERY_STRING=query_string, REQUEST_METHOD="GET")
    result = subprocess.run([sys.executable, str(SCRIPT)], env=env, capture_output=True, check=True)
    return result.stdout.decode("utf8")


@pytest.fixture
def page_url():
    text = "This sentence is the main content of the page and the reader should see it in the output. " * 3
    body = ("<html><body><p>%s</p></body></html>" % text).encode("utf8")

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    Thread(target=server.serve_forever, daemon=True).start()
    yield "http://127.0.0.1:%i/" % server.server_port
    server.shutdown()


def test_renders_the_form_with_the_stoplists():
    page = run_demo()

    assert page.startswith("Content-type: text/html")
    assert '<option value="English" >English</option>' in page


def test_marks_the_paragraphs_of_the_page(page_url):
    page = run_demo(urlencode({"url": page_url, "language": "English"}))

    assert '<div id="error">' not in page
    assert '<p class="good"' in page
    assert '<span class="stopword">main</span> content' in page


def test_refuses_to_read_local_files():
    page = run_demo(urlencode({"url": SCRIPT.as_uri(), "language": "English"}))

    assert '<div id="error">' in page
    assert "STOPLISTS" not in page


def test_escapes_the_form_values():
    page = run_demo(urlencode({"url": '"><script>alert(1)</script>', "length_low": "<b>"}))

    assert "<script>alert(1)" not in page
    assert 'value="&lt;b&gt;"' in page


def test_writes_utf8_whatever_the_locale_is():
    env = dict(os.environ, QUERY_STRING=urlencode({"url": "ftp://ľščťž"}), PYTHONIOENCODING="ascii")
    result = subprocess.run([sys.executable, str(SCRIPT)], env=env, capture_output=True, check=True)

    assert 'value="ftp://ľščťž"' in result.stdout.decode("utf8")
