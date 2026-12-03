from pathlib import Path
from zipfile import ZipFile
import json,hashlib,shutil
w=Path(__file__).resolve().parent;o=w.parent/'outputs';d=w/'nova-installer-1.9';assert not d.exists();d.mkdir()
for f in (w/'nova-installer-1.8').iterdir():
 if f.is_file()and f.name not in ('payload.h','installer.rc'):
  if f.suffix in ('.c','.h','.py','.txt','.manifest'):
   s=f.read_text(encoding='utf-8').replace('1.8','1.9').replace('34,1,0,8','34,1,0,9').replace('version="34.1.0.8"','version="34.1.0.9"');(d/f.name).write_text(s,encoding='utf-8')
  else:shutil.copy2(f,d/f.name)
def runtime(n):
 return n.startswith(('bootloader/sys/','bootloader/res/'))or n=='bootloader/update.bin'or n=='fonts/Lecture.nyxf'or n=='wallpapers/Nova-Carbon-Cyan.bmp'or(n.startswith('icone/')and n.endswith('.png'))
legacy={};seen=set();sha=lambda b:hashlib.sha256(b).hexdigest()
def unwanted(n):
 if n.endswith('/')or runtime(n):return False
 if n.startswith(('fonts/','wallpapers/','icone/')):return n.endswith(('.txt','.md'))
 return n.startswith(('documentation/','verification/','outils-fonds/','outils-polices/','sources/','licenses/'))or n in ('LICENSE','LIRE-MOI.txt','BUILD-INFO.json','BUNDLE-MANIFEST.json')
for f in o.glob('hekate-nova-pro-v*.zip'):
 if 'sources' in f.name:continue
 with ZipFile(f)as z:
  for n in z.namelist():
   if unwanted(n):legacy.setdefault(n,set()).add(sha(z.read(n)))
for folder in w.glob('nova-installer-*/build/payload[48]'):
 for name in ('BUILD-INFO.json','BUNDLE-MANIFEST.json'):
  f=folder/name
  if f.exists():legacy.setdefault(name,set()).add(sha(f.read_bytes()))
rows=['/* Exact names and fingerprints of files delivered by earlier Nova packs. */','typedef struct {const wchar_t *name;const char *sha256;} LegacyFile;','static const LegacyFile legacy_files[]={']
for n,hashes in sorted(legacy.items()):
 if len(n)>155:continue
 for h in sorted(hashes):rows.append('{L'+json.dumps(n)+',"'+h+'"},')
rows+=['};'];(d/'legacy.h').write_text('\n'.join(rows)+'\n')
with ZipFile(o/'hekate-nova-pro-v34.1.zip')as z:names=[n for n in z.namelist()if runtime(n)]+['payload.bin']
(d/'runtime-files.json').write_text(json.dumps(names,indent=2))
print('Essential SD inventory:',len(names),'files; known obsolete paths:',len(legacy))
