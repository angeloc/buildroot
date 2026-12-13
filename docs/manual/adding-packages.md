(adding-packages)=

# Adding new packages to Buildroot

This section covers how new packages (userspace libraries or
applications) can be integrated into Buildroot. It also shows how
existing packages are integrated, which is needed for fixing issues or
tuning their configuration.

When you add a new package, be sure to test it in various conditions
(see [](#testing-package)) and also check it for coding style (see
[](#check-package)).

```{toctree}

adding-packages-directory
adding-packages-generic
adding-packages-autotools
adding-packages-cmake
adding-packages-python
adding-packages-luarocks
adding-packages-perl
adding-packages-virtual
adding-packages-kconfig
adding-packages-rebar
adding-packages-waf
adding-packages-meson
adding-packages-cargo
adding-packages-golang
adding-packages-qmake
adding-packages-hare
adding-packages-kernel-module
adding-packages-asciidoc
adding-packages-linux-kernel-spec-infra
adding-packages-hooks
adding-packages-gettext
adding-packages-tips
adding-packages-conclusion
```
