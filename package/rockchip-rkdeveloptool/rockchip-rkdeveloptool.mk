################################################################################
#
# rockchip-rkdeveloptool
#
################################################################################

ROCKCHIP_RKDEVELOPTOOL_VERSION = 304f073752fd25c854e1bcf05d8e7f925b1f4e14
ROCKCHIP_RKDEVELOPTOOL_SITE = https://github.com/rockchip-linux/rkdeveloptool.git
ROCKCHIP_RKDEVELOPTOOL_SITE_METHOD = git
ROCKCHIP_RKDEVELOPTOOL_LICENSE = GPL-2.0
ROCKCHIP_RKDEVELOPTOOL_LICENSE_FILES = license.txt

HOST_ROCKCHIP_RKDEVELOPTOOL_DEPENDENCIES = host-libusb host-pkgconf

HOST_ROCKCHIP_RKDEVELOPTOOL_AUTORECONF = YES

$(eval $(host-autotools-package))
