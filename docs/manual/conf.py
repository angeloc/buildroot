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


# Board pages ----------------------------------------------------------------
#
# Every board readme (board/**/readme*.md) gets a page in the "Boards"
# section of the HTML manual. The pages are made in boards/ when the
# manual is built: they only include the readme and list the defconfigs
# that use it.

BOARDS_DIR = 'boards'


def board_readmes():
    """Return {readme path relative to TOPDIR: (vendor, page name)}."""
    readmes = {}
    board = os.path.join(TOPDIR, 'board')
    for root, dirs, files in os.walk(board):
        dirs.sort()
        for name in sorted(files):
            if re.match(r'readme.*\.md$', name):
                rel = os.path.relpath(os.path.join(root, name), TOPDIR)
                parts = rel.split(os.sep)[1:-1]
                suffix = name[len('readme'):-len('.md')].replace('_', '-')
                page = '-'.join(parts[1:]) + suffix
                readmes[rel] = (parts[0], page)
    return readmes


def board_defconfigs(readmes):
    """Return {readme: [defconfigs]} and the defconfigs with no readme."""
    texts = {}
    for readme in readmes:
        with open(os.path.join(TOPDIR, readme)) as f:
            texts[readme] = f.read()
    dirs = {os.path.dirname(r): r for r in readmes}
    found = {r: [] for r in readmes}
    orphans = []
    configs = os.path.join(TOPDIR, 'configs')
    for name in sorted(os.listdir(configs)):
        if not name.endswith('_defconfig'):
            continue
        with open(os.path.join(configs, name)) as f:
            paths = set(re.findall(r'board/[\w.+/-]+', f.read()))
        # The readme closest to the files the defconfig uses
        matches = set()
        for path in paths:
            d = os.path.dirname(path)
            while d not in dirs and '/' in d:
                d = os.path.dirname(d)
            if d in dirs:
                matches.add(dirs[d])
        if not matches:
            # Or the readmes that name the defconfig
            matches = {r for r, t in texts.items() if re.search(rf'\b{name}\b', t)}
        for readme in matches:
            found[readme].append(name)
        if not matches:
            orphans.append(name)
    return found, orphans


# How vendors and boards write their names, when the name of their
# directory does not tell it
BOARD_NAMES = {
    'aarch64-efi': 'AArch64 EFI',
    'aspeed': 'ASPEED',
    'asus': 'ASUS',
    'bananapi': 'Banana Pi',
    'beagleboard': 'BeagleBoard',
    'boundarydevices': 'Boundary Devices',
    'bsh': 'BSH',
    'compulab': 'CompuLab',
    'coolpi': 'Cool Pi',
    'friendlyarm': 'FriendlyARM',
    'hp': 'HP',
    'librecomputer': 'Libre Computer',
    'linksprite': 'LinkSprite',
    'loongarch64-efi': 'LoongArch64 EFI',
    'mangopi': 'MangoPi',
    'octavo': 'Octavo Systems',
    'olpc': 'OLPC',
    'openblocks': 'OpenBlocks',
    'orangepi': 'Orange Pi',
    'pc': 'PC',
    'pine64': 'PINE64',
    'qemu': 'QEMU',
    'sheevaplug': 'SheevaPlug',
    'sifive': 'SiFive',
    'solidrun': 'SolidRun',
    'stmicroelectronics': 'STMicroelectronics',
    'technexion': 'TechNexion',
    'ti': 'TI',
    'udoo': 'UDOO',
    'uevm5432': 'UEVM5432',
    'versal2': 'Versal Gen 2',
    'visionfive': 'VisionFive',
    'visionfive2': 'VisionFive 2',
    'zynqmp': 'ZynqMP',
}


def board_title(vendor, page=''):
    """Make a title from directory names: "qemu", "aarch64-virt" gives
    "QEMU Aarch64-virt"."""
    words = [BOARD_NAMES.get(vendor, vendor[0].upper() + vendor[1:])]
    if page:
        words.append(BOARD_NAMES.get(page, page[0].upper() + page[1:]))
    return ' '.join(words)


def write_if_changed(path, text):
    """Write a file only when its content changes, so that Sphinx does
    not read it again for nothing."""
    try:
        with open(path) as f:
            if f.read() == text:
                return
    except OSError:
        pass
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        f.write(text)


