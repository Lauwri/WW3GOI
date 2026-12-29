"""Build to staging and copy the verified package to an explicit destination."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
import argparse, shutil, subprocess, sys
from edition import HERE, EDITION
from verify import FILES, MANIFEST, ARCHIVE, manifest, check

def release(out):
    with TemporaryDirectory() as work:
        staging=Path(work)
        for script in ('build.py','quick_cards.py'):
            subprocess.run([sys.executable,str(HERE/script),str(staging)],check=True)
        if EDITION not in (HERE/'README.txt').read_text():
            raise ValueError('Update source/README.txt before publishing')
        shutil.copyfile(HERE/'README.txt',staging/'README.txt')
        (staging/MANIFEST).write_text(manifest(staging))
        with ZipFile(staging/ARCHIVE,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
            for name in (*FILES,MANIFEST):
                z.write(staging/name, 'survival-guide/'+name)
        check(staging)
        out.mkdir(parents=True,exist_ok=True)
        for name in (*FILES,MANIFEST,ARCHIVE):
            shutil.copyfile(staging/name,out/name)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination',type=Path)
    release(parser.parse_args().destination.resolve())
