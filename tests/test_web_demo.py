import os
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "web_demo" / "index.cgi"


def run_demo(query_string=""):
    env = dict(os.environ, QUERY_STRING=query_string, REQUEST_METHOD="GET")
    result = subprocess.run([sys.executable, str(SCRIPT)], env=env, capture_output=True, check=True)
    return result.stdout.decode("utf8")


def test_renders_the_form_with_the_stoplists():
    page = run_demo()

    assert page.startswith("Content-type: text/html")
    assert '<option value="English" >English</option>' in page
