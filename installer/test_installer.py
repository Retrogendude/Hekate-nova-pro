from pathlib import Path
from zipfile import ZipFile
import subprocess,time,json
w=Path.cwd();d=w/'work/nova-installer-1.9';b=d/'build';t=w/'work/toolchains/w64devkit/bin';root=w/'work'/('ni11-tests-'+str(time.time_ns())[-9:]);root.mkdir();(root/'links').mkdir();(root/'sentinel').mkdir();(root/'sentinel/keep.txt').write_text('EXTERNAL SENTINEL')
cmd="New-Item -ItemType Junction -Path '"+str(root/'links/bootloader')+"' -Target '"+str(root/'sentinel')+"' | Out-Null"
subprocess.run(['powershell.exe','-NoProfile','-Command',cmd],check=True)
legacy=root/'legacy-migration';legacy.mkdir()
with ZipFile(w/'outputs/hekate-nova-pro-v34.1.zip')as z:
 for name in z.namelist():
  if name.endswith('/'):continue
  f=legacy/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z.read(name))
for name,text in {'BUILD-INFO.json':'','BUNDLE-MANIFEST.json':''}.items():
 f=w/'work/nova-installer-1.8/build/payload4'/name
 if f.exists():(legacy/name).write_bytes(f.read_bytes())
fixtures={'bootloader/tv-test/last-run.txt':'TV LOG','bootloader/tv-test/run-001.txt':'TV HISTORY','bootloader/diagnostics/hwtest_0000ABCD.txt':'DIAGNOSTIC LOG','bootloader/bluetooth/last-session.txt':'HCI LOG','bootloader/bluetooth/joycon-pairing.bin':'PAIRING PRIVATE STUB','bootloader/nyx.ini':'USER CONFIG','nova-backups/old/installation.txt':'OLD INSTALLER REPORT','nova-backups/old/obsolete-payloads/old.bin':'OLD ARCHIVE','documentation/Mes-notes.txt':'PERSONAL NOTES','documentation/TV-SOURCES.md':'PERSONAL MODIFIED DOCUMENT'}
for name,text in fixtures.items():
 f=legacy/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(text)
args=[str(t/'gcc.exe'),'-std=gnu11','-O2','-static','-municode','-DINSTALLER_TEST','-I'+str(d),str(d/'install.c'),str(d/'test.c'),str(b/'resources.o'),'-o',str(b/'test.exe'),'-lsetupapi','-ladvapi32','-lshell32','-lshell32']
r=subprocess.run(args,capture_output=True,text=True);assert r.returncode==0,r.stderr
r=subprocess.run([str(b/'test.exe'),str(root)],capture_output=True,text=True,timeout=240);print(r.stdout+r.stderr);assert not r.returncode
(b/'test-result.json').write_text(json.dumps({'passed':True,'result':r.stdout.strip(),'fixture_root':str(root),'physical_sd_written':False},indent=2))
