# Sphinx configuration of the Buildroot manual
#
# The manual is built with "make manual" (see docs/manual/manual.mk), or
# by Read the Docs (see .readthedocs.yaml).

import datetime
import os
import re
import subprocess
import time
import types

from sphinx import addnodes
from sphinx.util.console import darkgreen
from sphinx.util.nodes import inline_all_toctrees

TOPDIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))


def br2_version():
    """Return the Buildroot version.

    make gives it in the environment. Read the Docs does not run make,
    so read it from the Makefile.
    """
    version = os.environ.get('BR2_VERSION')
    if version:
        return version
    with open(os.path.join(TOPDIR, 'Makefile')) as f:
        m = re.search(r'^export BR2_VERSION := (\S+)', f.read(), re.M)
    return m.group(1) if m else 'unknown'


def git_revision():
    try:
        return subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=TOPDIR,
                              capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return 'unknown'


def build_date():
    # SOURCE_DATE_EPOCH makes the release manual reproducible
    epoch = int(os.environ.get('SOURCE_DATE_EPOCH', time.time()))
    return datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc).strftime('%Y-%m-%d')


def write_single(builder, _docnames):
    """Write the whole manual in a single text file."""
    root = builder.config.root_doc
    tree = inline_all_toctrees(builder, set(), root, builder.env.get_doctree(root),
                               darkgreen, [root])
    # The text writer does not know the markers of the inlined documents
    for node in list(tree.findall(addnodes.start_of_file)):
        node.replace_self(node.children)
    tree['docname'] = root
    builder.env.resolve_references(tree, root, builder)
    builder.write_doc(root, tree)


def single_text(app):
    """With "-b text -t single", make a single text file."""
    if app.builder.name == 'text' and app.tags.has('single'):
        app.builder.get_outdated_docs = lambda: 'all documents'
        app.builder.write_documents = types.MethodType(write_single, app.builder)


def add_banner(app, docname, source):
    """Add the version banner to the first page, and the logo to the
    first page of the HTML manual. The PDF has the logo on its title
    page."""
    if docname != app.config.root_doc:
        return
    title, _, text = source[0].partition('\n\n')
    banner = (f'Buildroot {br2_version()} manual generated on '
              f'{build_date()}\nfrom git revision {git_revision()}')
    if app.builder.format == 'html':
        text = text.replace('```{toctree}',
                            '![](../images/logo.png)\n\n```{toctree}', 1)
    source[0] = '\n\n'.join([title, banner, text])


def reread_root_doc(app, env, added, changed, removed):
    """The first page depends on the output format. Read the Docs builds
    all the formats with the same doctrees: read the first page again
    when the format changes."""
    if getattr(env, 'br2_format', None) == app.builder.format:
        return []
    env.br2_format = app.builder.format
    return [app.config.root_doc]


def setup(app):
    app.connect('source-read', add_banner)
    app.connect('env-get-outdated', reread_root_doc)
    app.connect('builder-inited', single_text)


project = 'Buildroot'
author = 'The Buildroot developers'
copyright = author
release = br2_version()
version = release
root_doc = 'index'

extensions = ['myst_parser']
myst_enable_extensions = ['colon_fence', 'deflist']
myst_url_schemes = ['http', 'https', 'ftp', 'mailto', 'irc']
exclude_patterns = ['requirements.txt']

# Most code blocks are not of a single language
highlight_language = 'none'

html_theme = 'sphinx_rtd_theme'
html_title = f'Buildroot {release} manual'
html_logo = '../images/logo.png'
html_static_path = ['_static']
html_css_files = ['buildroot.css']
html_favicon = '../website/favicon.png'

latex_logo = '../images/logo.png'
# The title page: everything centered, the logo on top
LATEX_TITLEPAGE = r'''
\makeatletter
\renewcommand{\sphinxmaketitle}{%
  \let\sphinxrestorepageanchorsetting\relax
  \ifHy@pageanchor\def\sphinxrestorepageanchorsetting{\Hy@pageanchortrue}\fi
  \hypersetup{pageanchor=false}%
  \begin{titlepage}%
    \begingroup
      \def\endgraf{ }\def\and{\& }%
      \pdfstringdefDisableCommands{\def\\{, }}%
      \hypersetup{pdfauthor={\@author}, pdftitle={\@title}}%
    \endgroup
    \centering
    \py@HeaderFamily
    \vspace*{2cm}
    \sphinxincludegraphics[width=6cm]{logo.png}\par
    \vspace{2cm}
    {\Huge \@title \par}
    \vspace{1cm}
    {\LARGE \py@release\releaseinfo \par}
    \vfill
    {\Large \@author \par}
    \vspace{0.5cm}
    {\large \@date \par}
  \end{titlepage}%
  \setcounter{footnote}{0}%
  \let\thanks\relax\let\maketitle\relax
  \clearpage
  \if@openright\cleardoublepage\else\clearpage\fi
  \sphinxrestorepageanchorsetting
}
\makeatother
'''
latex_elements = {
    # Plain LaTeX chapter titles, on the left
    'fncychap': '',
    'preamble': LATEX_TITLEPAGE,
}
latex_documents = [('index', 'manual.tex', 'The Buildroot user manual', author, 'manual')]
epub_basename = 'manual'
