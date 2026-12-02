#!/bin/bash
#
# Write the SPI NAND of the Industio Purple Pi R1. See readme.txt.
#
#   flash.sh probe          check the ISP connection, nothing is written
#   flash.sh loaders        write the boot loaders through ISP (CH341A
#                           on the debug header)
#   flash.sh system [port]  write the kernel and the root filesystem
#                           through U-Boot (serial console and network)
#
# Run it from the directory of the images (output/images).

set -eu

# ISP: microsnander, the host-microsnander package builds it
ISP="${MICROSNANDER:-$(dirname "$0")/../host/bin/microsnander}"
ISP="$ISP -m sigmastar -S 400K"

# U-Boot: serial console of the board and address of this PC.
# Set BOARD_IP when the network has no DHCP server.
PORT="${2:-/dev/ttyUSB0}"
HTTP_IP="${HTTP_IP:-$(hostname -I | cut -d' ' -f1)}"
BOARD_IP="${BOARD_IP:-}"

# Wait until the console of the board shows <pattern>
expect() { # <pattern> <seconds>
	end=$((SECONDS + $2))
	out=
	while [ "$SECONDS" -lt "$end" ]; do
		IFS= read -r -t 0.2 -d '' -u 3 part || true
		out=$out$part
		# shellcheck disable=SC2254
		case "$out" in *$1*) return ;; esac
	done
	echo "flash.sh: no '$1' from the board" >&2
	return 1
}

run() { # <U-Boot command> [seconds]
	# shellcheck disable=SC2016
	printf '%s; echo rc=$?\r' "$1" >&3
	expect 'rc=[0-9]' "${2:-10}"
	case "$out" in
	*rc=0*) ;;
	*) echo "$out" >&2; return 1 ;;
	esac
}

flash() { # <file> <partition>: U-Boot downloads the file and writes it
	echo "Writing $1 to $2"
	# serve the file once over HTTP
	{
		printf 'HTTP/1.0 200 OK\r\nContent-Length: %s\r\n\r\n' "$(stat -c %s "$1")"
		cat "$1"
	} | nc -l -p 8000 -q 1 > /dev/null &
	sleep 0.5
	run "wget \${loadaddr} http://$HTTP_IP:8000/$1" 120
	# the CRC32 of a file is in the trailer of its gzip
	crc=$(gzip -1 -c "$1" | tail -c 8 | od -An -N4 -tx4 | tr -d ' ')
	# shellcheck disable=SC2016
	printf 'crc32 ${loadaddr} ${filesize}\r' >&3
	expect "==> $crc" 10
	run "mtd erase $2" 300
	run "mtd write $2 \${loadaddr} 0 \${filesize}" 300
}

case "${1:-}" in
probe)
	$ISP -i
	;;
loaders)
	ls gcis.bin ipl.bin ipl u-boot.img > /dev/null
	$ISP -i
	echo "This erases the boot loaders of the board."
	read -r -p "Type yes to go on: " answer
	[ "$answer" = yes ]
	# only the bootloader partition: the rest of the flash stays
	$ISP -e -a 0x0 -l 0x500000
	$ISP -w gcis.bin -a 0x000000 -v
	$ISP -w ipl.bin -a 0x140000 -v
	$ISP -w ipl.bin -a 0x1a0000 -v
	$ISP -w ipl -a 0x200000 -v
	$ISP -w ipl -a 0x260000 -v
	$ISP -w u-boot.img -a 0x2c0000 -v
	$ISP -w u-boot.img -a 0x3c0000 -v
	echo "Done. Remove the wires, move J11 to the serial console side,"
	echo "power the board again and run: flash.sh system"
	;;
system)
	ls kernel.fit rootfs.ubi > /dev/null
	stty -F "$PORT" 115200 raw -echo
	exec 3<> "$PORT"
	echo "Reset or power on the board now"
	until expect '=> ' 1; do printf '\r' >&3; done 2> /dev/null
	if [ -n "$BOARD_IP" ]; then
		run "setenv ipaddr $BOARD_IP"
	else
		run "setenv autoload no; dhcp" 30
	fi
	flash kernel.fit boot
	flash rootfs.ubi rootfs
	echo "Starting the system"
	printf 'reset\r' >&3
	expect 'login:' 120
	echo "Done, the board is at the login prompt"
	;;
*)
	sed -n '3,11s/^# \{0,1\}//p' "$0"
	;;
esac
