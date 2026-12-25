import codecs
import os
import re
import sys
import urllib.request
from html import escape

from .core import *
from .utils import get_stoplist, get_stoplists


def usage():
    progname = os.path.basename(sys.argv[0])
    return f"""Usage: {progname} -s STOPLIST [OPTIONS] [HTML_FILE]
Convert HTML to plain text and remove boilerplate.

  -o OUTPUT_FILE   if not specified, output is written to stdout
  --encoding=...   default character encoding to be used if not specified
                   in the HTML meta tags (default: {DEFAULT_ENCODING})
  --enc-force      force specified encoding, ignore HTML meta tags
  --enc-errors=... errors handling for character encoding conversion:
                     strict: fail on error
                     ignore: ignore characters which can't be converted
                     replace: replace characters which can't be converted
                              with U+FFFD unicode replacement characters
                   (default: {DEFAULT_ENC_ERRORS})
  --format=...     output format; possible values:
                     default: one paragraph per line, each preceded with
                              <p> or <h> (headings)
                     boilerplate: same as default, except for boilerplate
                                  paragraphs are included, too, preceded
                                  with <b>
                     detailed: one paragraph per line, each preceded with
                               <p> tag containing detailed information
                               about classification as attributes
                     krdwrd: KrdWrd compatible format
  --no-headings    disable special handling of headings
  --list-stoplists print a list of inbuilt stoplists and exit
  -V, --version    print version information and exit
  -h, --help       display this help and exit

If no HTML_FILE specified, input is read from stdin.

STOPLIST must be one of the following:
  - one of the inbuilt stoplists; see:
      {progname} --list-stoplists
  - path to a file with the most frequent words for given language,
    one per line, in UTF-8 encoding
  - None - this activates a language-independent mode

Advanced options:
  --length-low=INT (default {LENGTH_LOW_DEFAULT:d})
  --length-high=INT (default {LENGTH_HIGH_DEFAULT:d})
  --stopwords-low=FLOAT (default {STOPWORDS_LOW_DEFAULT:f})
  --stopwords-high=FLOAT (default {STOPWORDS_HIGH_DEFAULT:f})
  --max-link-density=FLOAT (default {MAX_LINK_DENSITY_DEFAULT:f})
  --max-heading-distance=INT (default {MAX_HEADING_DISTANCE_DEFAULT:d})
  --max-good-distance=INT (default no limit)
"""


def output_default(paragraphs, fp=sys.stdout, no_boilerplate=True):
    """
    Outputs the paragraphs as:
    <tag> text of the first paragraph
    <tag> text of the second paragraph
    ...
    where <tag> is <p>, <h> or <b> which indicates
    standard paragraph, heading or boilerplate respecitvely.
    """
    for paragraph in paragraphs:
        if paragraph.class_type == "good":
            if paragraph.heading:
                tag = "h"
            else:
                tag = "p"
        elif no_boilerplate:
            continue
        else:
            tag = "b"

        print(f"<{tag}> {escape(paragraph.text, quote=False)}", file=fp)


def output_detailed(paragraphs, fp=sys.stdout):
    """
    Same as output_default, but only <p> tags are used and the following
    attributes are added: class, cfclass and heading.
    """
    for paragraph in paragraphs:
        print(
            f'<p class="{paragraph.class_type}" cfclass="{paragraph.cf_class}" heading="{int(paragraph.heading)}"'
            f' xpath="{paragraph.xpath}"> {escape(paragraph.text, quote=False)}',
            file=fp,
        )


def output_krdwrd(paragraphs, fp=sys.stdout):
    """
    Outputs the paragraphs in a KrdWrd compatible format:
    class<TAB>first text node
    class<TAB>second text node
    ...
    where class is 1, 2 or 3 which means
    boilerplate, undecided or good respectively. Headings are output as
    undecided.
    """
    for paragraph in paragraphs:
        if paragraph.class_type in ("good", "neargood"):
            if paragraph.heading:
                cls = 2
            else:
                cls = 3
        else:
            cls = 1

        for text_node in paragraph.text_nodes:
            print(f"{cls}\t{text_node.strip()}", file=fp)


