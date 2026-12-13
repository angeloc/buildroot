(customize-users)=

# Adding custom user accounts

Sometimes it is needed to add specific users in the target system.
To cover this requirement, Buildroot provides support for so-called
*users tables*. To use this feature, set config option
`BR2_ROOTFS_USERS_TABLES` to a space-separated list of users tables,
regular text files following the [makeusers syntax](#makeuser-syntax).

As shown in [](#customize-dir-structure), the recommended location for
such files is `board/<company>/<boardname>/`.

It should be noted that if the custom users are related to a specific
application, you should set variable `FOO_USERS` in the package's `.mk`
file instead (see [](#generic-package-reference)).
