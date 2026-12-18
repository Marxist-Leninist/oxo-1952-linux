"""Extract the verified Warwick release without running its installer."""
import argparse
import hashlib
import io
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import tarfile
import tempfile
import zipfile

ARCHIVE_SHA = 'c3e4538e4eb1a51e79710d166fde2a7dd2e0fba5b95089610cd42abb1de9ba90'
TAPE_SHA = 'db71df2eec91db31e65f34883226c73086b4c039e5d70d8504f874fc8cb8a0ec'
TAPE = 'Edsac Tapes/Demonstration Programs/OXO.txt'
PREFIXES = ('Edsac Tapes/', 'Resources/Sounds/', 'Resources/.Icons/')

def digest(data):
    return hashlib.sha256(data).hexdigest()

def install(archive, dest):
    if archive.stat().st_size > 50_000_000 or digest(archive.read_bytes()) != ARCHIVE_SHA:
        raise ValueError('Unrecognised Warwick archive. Nothing installed.')
    with zipfile.ZipFile(archive) as z:
        raw = z.read('EdsacLX_Setup/install-EdsacLX.sh')
    skip = int(re.search(rb'^skip="(\d+)"$', raw[:22000], re.M)[1])
    parts = raw.split(b'\n', skip)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(f'{dest} already exists; choose a new destination')
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix='.oxo-stage-') as tmp:
        stage = Path(tmp) / 'files'
        stage.mkdir(mode=0o700)
        total = 0
        with tarfile.open(fileobj=io.BytesIO(parts[-1]), mode='r:gz') as tar:
            for m in tar:
                name = m.name.removeprefix('./')
                relative = PurePosixPath(name)
                if name != 'EdsacLX' and not name.startswith(PREFIXES):
                    continue
                if m.isdir():
                    continue
                if not m.isfile() or relative.is_absolute() or '..' in relative.parts:
                    raise ValueError('Unexpected archive entry')
                total += m.size
                if m.size > 10_000_000 or total > 20_000_000:
                    raise ValueError('Unexpected archive size')
                path = stage / ('.EdsacLX' if name == 'EdsacLX' else name)
                path.parent.mkdir(parents=True, exist_ok=True)
                with tar.extractfile(m) as src, path.open('xb') as dst:
                    shutil.copyfileobj(src, dst)
                path.chmod(0o700 if name == 'EdsacLX' else 0o600)
        if digest((stage / TAPE).read_bytes()) != TAPE_SHA or not (stage / '.EdsacLX').is_file():
            raise ValueError('Unexpected tape or missing emulator')
        stage.rename(dest)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive', type=Path)
    p.add_argument('--dest', type=Path, default=Path.home()/'.local/share/oxo-1952')
    a=p.parse_args()
    if os.geteuid()==0:
        p.error('Run from your desktop account, not root')
    dest=a.dest.absolute()
    try:
        install(a.archive,dest)
    except (OSError,ValueError,zipfile.BadZipFile,tarfile.TarError) as exc:
        p.error(str(exc))
    print(f'Installed emulator: {dest}/.EdsacLX\nOpen this tape from File > Open: {dest}/{TAPE}')

if __name__ == '__main__':
    main()
