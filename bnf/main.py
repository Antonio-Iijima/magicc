from utils import *

from processing import evaluate

from staticx import api as stx

import PyInstaller.__main__ as pyi
import subprocess
import shutil
import cloup
import os



CONTEXT = dict(help_option_names=['-h', '--help'])

@cloup.command(context_settings=CONTEXT)
@cloup.argument("path", type=cloup.Path(exists=True, file_okay=False, resolve_path=True), required=False)
@cloup.option("-i", "--interpreter", "implementation", flag_value="interpreter", help="Compile an interpreter.", default=True)
@cloup.option("-c", "--compiler", "implementation", flag_value="compiler", help="Compile a compiler.")
@cloup.option("-d", "--debug", is_flag=True, help="Run in debug mode.")
@cloup.option("-v", "--verbose", is_flag=True, help="Allow warning/miscellaneous messages.")
@cloup.option("-t", "--time", is_flag=True, help="Print compilation time.")
@cloup.option("-o", "--onefile", is_flag=True, help="Generate single file executable.")
@cloup.option("-r", "--restore", "restore", is_flag=True, help="Restore saved BNF compilation files.")
@cloup.option("-b", "--backup", "backup", is_flag=True, help="Backup current BNF compilation files.")
@cloup.constraint(cloup.constraints.mutually_exclusive, ["restore", "backup"])
def main(path: str|None, implementation: str, backup: bool, restore: bool, **flags):
    """Compiles a language system from the files provided in PATH."""

    CONFIG.flags.update(flags)
    CONFIG.implementation = implementation

    CONFIG.paths.language = path
    CONFIG.language = os.path.basename(path)

    with open(os.path.join(path, "syntax.txt")) as file:
        evaluate(file.read())

    if CONFIG.flags.onefile:

        CONFIG.save()

        pyi.run([
            temp("main.py"),
            "--onefile",
            f"--name={CONFIG.language}",
            "--add-data", f"{temp("config.json")}:.",
            "--distpath", f"{temp("dist")}"
        ])
        
        
        stx.generate(
            prog=temp("dist", CONFIG.language),
            output=os.path.join(os.path.dirname(CONFIG.paths.root), f"{CONFIG.language}"),
            strip=True
        )

        shutil.rmtree(CONFIG.paths.temp)
        shutil.rmtree("build")
        os.remove(f"{CONFIG.language}.spec")

        print("Done!")



if __name__ == "__main__":
    try:
        main()
    finally:
        CONFIG.save()