def defconfig_list(defconfigs):
    if not defconfigs:
        return []
    return ['## Defconfigs', ''] + [f'- `{d}`' for d in defconfigs] + ['']


def readme_include(readme, pagedir, title):
    """Return the lines of a board page that include a readme.

    The page has a single top level heading. When the readme starts
    with the only top level heading it has, that heading is the title of
    the page. Otherwise, the page gets the title given, and the headings
    of the readme go one level down.
    """
    with open(os.path.join(TOPDIR, readme)) as f:
        lines = f.read().split('\n')
    # Top level headings, out of code blocks
    level1 = []
    fence = False
    for n, line in enumerate(lines):
        if line.startswith('```'):
            fence = not fence
        elif not fence and line.startswith('# '):
            level1.append(n)
    first = next((n for n, line in enumerate(lines) if line.strip()), 0)
    include = os.path.relpath(os.path.join(TOPDIR, readme), pagedir)
    if level1 == [first]:
        title = lines[first][2:].strip()
    out = [f'# {title}', '', '```{include} ' + include]
    if level1 == [first]:
        out.append(f':start-line: {first + 1}')
    elif level1:
        out.append(':heading-offset: 1')
    return out + ['```', '']


def board_page(srcdir, readme, page, title, defconfigs):
    path = os.path.join(srcdir, page + '.md')
    lines = readme_include(readme, os.path.dirname(path), title)
    lines += defconfig_list(defconfigs)
    lines += [f'Source: `{readme}`', '']
    write_if_changed(path, '\n'.join(lines))


def toctree(entries, caption=None):
    lines = ['```{toctree}', ':maxdepth: 1']
    if caption:
        lines.append(f':caption: {caption}')
    return lines + [''] + entries + ['```', '']


def make_board_pages(app):
    if app.builder.format != 'html':
        # Keep the other formats as light as before
        app.config.exclude_patterns.append(BOARDS_DIR)
        return
    srcdir = os.path.join(app.srcdir, BOARDS_DIR)
    readmes = board_readmes()
    defconfigs, orphans = board_defconfigs(readmes)
    vendors = {}
    for readme, (vendor, page) in readmes.items():
        vendors.setdefault(vendor, []).append((page, readme))
    index = ['# Boards', '',
             'Buildroot has default configurations (defconfigs) for the boards',
             'below. Each page is the readme of the board in the Buildroot sources.',
             '']
    entries = []
    for vendor in sorted(vendors, key=str.lower):
        pages = sorted(vendors[vendor], key=lambda p: p[0].lower())
        entries.append(f'{vendor}/index')
        if len(pages) == 1:
            page, readme = pages[0]
            title = board_title(vendor, page)
            board_page(srcdir, readme, f'{vendor}/index', title, defconfigs[readme])
            continue
        vendor_page = [f'# {board_title(vendor)}', '']
        sub = []
        for page, readme in pages:
            if page == '':
                # The readme of the whole vendor directory
                vendor_page = readme_include(readme, os.path.join(srcdir, vendor),
                                             board_title(vendor))
                vendor_page += defconfig_list(defconfigs[readme])
                vendor_page += [f'Source: `{readme}`', '']
                continue
            board_page(srcdir, readme, f'{vendor}/{page}', board_title(vendor, page),
                       defconfigs[readme])
            sub.append(page)
        write_if_changed(os.path.join(srcdir, vendor, 'index.md'),
                         '\n'.join(vendor_page + toctree(sub)))
    entries.append('no-readme')
    write_if_changed(os.path.join(srcdir, 'index.md'), '\n'.join(index + toctree(entries)))
    write_if_changed(os.path.join(srcdir, 'no-readme.md'), '\n'.join(
        ['# Defconfigs without a readme', '',
         'These defconfigs have no board readme yet.', ''] +
        [f'- `{d}`' for d in orphans] + ['']))


def add_boards_section(app, docname, source):
    """Add the boards to the table of contents of the HTML manual."""
    if docname == app.config.root_doc and app.builder.format == 'html':
        source[0] += '\n' + '\n'.join(toctree([f'{BOARDS_DIR}/index'], 'Boards'))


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
    app.connect('builder-inited', make_board_pages)
    app.connect('source-read', add_boards_section)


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
