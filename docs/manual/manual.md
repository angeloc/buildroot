# The Buildroot user manual

Buildroot {sys:echo $BR2_VERSION} manual generated on {localdate}
{localtime} from git revision {sys:git rev-parse --short HEAD}

The Buildroot manual is written by the Buildroot developers.
It is licensed under the GNU General Public License, version 2. Refer to the
[COPYING](https://gitlab.com/buildroot.org/buildroot/-/blob/master/COPYING)
file in the Buildroot sources for the full text of this license.

Copyright (C) The Buildroot developers \<<buildroot@buildroot.org>\>

![](logo.png)

```{toctree}
:caption: Getting started

introduction
prerequisite
getting
quickstart
resources
```

```{toctree}
:caption: User guide

configure
configure-other-components
common-usage
customize
integration
faq-troubleshooting
known-issues
legal-notice
beyond-buildroot
```

```{toctree}
:caption: Developer guide

how-buildroot-works
writing-rules
adding-board-support
adding-packages
patch-policy
download-infra
debugging-buildroot
contribute
developers
release-engineering
```

```{toctree}
:caption: Appendix

makedev-syntax
makeusers-syntax
migrating
```
