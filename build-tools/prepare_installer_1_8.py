from pathlib import Path
import shutil
w=Path(__file__).resolve().parent;source=w/'nova-installer-1.7';dest=w/'nova-installer-1.8';assert not dest.exists();dest.mkdir()
for f in source.iterdir():
 if not f.is_file()or f.name in ('payload.h','installer.rc'):continue
 if f.suffix in ('.c','.h','.py','.txt','.manifest'):
  s=f.read_text(encoding='utf-8').replace('1.7','1.8').replace('34,1,0,7','34,1,0,8').replace('version="34.1.0.7"','version="34.1.0.8"')
  (dest/f.name).write_text(s,encoding='utf-8')
 else:shutil.copy2(f,dest/f.name)
print('Prepared installer 1.8; Nova 34.1 firmware and published files retained.')
