#!/usr/bin/env python3

import html
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

import justext
import justext.core
from justext.utils import normalize_words

# the page declares UTF-8, the locale of the web server may differ
sys.stdout.reconfigure(encoding="utf-8")

ANY_LANGUAGE = "-Any_language-"
STOPLISTS = [ANY_LANGUAGE] + sorted(justext.get_stoplists())

# get form values
form = urllib.parse.parse_qs(os.environ.get("QUERY_STRING", ""))


def getfirst(name, default=None):
    return form.get(name, [default])[0]


url = getfirst("url", "").strip()
language = getfirst("language")
no_headings = getfirst("no_headings", justext.core.NO_HEADINGS_DEFAULT)
length_low_str = getfirst("length_low", str(justext.core.LENGTH_LOW_DEFAULT))
length_high_str = getfirst("length_high", str(justext.core.LENGTH_HIGH_DEFAULT))
stopwords_low_str = getfirst("stopwords_low", str(justext.core.STOPWORDS_LOW_DEFAULT))
stopwords_high_str = getfirst("stopwords_high", str(justext.core.STOPWORDS_HIGH_DEFAULT))
max_link_density_str = getfirst("max_link_density", str(justext.core.MAX_LINK_DENSITY_DEFAULT))
# empty means no limit
max_good_distance_str = getfirst("max_good_distance", "")
max_heading_distance_str = getfirst("max_heading_distance", str(justext.core.MAX_HEADING_DISTANCE_DEFAULT))


class FormInputError(Exception):
    pass


try:
    # parse form values
    input_errors = []
    try:
        length_low = int(length_low_str)
    except ValueError:
        input_errors.append("Length low: integer value required")
    try:
        length_high = int(length_high_str)
    except ValueError:
        input_errors.append("Length high: integer value required")
    try:
        stopwords_low = float(stopwords_low_str)
    except ValueError:
        input_errors.append("Stopwords low: float value required")
    try:
        stopwords_high = float(stopwords_high_str)
    except ValueError:
        input_errors.append("Stopwords high: float value required")
    try:
        max_link_density = float(max_link_density_str)
    except ValueError:
        input_errors.append("Max link density: float value required")
    try:
        max_good_distance = int(max_good_distance_str) if max_good_distance_str else None
    except ValueError:
        input_errors.append("Max good distance: integer value required")
    try:
        max_heading_distance = int(max_heading_distance_str)
    except ValueError:
        input_errors.append("Max heading distance: integer value required")

    sl_options = []
    for stoplist in STOPLISTS:
        if stoplist == language:
            selected = 'selected="selected"'
        else:
            selected = ""
        sl_options.append(f'<option value="{stoplist}" {selected}>{stoplist.replace("_", " ")}</option>')
    select_language_options = "\n".join(sl_options)

    if no_headings:
        no_headings_checked = 'checked="checked"'
    else:
        no_headings_checked = ""

    if input_errors:
        raise FormInputError("</br>\n".join(input_errors))

    # process the URL, prepare for output
    processed_page = []
    if url:
        # urlopen() reads file:// and other schemes too, never expose the local files
        if urllib.parse.urlsplit(url).scheme not in ("http", "https"):
            raise FormInputError("Only http:// and https:// URLs are supported")
        try:
            html_text = urllib.request.urlopen(url).read()  # noqa: S310 - the scheme is checked above
        except (ValueError, urllib.error.URLError) as e:
            raise FormInputError(f"Unable to retrieve the URL: {html.escape(str(e))}")

        if language in STOPLISTS and language != ANY_LANGUAGE:
            stoplist = justext.get_stoplist(language)
        else:
            stoplist = set()
            stopwords_low = 0
            stopwords_high = 0
        paragraphs = justext.justext(
            html_text,
            stoplist,
            length_low=length_low,
            length_high=length_high,
            stopwords_low=stopwords_low,
            stopwords_high=stopwords_high,
            max_link_density=max_link_density,
            max_good_distance=max_good_distance,
            max_heading_distance=max_heading_distance,
            no_headings=no_headings,
            enc_errors="ignore",
        )

        for i, paragraph in enumerate(paragraphs):
            word_sequence = []
            for word in paragraph.text.split():
                encoded_word = html.escape(word)
                if normalize_words(word) in stoplist:
                    word_sequence.append(f'<span class="stopword">{encoded_word}</span>')
                else:
                    word_sequence.append(encoded_word)
            text = " ".join(word_sequence)
            if paragraph.class_type == "good":
                if paragraph.heading:
                    class_ = "heading"
                else:
                    class_ = "good"
            else:
                class_ = "bad"
            processed_page.append(f'<div id="pd{i}" class="paragraph_details {class_}">')
            processed_page.append("<table>")
            processed_page.append(
                f'<tr class="odd"><td class="attr">final class</td><td class="value">{paragraph.class_type}</td></tr>'
            )
            processed_page.append(
                f'<tr class="even"><td class="attr">cotext-free class</td><td class="value">{paragraph.cf_class}</td></tr>'
            )
            processed_page.append(
                f'<tr class="odd"><td class="attr">heading</td><td class="value">{paragraph.heading}</td></tr>'
            )
            processed_page.append(
                f'<tr class="even"><td class="attr">length (in characters)</td><td class="value">{len(paragraph.text)}</td></tr>'
            )
            processed_page.append(
                '<tr class="odd"><td class="attr">number of characters within links</td>'
                f'<td class="value">{paragraph.chars_count_in_links}</td></tr>'
            )
            processed_page.append(
                f'<tr class="even"><td class="attr">link density</td><td class="value">{paragraph.links_density():.3f}</td></tr>'
            )
            processed_page.append(
                f'<tr class="odd"><td class="attr">number of words</td><td class="value">{paragraph.words_count}</td></tr>'
            )
            processed_page.append(
                '<tr class="even"><td class="attr">number of stopwords</td>'
                f'<td class="value">{paragraph.stopwords_count(stoplist)}</td></tr>'
            )
            processed_page.append(
                f'<tr class="odd"><td class="attr">stopword density</td><td class="value">{paragraph.stopwords_density(stoplist):.3f}</td></tr>'
            )
            processed_page.append(f'<tr class="even"><td colspan="2" class="value">{paragraph.dom_path}</td></tr>')
            processed_page.append("</table>")
            processed_page.append("</div>")
            processed_page.append(
                f'<p class="{class_}" onmouseover="show_paragraph_details(this, \'pd{i}\');"'
                f" onmouseout=\"hide_paragraph_details(this, 'pd{i}');\">{text}</p>"
            )
