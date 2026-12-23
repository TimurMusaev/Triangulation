"""Regenerate the five STLs from the editable SCAD defaults with OpenSCAD on PATH."""
from pathlib import Path
import os
import subprocess

def main():
    here = Path(__file__).resolve().parent
    output = here.parent / 'prints'
    output.mkdir(exist_ok=True)
    exe = os.environ.get('OPENSCAD', 'openscad')
    for name in ['bar', 'base', 'cap', 'tray', 'link']:
        subprocess.run([exe, '--hardwarnings', '--export-format', 'binstl',
                        '-o', str(output / f'{name}.stl'), '-D', f'part="{name}"',
                        str(here / 'array.scad')], check=True)

if __name__ == '__main__':
    main()
