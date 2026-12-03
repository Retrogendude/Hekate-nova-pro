"""Build a self-contained Win64 SD installer using the verified Nova ZIP bundles."""
from pathlib import Path
from zipfile import ZipFile
import hashlib,json,subprocess,os,xml.etree.ElementTree as ET
from PIL import Image,ImageDraw
W=Path(__file__).resolve().parents[2];D=W/'work/nova-installer-1.9';O=W/'outputs';B=D/'build';B.mkdir(exist_ok=True)
T=W/'work/toolchains/w64devkit/bin';sha=lambda b:hashlib.sha256(b).hexdigest()
report=json.loads((W/'work/nova34_1-package-check.json').read_text())
runtime=set(json.loads((D/'runtime-files.json').read_text()));runtime.discard('payload.bin')
lines=['/* Essential SD inventory; not copied to the SD as a manifest. */']
for variant,suffix in ((4,''),(8,'-8GB')):
 archive=O/('hekate-nova-pro-v34.1'+suffix+'.zip');assert sha(archive.read_bytes())==report['archives'][archive.name]['sha256']
 dest=B/f'payload{variant}';dest.mkdir(exist_ok=True);data_files={}
 with ZipFile(archive)as z:
  for n in sorted(runtime):data_files[n]=z.read(n)
 data_files['payload.bin']=data_files['bootloader/update.bin']
 assert len(data_files)==34
 items=[]
 for n,data in sorted(data_files.items()):
  p=dest/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);items.append((n,len(data),sha(data)))
 lines.append(f'#define COUNT{variant} {len(items)}\nstatic const PackageFile files{variant}[]={{')
 for n,size,h in items:lines.append('{L'+json.dumps(n)+','+str(size)+'u,"'+h+'"},')
 lines.append('};')
 cab=B/f'payload{variant}.cab';ddf=B/f'payload{variant}.ddf'
 commands=['.OPTION EXPLICIT','.Set Cabinet=on','.Set Compress=on','.Set CompressionType=LZX','.Set CompressionMemory=21','.Set MaxDiskSize=0',f'.Set CabinetNameTemplate=payload{variant}.cab',f'.Set DiskDirectoryTemplate="{B}"',f'.Set InfFileName="{B}/payload{variant}.inf"',f'.Set RptFileName="{B}/payload{variant}.rpt"']
 for n,_,_ in items:commands.append('"'+str(dest/n)+'" "'+n.replace('/','\\')+'"')
 ddf.write_text('\n'.join(commands),encoding='ascii')
 r=subprocess.run(['C:/Windows/System32/makecab.exe','/F',str(ddf)],cwd=B,capture_output=True,text=True)
 if r.returncode:print(r.stdout+r.stderr);raise SystemExit(r.returncode)
 assert cab.is_file();lines.append(f'static const char cab{variant}hash[]="{sha(cab.read_bytes())}";');print(f'Cabinet {variant}: {cab.stat().st_size} bytes, {len(items)} essential files',flush=True)
(D/'payload.h').write_text('\n'.join(lines),encoding='utf-8')
# App icon follows the existing Nova hexagon/N mark, drawn as vector paths.
im=Image.new('RGBA',(1024,1024),(0,0,0,0));draw=ImageDraw.Draw(im)
draw.rounded_rectangle((16,16,1008,1008),radius=144,fill=(16,21,29,255))
hexagon=[(512,130),(844,322),(844,704),(512,896),(180,704),(180,322),(512,130)]
draw.line(hexagon,fill=(85,201,241,255),width=34,joint='curve');draw.line([(360,674),(360,350),(664,674),(664,350)],fill=(85,201,241,255),width=38)
im.resize((256,256),Image.Resampling.LANCZOS).save(D/'nova.ico',sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])
(D/'app.manifest').write_text('''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><assembly xmlns="urn:schemas-microsoft-com:asm.v1" manifestVersion="1.0"><assemblyIdentity version="34.1.0.9" processorArchitecture="amd64" name="Retrogen.HekateNova.Installer" type="win32"/><description>Hekate Nova Pro SD installer</description><trustInfo xmlns="urn:schemas-microsoft-com:asm.v3"><security><requestedPrivileges><requestedExecutionLevel level="asInvoker" uiAccess="false"/></requestedPrivileges></security></trustInfo><compatibility xmlns="urn:schemas-microsoft-com:compatibility.v1"><application><supportedOS Id="{8e0f7a12-bfb3-4fe8-b9a5-48fd50a15a9a}"/></application></compatibility></assembly>''',encoding='utf-8')
q=lambda p:'"'+str(p.resolve()).replace('\\','/')+'"'
(D/'installer.rc').write_text('''#include <windows.h>
1 ICON "nova.ico"
1 RT_MANIFEST "app.manifest"
201 RCDATA "licences-notice.txt"
101 RCDATA '''+q(B/'payload4.cab')+'''
102 RCDATA '''+q(B/'payload8.cab')+'''
1 VERSIONINFO
FILEVERSION 34,1,0,9
PRODUCTVERSION 34,1,0,9
FILEOS VOS_NT_WINDOWS32
FILETYPE VFT_APP
BEGIN
 BLOCK "StringFileInfo"
 BEGIN
  BLOCK "040C04B0"
  BEGIN
   VALUE "CompanyName", "Retrogen\\0"
   VALUE "FileDescription", "Hekate Nova Pro - installation sur carte SD\\0"
   VALUE "FileVersion", "34.1 - Installer 1.9\\0"
   VALUE "ProductName", "Hekate Nova Pro\\0"
   VALUE "ProductVersion", "34.1\\0"
  END
 END
 BLOCK "VarFileInfo"
 BEGIN
  VALUE "Translation", 0x040c, 1200
 END
END
''',encoding='utf-8')
identity=ET.fromstring((D/'app.manifest').read_text()).find('{urn:schemas-microsoft-com:asm.v1}assemblyIdentity')
parts=identity.attrib['version'].split('.')
assert len(parts)==4 and all(v.isdigit() and int(v)<=65535 for v in parts), 'Windows assembly version must contain four numeric components'
subprocess.run([str(T/'windres.exe'),'--codepage=65001',str(D/'installer.rc'),'-O','coff','-o',str(B/'resources.o')],cwd=D,check=True)
common=[str(T/'gcc.exe'),'-std=gnu11','-O2','-Wall','-Wextra','-finput-charset=UTF-8','-static','-municode','-I'+str(D),str(D/'install.c')]
libs=['-lsetupapi','-ladvapi32','-lcomctl32','-lgdi32','-luser32','-lshell32']
exe=O/'Hekate-Nova-Pro-v34.1-Installation-v1.9.exe'
subprocess.run([*common,str(D/'main.c'),str(B/'resources.o'),'-mwindows','-o',str(exe),*libs],cwd=D,check=True)
subprocess.run([*common,str(D/'main.c'),str(B/'resources.o'),'-DINSTALLER_PREVIEW','-mwindows','-o',str(B/'preview.exe'),*libs],cwd=D,check=True)
subprocess.run([str(T/'objdump.exe'),'-p',str(exe)],stdout=(B/'pe-imports.txt').open('w'),check=True)
print(exe.name,exe.stat().st_size,sha(exe.read_bytes()),flush=True)

