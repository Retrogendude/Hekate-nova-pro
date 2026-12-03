from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import json
w=Path(__file__).resolve().parent;o=w.parent/'outputs';d=w/'nova-installer-1.9'
f=d/'build_installer.py';s=f.read_text();start=s.index("lines=['/* Exact verified package inventory")if "lines=['/* Exact verified package inventory" in s else s.index('runtime=set(');end=s.index('# App icon follows')
new='''runtime=set(json.loads((D/'runtime-files.json').read_text()));runtime.discard('payload.bin')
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
 lines.append(f'#define COUNT{variant} {len(items)}\\nstatic const PackageFile files{variant}[]={{')
 for n,size,h in items:lines.append('{L'+json.dumps(n)+','+str(size)+'u,"'+h+'"},')
 lines.append('};')
 cab=B/f'payload{variant}.cab';ddf=B/f'payload{variant}.ddf'
 commands=['.OPTION EXPLICIT','.Set Cabinet=on','.Set Compress=on','.Set CompressionType=LZX','.Set CompressionMemory=21','.Set MaxDiskSize=0',f'.Set CabinetNameTemplate=payload{variant}.cab',f'.Set DiskDirectoryTemplate="{B}"',f'.Set InfFileName="{B}/payload{variant}.inf"',f'.Set RptFileName="{B}/payload{variant}.rpt"']
 for n,_,_ in items:commands.append('"'+str(dest/n)+'" "'+n.replace('/','\\\\')+'"')
 ddf.write_text('\\n'.join(commands),encoding='ascii')
 r=subprocess.run(['C:/Windows/System32/makecab.exe','/F',str(ddf)],cwd=B,capture_output=True,text=True)
 if r.returncode:print(r.stdout+r.stderr);raise SystemExit(r.returncode)
 assert cab.is_file();lines.append(f'static const char cab{variant}hash[]="{sha(cab.read_bytes())}";');print(f'Cabinet {variant}: {cab.stat().st_size} bytes, {len(items)} essential files',flush=True)
(D/'payload.h').write_text('\\n'.join(lines),encoding='utf-8')
'''
s=s[:start]+new+s[end:]
if '201 RCDATA' not in s:s=s.replace('1 RT_MANIFEST "app.manifest"','1 RT_MANIFEST "app.manifest"\n201 RCDATA "licences-notice.txt"')
f.write_text(s)
with ZipFile(o/'hekate-nova-pro-v34.1.zip')as z:
 notices=['HEKATE NOVA PRO — NOTICE ET LICENCES\r\n\r\nInstallation essentielle : 34 fichiers utiles à la console. Documentation, outils de conversion, autres fonds et polices disponibles dans le pack complémentaire sur GitHub.\r\nhttps://github.com/Retrogendude/Hekate-nova-pro/releases/tag/v34.1\r\n\r\nLes sauvegardes des fichiers remplacés et retirés sont archivées sur le PC dans %LOCALAPPDATA%/HekateNova/Backups.\r\n']
 for n in ('LICENSE','documentation/BTSTACK-LICENSE.txt','licenses/Lucide-ISC.txt','licenses/NotoSans-OFL.txt','documentation/Noto-CJK-OFL.txt'):
  notices.append('\r\n========== '+n+' ==========\r\n'+z.read(n).decode('utf-8'))
 for name in ('nyx/nyx_gui/libs/png/lodepng.c','bdk/libs/lvgl/licence.txt'):
  source=(w/'hekate-nova-pro-v34.1'/name).read_text(encoding='utf-8');notices.append('\r\n========== '+name+' ==========\r\n'+(source[:source.find('*/')+2]if name.endswith('.c')else source))
 (d/'licences-notice.txt').write_text('\r\n'.join(notices),encoding='utf-8-sig')
 runtime=set(json.loads((d/'runtime-files.json').read_text()))
 complement={n:z.read(n)for n in z.namelist()if not n.endswith('/')and n not in runtime and not n.endswith('.bin')}
 complement['NOTICE-COMPLEMENTS.txt']=('Ces fichiers sont facultatifs et destinés à une extraction manuelle sur PC. Les outils de conversion restent dans outils-fonds et outils-polices. Les autres polices et fonds peuvent être copiés dans fonts et wallpapers sur la SD si souhaité. Les licences restent jointes à cette distribution et accessibles depuis l’installateur.\nNotice : https://github.com/Retrogendude/Hekate-nova-pro/blob/main/docs/NOTICE-UTILISATION.md\n').encode()
with ZipFile(o/'Hekate-Nova-Pro-v34.1-Complements-PC.zip','w',ZIP_DEFLATED)as z:
 for n,b in sorted(complement.items()):z.writestr(n,b)
f=d/'test.c';s=f.read_text();s=s.replace('CreateDirectoryW(c->root,NULL);c->fixture=TRUE;', 'CreateDirectoryW(c->root,NULL);swprintf(c->backupBase,MAX_PATH,L"%ls\\\\pc",base);c->fixture=TRUE;')
s=s.replace('c.copied>100','c.copied>20').replace('c.preserved==16','c.preserved==8').replace('C(count==160)','C(count==34)').replace('obsolete-payloads','retired-sd')
s=s.replace('C(Has(c.backup,L"installation.txt","bootloader/payloads/hekate_nova_pro_6.5.5_v34_1.bin"));','C(Has(c.backup,L"installation.txt","payload.bin"));')
s=s.replace('C(c.retired==4);','C(c.retired==5);').replace('C(Equals(c.backup,L"hekate_nova_pro_6.5.5_v34_1.bin","OLD CURRENT FILENAME"));','C(Equals(c.backup,L"retired-sd/hekate_nova_pro_6.5.5_v34_1.bin","OLD CURRENT FILENAME"));')
f.write_text(s)
f=d/'test_installer.py';s=f.read_text().replace("'-lsetupapi','-ladvapi32'","'-lsetupapi','-ladvapi32','-lshell32'");f.write_text(s)
print('Configured 34-file installer, complementary PC ZIP, embedded notices and PC-backup tests.')