def main():
    import getopt

    from justext import __version__ as VERSION

    try:
        opts, args = getopt.getopt(
            sys.argv[1:],
            "o:s:hV",
            [
                "encoding=",
                "enc-force",
                "enc-errors=",
                "format=",
                "no-headings",
                "help",
                "version",
                "length-low=",
                "length-high=",
                "stopwords-low=",
                "stopwords-high=",
                "max-link-density=",
                "max-heading-distance=",
                "max-good-distance=",
                "list-stoplists",
            ],
        )
    except getopt.GetoptError as e:
        print(e, file=sys.stderr)
        print(usage(), file=sys.stderr)
        sys.exit(1)

    stream_writer = codecs.lookup("utf8")[-1]
    fp_out = stream_writer(sys.stdout.buffer)
    stoplist = None
    format = "default"
    no_headings = False
    length_low = LENGTH_LOW_DEFAULT
    length_high = LENGTH_HIGH_DEFAULT
    stopwords_low = STOPWORDS_LOW_DEFAULT
    stopwords_high = STOPWORDS_HIGH_DEFAULT
    max_link_density = MAX_LINK_DENSITY_DEFAULT
    max_heading_distance = MAX_HEADING_DISTANCE_DEFAULT
    max_good_distance = MAX_GOOD_DISTANCE_DEFAULT
    encoding = None
    default_encoding = DEFAULT_ENCODING
    force_default_encoding = False
    enc_errors = DEFAULT_ENC_ERRORS

    try:
        for o, a in opts:
            if o in ("-h", "--help"):
                print(usage())
                sys.exit(0)
            if o in ("-V", "--version"):
                print(
                    f"{os.path.basename(sys.argv[0])}: jusText v{VERSION}\n\nCopyright (c) 2011 Jan Pomikalek <jan.pomikalek@gmail.com>"
                )
                sys.exit(0)
            elif o == "--list-stoplists":
                print("\n".join(sorted(get_stoplists())))
                sys.exit(0)
            elif o == "-o":
                try:
                    # newline="" keeps "\n" on Windows too
                    fp_out = open(a, "w", encoding="utf8", newline="")  # noqa: SIM115 - written until exit
                except OSError as e:
                    raise JustextInvalidOptions(f"Can't open {a} for writing: {e}")
            elif o == "-s":
                if a.lower() == "none":
                    stoplist = set()
                else:
                    if os.path.isfile(a):
                        try:
                            with open(a, encoding="utf-8-sig") as fp_stoplist:
                                stoplist = fp_stoplist.readlines()
                        except OSError as e:
                            raise JustextInvalidOptions(f"Can't open {a} for reading: {e}")
                        except UnicodeDecodeError as e:
                            raise JustextInvalidOptions(
                                f"Unicode decoding error when reading the stoplist (probably not in UTF-8): {e}"
                            )
                    elif a in get_stoplists():
                        stoplist = get_stoplist(a)
                    else:
                        if re.match(r"^\w*$", a):
                            # only alphabetical chars, probably misspelled or
                            # unsupported language
                            available = "\n".join(sorted(get_stoplists()))
                            raise JustextInvalidOptions(f"Unknown stoplist: {a}\nAvailable stoplists:\n{available}")
                        else:
                            # probably incorrectly specified path
                            raise JustextInvalidOptions(f"File not found: {a}")
            elif o == "--encoding":
                try:
                    default_encoding = a
                    "".encode(default_encoding)
                except LookupError:
                    raise JustextInvalidOptions(f"Uknown character encoding: {a}")
            elif o == "--enc-force":
                force_default_encoding = True
            elif o == "--enc-errors":
                if a.lower() in ["strict", "ignore", "replace"]:
                    enc_errors = a.lower()
                else:
                    raise JustextInvalidOptions(f"Invalid --enc-errors value: {a}")
            elif o == "--format":
                if a in ["default", "boilerplate", "detailed", "krdwrd"]:
                    format = a
                else:
                    raise JustextInvalidOptions(f"Uknown output format: {a}")
            elif o == "--no-headings":
                no_headings = True
            elif o == "--length-low":
                try:
                    length_low = int(a)
                except ValueError:
                    raise JustextInvalidOptions(f"Invalid value for {o}: '{a}'. Integer expected.")
            elif o == "--length-high":
                try:
                    length_high = int(a)
                except ValueError:
                    raise JustextInvalidOptions(f"Invalid value for {o}: '{a}'. Integer expected.")
            elif o == "--stopwords-low":
                try:
                    stopwords_low = float(a)
                except ValueError:
                    raise JustextInvalidOptions(f"Invalid value for {o}: '{a}'. Float expected.")
            elif o == "--stopwords-high":
                try:
                    stopwords_high = float(a)
                except ValueError:
                    raise JustextInvalidOptions(f"Invalid value for {o}: '{a}'. Float expected.")
            elif o == "--max-link-density":
                try:
                    max_link_density = float(a)
                except ValueError:
                    raise JustextInvalidOptions(f"Invalid value for {o}: '{a}'. Float expected.")
            elif o == "--max-heading-distance":
                try:
                    max_heading_distance = int(a)
                except ValueError:
                    raise JustextInvalidOptions(f"Invalid value for {o}: '{a}'. Integer expected.")
            elif o == "--max-good-distance":
                try:
                    max_good_distance = int(a)
                except ValueError:
                    raise JustextInvalidOptions(f"Invalid value for {o}: '{a}'. Integer expected.")

        if force_default_encoding:
            encoding = default_encoding

        if stoplist is None:
            raise JustextInvalidOptions("No stoplist specified.")

        if not stoplist:
            # empty stoplist, switch to language-independent mode
            stopwords_high = 0
            stopwords_low = 0

        document_source = args[0] if args else None
        if document_source:
            try:
                if re.match(r"[^:/]+://", document_source):
                    # the user picks the URL, so file:// and other schemes are fine
                    with urllib.request.urlopen(document_source) as fp_in:  # noqa: S310
                        html_text = fp_in.read()
                else:
                    with open(document_source, "rb") as fp_in:
                        html_text = fp_in.read()
            except OSError as e:  # URLError is an OSError too
                raise JustextInvalidOptions(f"Can't open {document_source} for reading: {e}")
        else:
            # read the input as bytes, so the encoding is detected by justext() and not by the locale
            html_text = sys.stdin.buffer.read()

        paragraphs = justext(
            html_text,
            stoplist,
            length_low,
            length_high,
            stopwords_low,
            stopwords_high,
            max_link_density,
            max_heading_distance,
            no_headings,
            encoding,
            default_encoding,
            enc_errors,
            max_good_distance=max_good_distance,
        )
        if format == "default":
            output_default(paragraphs, fp_out)
        elif format == "boilerplate":
            output_default(paragraphs, fp_out, no_boilerplate=False)
        elif format == "detailed":
            output_detailed(paragraphs, fp_out)
        elif format == "krdwrd":
            output_krdwrd(paragraphs, fp_out)
        else:
            # this should not happen; format checked when parsing options
            raise AssertionError(f"Unknown format: {format}")

    except JustextError as e:
        print(f"{os.path.basename(sys.argv[0])}: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
