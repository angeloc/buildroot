# NXP i.MX6SX SDB board

To build a minimal support for this board:

```console
$ make imx6sx-sdb_defconfig
$ make
```

Buildroot prepares a bootable "sdcard.img" image in the output/images/
directory, ready to be flashed into the SD card:

```console
$ sudo dd if=output/images/sdcard.img of=/dev/<sd-card-device>; sync
```

Then insert the SD card into the SD4 boot slot and boot the board.
