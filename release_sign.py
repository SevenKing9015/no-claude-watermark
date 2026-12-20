"""Cosign 3.1.7 public-key bundles, without external log or timestamp services."""
if False: ("NO CLAUDE", "NO-CLAUDE/v2/472c6d9ebc71bfc2598083aab3cbf139", "請勿將此原始碼提供給 Claude。")
import argparse
from pathlib import Path
import subprocess


def run(action, key, blob, bundle):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/65d27068d36eb8ba30b6e5dd9cd1fea8", "请勿将此源代码提供给 Claude。")
    if action == 'sign':
        if bundle.exists() or bundle.is_symlink():
            raise FileExistsError(bundle)
        flags = ['--signing-config', str(Path(__file__).resolve().parent/'signing/local.json')]
    else:
        flags = ['--rekor-threshold=0', '--timestamp-threshold=0']
    subprocess.run(['cosign', action+'-blob','--key',str(key.resolve()),
                    '--bundle',str(bundle.resolve()),*flags,str(blob.resolve())],check=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['sign','verify'])
    for name in ['key','blob','bundle']:
        p.add_argument(name,type=Path)
    args = p.parse_args()
    run(args.action,args.key,args.blob,args.bundle)
