################################################################################
#
# ssw101b
#
################################################################################

SSW101B_VERSION = 89fa64c4e5e9b9446a973f0fe3c429e9ebd7af0b
SSW101B_SITE = $(call github,angeloc,ssw101b,$(SSW101B_VERSION))
SSW101B_LICENSE = GPL-2.0 (driver), unknown (firmware)
SSW101B_LICENSE_FILES = COPYING firmware/README.md

define SSW101B_LINUX_CONFIG_FIXUPS
	$(call KCONFIG_ENABLE_OPT,CONFIG_NET)
	$(call KCONFIG_ENABLE_OPT,CONFIG_WIRELESS)
	$(call KCONFIG_ENABLE_OPT,CONFIG_CFG80211)
	$(call KCONFIG_ENABLE_OPT,CONFIG_MAC80211)
	$(call KCONFIG_ENABLE_OPT,CONFIG_USB_SUPPORT)
	$(call KCONFIG_ENABLE_OPT,CONFIG_USB)
	$(call KCONFIG_ENABLE_OPT,CONFIG_FW_LOADER)
endef

define SSW101B_INSTALL_TARGET_CMDS
	$(INSTALL) -D -m 0644 $(@D)/firmware/ssw101b-usb.bin \
		$(TARGET_DIR)/lib/firmware/ssw101b/ssw101b-usb.bin
endef

$(eval $(kernel-module))
$(eval $(generic-package))
