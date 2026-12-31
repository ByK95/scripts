# Scripts

Small tools for Windows that are useful in more than one project. Each one is a single Python file and needs nothing installed besides Python.

## Index

`register` writes this table. Do not edit it by hand.

<!-- index:start -->
| Command | What it does |
|---|---|
| [`har_extract`](har_extract.py) | List what is in a HAR, or take files out of it. |
| [`register`](register.py) | Make every script in this folder a command, and renew the index in README.md. |
<!-- index:end -->

How to use a script is written at the top of its file. `har_extract` alone shows it too.

## Set up

Once, from this folder:

```powershell
python register.py
```

It makes a command for every script in `bin\` (not in the repository, they belong to one computer), renews the index above and puts `bin\` on the PATH of your Windows user. Open a new terminal, and the commands work from any folder:

```powershell
har_extract page.har glb
```

`register --remove` takes `bin\` off the PATH again.

## Add a script

1. Put `my_tool.py` in this folder. Its name becomes the command.
2. Start it with a description in `"""`. The first line goes into the index, the rest says how to use it.
3. Run `register`.

A file whose name starts with `_` is a helper and gets no command. After a new version of Python, run `register.py` with it once: the commands use the Python that registered them.
