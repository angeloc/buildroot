#!/bin/sh
#
# Build kernel.fit, the content of the "boot" partition, and put the
# flash script next to the images.

set -e

BOARD_DIR="$(dirname "$0")"

cp "${BOARD_DIR}/kernel.its" "${BINARIES_DIR}/kernel.its"
(cd "${BINARIES_DIR}" && mkimage -f kernel.its kernel.fit > /dev/null)
rm "${BINARIES_DIR}/kernel.its"

install -m 0755 "${BOARD_DIR}/flash.sh" "${BINARIES_DIR}/flash.sh"