except FormInputError as e:
    error = f'<div id="error">{e}</div>'
else:
    error = ""


# header + input form
print("Content-type: text/html")
print()
print(
    f"""<html>
<head>
<meta http-equiv="Content-Type" content="text/html; charset=utf-8" />
<link rel="stylesheet" type="text/css" href="style.css" />
<script type="text/javascript" src="script.js"></script>
<title>jusText demo</title>
</head>
<body>
<h1>jusText demo</h1>
<div class="description">
jusText is a heuristic based boilerplate removal tool.
See the project page at <a href="http://corpus.tools/wiki/Justext">Corpus tools</a>.
</div>
<form action="." method="get">
<fieldset>
{error}
<div id="basic_options">
<table>
  <tr>
    <td class="label">URL</td>
    <td><input name="url" type="text" value="{html.escape(url)}" class="wide" /></td>
  </tr>
  <tr>
    <td class="label">Language</td>
    <td><select name="language" />{select_language_options}</select></td>
  </tr>
</table>
</div>
<div id="advanced_options">
<hr/>
<table>
  <tr>
    <td>No headings</td>
    <td><input type="checkbox" name="no_headings" {no_headings_checked} /></td>
  </tr>
  <tr>
    <td>Length low</td>
    <td><input name="length_low" type="text" value="{html.escape(length_low_str)}" /></td>
  </tr>
  <tr>
    <td>Length high</td>
    <td><input name="length_high" type="text" value="{html.escape(length_high_str)}" /></td>
  </tr>
  <tr>
    <td>Stopwords low</td>
    <td><input name="stopwords_low" type="text" value="{html.escape(stopwords_low_str)}" /></td>
  </tr>
  <tr>
    <td>Stopwords high</td>
    <td><input name="stopwords_high" type="text" value="{html.escape(stopwords_high_str)}" /></td>
  </tr>
  <tr>
    <td>Max link density</td>
    <td><input name="max_link_density" type="text" value="{html.escape(max_link_density_str)}" /></td>
  </tr>
  <tr>
    <td>Max good paragraph distance</td>
    <td><input name="max_good_distance" type="text" value="{html.escape(max_good_distance_str)}" /></td>
  </tr>
  <tr>
    <td>Max heading distance</td>
    <td><input name="max_heading_distance" type="text" value="{html.escape(max_heading_distance_str)}" /></td>
  </tr>
</table>
</div>
<hr/>
<div>
  <input id="submit" type="submit" />
  <a href="javascript:show_advanced();" id="show_advanced_link">Show advanced options</a>
  <a href="javascript:hide_advanced();" id="hide_advanced_link" style="display: none">Hide advanced options</a>
</div>
</fieldset>
</form>
"""
)

# output or processing
if url and not error:
    print(
        """
<p>
  <a href="javascript:hide_boilerplate();" id="hide_boilerplate_link">Hide boilerplate</a>
  <a href="javascript:show_boilerplate();" id="show_boilerplate_link" style="display: none">Show boilerplate</a>
</p>
<div id="output_wrapper">
{}
</div>
""".format("\n".join(processed_page))
    )

# footer
print("""<div id="footer">
<hr/>
(c) Jan Pomikalek &lt;<a href="mailto:xpomikal@fi.muni.cz">xpomikal@fi.muni.cz</a>&gt;,
<a href="http://nlp.fi.muni.cz/en">NLPlab</a>, FI MU
</div>
</body>
</html>""")
