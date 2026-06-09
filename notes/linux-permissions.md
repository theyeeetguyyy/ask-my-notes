# Linux file permissions

Each file has an owner, a group and "others", and each of those gets read (4),
write (2) and execute (1) bits. `chmod 754 file` means owner rwx, group r-x,
others r--.

## Handy commands

- `ls -l` shows the bits, `stat -c %a file` shows the octal form.
- `chmod +x script.sh` makes a script runnable.
- `chown user:group file` changes ownership, needs sudo.
- `umask 022` makes new files 644 and new directories 755.

## Directories

Execute on a directory means "may enter it". Without it you cannot `cd` into the
directory or open files inside even if the files themselves are readable.

## Special bits

`setuid` runs a binary as its owner, `setgid` on a directory makes new files
inherit the group, and the sticky bit on `/tmp` stops users deleting each
other's files.
