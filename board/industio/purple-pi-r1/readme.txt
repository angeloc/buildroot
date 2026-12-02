Industio Purple Pi R1

Intro
=====

This configuration builds a minimal system for the Industio Purple Pi
R1: SigmaStar SSD202D, 128 MB RAM, 256 MB SPI NAND, two Ethernet
ports, SSW101B Wi-Fi.

The board is marked IDO-SBC2D06-V2A on the front and "Industio Purple
Pi R1 LTS" on the back.

Mainline Linux and mainline U-Boot support only a small part of the
SSD202D. For this reason:

 - the kernel comes from a branch with the SigmaStar drivers of Daniel
   Palmer that are not merged yet (SPI NAND, Ethernet, SD card, USB),
   on top of Linux 7.3;
 - U-Boot comes from a branch with the SSD202D support on top of
   mainline. It replaces the vendor U-Boot.

The console is on the USB to serial port of the board, 115200 8N1.

Links:
https://github.com/industio/PurPle-Pi-R1
https://linux-chenxing.org/infinity2/ido-sbc2d06/

How to build it
===============

    $ make industio_purple_pi_r1_defconfig
    $ make

The build creates these files in output/images:

 - gcis.bin and ipl.bin, the two vendor parts of the boot chain;
 - ipl, the U-Boot SPL with the header the vendor IPL wants;
 - u-boot.img, U-Boot;
 - kernel.fit, the kernel and its device tree;
 - rootfs.ubi, the root filesystem as an UBI image;
 - flash.sh, the script that writes them to the board.

Layout of the SPI NAND
======================

    bootloader  0x0000000 - 0x0500000  the boot loaders, read-only
    boot        0x0500000 - 0x1500000  kernel.fit, no filesystem
    rootfs      0x1500000 - end        UBI, one "rootfs" UBIFS volume

The "rootfs" volume grows to the size of the partition at the first
boot.

The partitions are defined in the device tree of U-Boot, which passes
them to the kernel together with the kernel command line.

Inside "bootloader" the positions are fixed by the boot chain:

    0x000000  GCIS, the flash description for the boot ROM (vendor)
    0x140000  IPL, sets up the RAM (vendor), copy at 0x1a0000
    0x200000  ipl, copy at 0x260000
    0x2c0000  u-boot.img, copy at 0x3c0000
    0x4c0000  U-Boot environment, empty by default

GCIS and IPL are the only vendor parts left: there is no open
replacement for them. Both come with the U-Boot sources. IPL is the
one of the SDK that Industio publishes for the board.

How to write the kernel and the root filesystem
===============================================

This is the normal update, for a board that has this U-Boot. It needs
the serial console, an Ethernet cable and a DHCP server on the
network. On the PC it needs bash, nc and stty. From output/images:

    $ ./flash.sh system /dev/ttyUSB0

The script asks to reset the board, stops U-Boot, then for each of
the two images it serves the file over HTTP, lets U-Boot download it
with "wget", compares the CRC32 and writes it. At the end it starts
the system and waits for the login prompt.

The address of the PC is taken from "hostname -I". With more than one
network, or without DHCP, set the addresses by hand:

    $ HTTP_IP=192.168.1.10 BOARD_IP=192.168.1.20 ./flash.sh system

How to recover a board that does not boot
=========================================

The boot ROM of the SSD202D boots only from the SPI NAND. When the
boot loaders are damaged, or to replace the vendor ones, the flash is
written through the ISP interface of the SoC: I2C on the pins of the
debug serial port.

What is needed:

 - an USB to I2C adapter with the CH341A chip, at 3.3 V;
 - MicroSNANDer. The build makes it, as output/host/bin/microsnander,
   and flash.sh uses that one. Another one can be named in the
   MICROSNANDER variable.

The debug connector of the board, J10, is a JST connector with 4
pins. The J11 jumpers are at its left:

            J11                    J10
       ISP | console
       +-----------+     +-------------------+
       | [o  o]  o |     |  o    o    o    o  |
       | [o  o]  o |     +-------------------+
       +-----------+       NC   GND  SCL  SDA

Connect GND, SCL and SDA of the adapter to it, and move both switches
of J11 toward the expansion header: the debug serial port now goes to
the connector and no more to the USB serial chip. Power the board,
then:

    $ ./flash.sh probe

It must find the FS35ND02G flash. If it does not, check the wires
and that the J11 switches make contact.

ISP works only while nothing runs on the board. A board that does not
boot is in this state. On a board that boots, stop the processor
first: with J11 still toward the USB connector stop U-Boot at its
prompt and run

    => mw.l 0x22000000 0xeafffffe; go 0x22000000

then move J11 without removing the power. Do not use ISP on a running
system: the flash stops answering until the next power cycle.

Then:

    $ ./flash.sh loaders

It asks for a confirmation, erases the "bootloader" partition and
writes GCIS, IPL, ipl and u-boot.img, with a verify of each one. The
rest of the flash is not touched. This takes about a minute and a
half. Do not touch the board meanwhile: the script stops at the first
step that fails. In that case power the board again and start over.

Then remove the wires, move J11 back toward the USB connector, power
the board again and write the system as in the previous section.

How to use the Wi-Fi
====================

The board has a SigmaStar SSW101B USB Wi-Fi chip. Its driver is not in
the kernel: the ssw101b package builds it as a module and installs
the firmware of the chip. The module is loaded at boot and the
interface is wlan0.

To join a WPA2 network:

    # wpa_passphrase <network name> <passphrase> > /etc/wpa_supplicant.conf
    # wpa_supplicant -B -i wlan0 -c /etc/wpa_supplicant.conf
    # udhcpc -i wlan0
