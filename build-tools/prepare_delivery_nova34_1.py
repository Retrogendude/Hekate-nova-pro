from pathlib import Path
from zipfile import ZipFile
import hashlib,json,shutil,re
w=Path(__file__).resolve().parent;p=w/'hekate-nova-pro-v34.1';old=w/'hekate-nova-pro-v34.0.1'
sha=lambda b:hashlib.sha256(b).hexdigest()
for kind,name in [('copy','nyx/nyx_gui/frontend/fe_emummc_tools.c'),('partition','nyx/nyx_gui/frontend/gui_tools_partition_manager.c'),('fatfs',None),('tv-driver',None),('tv-lifecycle','nyx/nyx_gui/frontend/gui_tv.c')]:
 r=json.loads((w/('nova34_0_1-'+kind+'-check.json')).read_text())
 if name:assert sha((p/name).read_bytes())==r['source_sha256']
 else:
  for n,h in r['source_sha256'].items():assert sha((p/n).read_bytes())==h
 r['inherited_from']='34.0.1; tested sources verified byte-identical'
 (w/('nova34_1-'+kind+'-check.json')).write_text(json.dumps(r,indent=2))
tests=w/'nova34_1-tv-tests';assert not tests.exists();shutil.copytree(w/'nova34_0_1-tv-tests',tests,ignore=shutil.ignore_patterns('*.exe','gui_tv_under_test.c'))
for name in ('check_nova34_0_1_tv_frames','check_nova34_0_1_tv_integration'):
 (w/(name.replace('34_0_1','34_1')+'.py')).write_text((w/(name+'.py')).read_text().replace('34_0_1','34_1').replace('34.0.1','34.1'))
dest=w/'nova-installer-1.7';assert not dest.exists();dest.mkdir()
for f in (w/'nova-installer-1.6').iterdir():
 if not f.is_file()or f.name in ('payload.h','installer.rc'):continue
 if f.suffix in ('.c','.h','.py','.txt','.manifest'):
  s=f.read_text(encoding='utf-8').replace('34.0.1','34.1').replace('34_0_1','34_1').replace('1.6','1.7').replace('34,0,1,6','34,1,0,7')
  s=re.sub(r'(assemblyIdentity version=")[^"]+',r'\g<1>34.1.0.7',s)
  (dest/f.name).write_text(s,encoding='utf-8')
 else:shutil.copy2(f,dest/f.name)
print('TV/storage source hashes preserved; inherited checks and installer 1.7 prepared.')
