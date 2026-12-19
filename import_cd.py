"""Extract the campaign from the Windows retail CD without running the installer."""
import hashlib
import urllib.request
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import zipfile

DATA = Path(__file__).resolve().parent / 'data'
SDK = 'https://raw.githubusercontent.com/ValveSoftware/halflife/b1b5cf5892918535619b2937bb927e46cb097ba1'


def check_pak(path):
    with path.open('rb') as f:
        magic, offset, length = struct.unpack('<4sII', f.read(12))
        if magic != b'PACK' or length % 64 or offset + length > path.stat().st_size:
            raise ValueError('Ungültige pak0.pak')
        f.seek(offset)
        entries = struct.iter_unpack('<56sII', f.read(length))
        maps = {name.rstrip(b'\0').lower() for name, _, _ in entries if name.startswith(b'maps/')}
        if not {b'maps/c0a0.bsp', b'maps/c1a0.bsp', b'maps/t0a0.bsp'} <= maps:
            raise ValueError('Startkarten fehlen in pak0.pak')


def extract(cd):
    cab = cd.resolve() / 'data1.cab'
    if not cab.is_file():
        sys.exit(f'{cab} fehlt. Bitte Installations-CD angeben.')
    DATA.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DATA) as tmp:
        root = Path(tmp)
        for group in ('Half-Life Program Files', 'Half-Life PAK File'):
            subprocess.run(['unshield', '-g', group, '-d', tmp, 'x', str(cab)], check=True, stdout=subprocess.DEVNULL)
        valve = root / 'Half-Life_Program_Files/valve'
        pak = root / 'Half-Life_PAK_File/valve/pak0.pak'
        check_pak(pak)
        for name in ('config.cfg', 'liblist.gam', 'halflife.wad', 'xeno.wad', 'decals.wad'):
            if not (valve / name).is_file():
                raise ValueError(f'CD-Datei fehlt: {name}')
        # Store without deflate: BrowserFS needs random access to the 300 MiB PAK.
        archive = root / 'valve.zip'
        with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_STORED) as out:
            if not (valve / 'delta.lst').exists():
                with urllib.request.urlopen(SDK + '/network/delta.lst', timeout=30) as response:
                    definitions = response.read()
                if hashlib.sha256(definitions).hexdigest() != '3937bf78850dd024938ef94ceaadd30e9bd3967a3872aa85fc6b17ae83c46001':
                    raise ValueError('Ungültige delta.lst-Prüfsumme')
                out.writestr('valve/delta.lst', definitions)
            out.write(pak, 'valve/pak0.pak')
            for file in sorted(valve.rglob('*')):
                if file.is_file() and file.suffix.lower() not in {'.dll', '.exe', '.avi'}:
                    out.write(file, 'valve/' + file.relative_to(valve).as_posix().lower())
        archive.replace(DATA / 'valve.zip')
    print(f'Erstellt: {DATA / "valve.zip"}')


if __name__ == '__main__':
    extract(Path(sys.argv[1] if len(sys.argv) > 1 else '/mnt/d'))
