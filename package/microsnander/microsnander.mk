################################################################################
#
# microsnander
#
################################################################################

MICROSNANDER_VERSION = d15a96fcf840f0644ac7945e6a3e759b4c208dd2
MICROSNANDER_SITE = $(call github,OpenIPC,microsnander,$(MICROSNANDER_VERSION))
MICROSNANDER_LICENSE = GPL-2.0+
MICROSNANDER_LICENSE_FILES = LICENSE

define HOST_MICROSNANDER_BUILD_CMDS
	$(HOST_MAKE_ENV) $(MAKE) $(HOST_CONFIGURE_OPTS) -C $(@D)/src
endef

define HOST_MICROSNANDER_INSTALL_CMDS
	$(INSTALL) -D -m 0755 $(@D)/src/microsnander \
		$(HOST_DIR)/bin/microsnander
endef

$(eval $(host-generic-package))
