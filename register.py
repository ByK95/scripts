"""Make every script in this folder a command, and renew the index in README.md.

register              commands + index + put the folder "bin" on your PATH
register --no-path    the same, but leave PATH alone
register --remove     take the folder "bin" off your PATH again
"""
import ast, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BIN = HERE / "bin"
README = HERE / "README.md"
START, END = "<!-- index:start -->", "<!-- index:end -->"
MARK = "@rem made by register.py"


def scripts():
    """Every .py here with the first line of its description. A name that starts with _ is a helper, not a command."""
    for file in sorted(HERE.glob("*.py")):
        if file.name.startswith("_"):
            continue
        try:
            text = ast.get_docstring(ast.parse(file.read_text(encoding="utf-8-sig"))) or ""
        except SyntaxError as error:
            print(f"skipped {file.name}: line {error.lineno} has a mistake")
            continue
        yield file, text.strip().splitlines()[0] if text.strip() else "(no description yet)"


def write_commands(found):
    BIN.mkdir(exist_ok=True)
    for old in BIN.glob("*.cmd"):                       # commands of scripts that are gone; never a file made by hand
        if old.read_text(encoding="utf-8", errors="replace").startswith(MARK):
            old.unlink()
    for file, _ in found:
        command = BIN / f"{file.stem}.cmd"
        if command.exists():
            print(f"kept {command.name}: it was not made by register.py")
            continue
        command.write_text(f'{MARK}\n@"{sys.executable}" "%~dp0..\\{file.name}" %*\n', encoding="utf-8", newline="\r\n")


def write_index(found):
    text = README.read_text(encoding="utf-8")
    if START not in text or END not in text:
        sys.exit(f"README.md has lost its marks {START} and {END}, so the index was not renewed")
    rows = "\n".join(f"| [`{file.stem}`]({file.name}) | {about.replace('|', '/')} |" for file, about in found)
    before, after = text.split(START)[0], text.split(END, 1)[1]
    README.write_text(f"{before}{START}\n| Command | What it does |\n|---|---|\n{rows}\n{END}{after}", encoding="utf-8")


def change_path(add):
    """Only the PATH of this Windows user, not that of the whole computer."""
    import ctypes, winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment", 0, winreg.KEY_READ | winreg.KEY_WRITE) as key:
        try:
            old, sort = winreg.QueryValueEx(key, "Path")
        except FileNotFoundError:
            old, sort = "", winreg.REG_EXPAND_SZ
        same = lambda part: part.strip().rstrip("\\").lower() == str(BIN).lower()
        there = any(same(part) for part in old.split(";"))
        if there == add:
            print("PATH is already right")
            return
        if add:
            new = f"{old.rstrip(';')};{BIN}" if old else str(BIN)
        else:
            new = ";".join(part for part in old.split(";") if not same(part))
        winreg.SetValueEx(key, "Path", 0, sort, new)
    ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x1A, 0, "Environment", 2, 2000, None)      # tell the open programs
    print(f"{'added to' if add else 'taken off'} your PATH: {BIN}\nOpen a new terminal to use it.")


def main():
    options = set(sys.argv[1:])
    if options - {"--no-path", "--remove"}:
        sys.exit(__doc__)
    if "--remove" in options:
        return change_path(False)
    found = list(scripts())
    write_commands(found)
    write_index(found)
    for file, about in found:
        print(f"{file.stem:20} {about}")
    if "--no-path" not in options:
        change_path(True)


main()
