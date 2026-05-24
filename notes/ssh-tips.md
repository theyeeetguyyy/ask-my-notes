# SSH tips

## Keys

Generate a key with `ssh-keygen -t ed25519 -C "me@laptop"`. Copy the public half to a server with `ssh-copy-id user@host`. Never share the file without the `.pub` ending.

## Config file

Put hosts in `~/.ssh/config` so you can type `ssh box` instead of the full command:

```
Host box
    HostName 203.0.113.7
    User deploy
    IdentityFile ~/.ssh/id_ed25519
```

## Port forwarding

Forward a remote database to your machine with `ssh -L 5433:localhost:5432 box`. Then connect your client to `localhost:5433`.

## Keeping a connection alive

If sessions drop after a few idle minutes, add `ServerAliveInterval 60` to the host block.
