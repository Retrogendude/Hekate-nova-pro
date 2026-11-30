from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,json,re,xml.etree.ElementTree as ET
w=Path(__file__).resolve().parent;p=w/'hekate-nova-pro-v34.1';o=w.parent/'outputs';d=w/'nova-installer-1.7';sha=lambda b:hashlib.sha256(b).hexdigest()
pkg=json.loads((w/'nova34_1-package-check.json').read_text());assert pkg['passed']
ui=json.loads((w/'nova34_1-home-check.json').read_text());assert ui['passed']and ui['cases']==168
test=json.loads((d/'build/test-result.json').read_text());assert test['passed']
nyx=(p/'output/nyx.bin').read_bytes();original=(p/'output/hekate.bin').read_bytes()
assert nyx[0x98:0x9f]==b'GCTC195'and original[0x118:0x11f]==b'ICTC655'
assert b'Hekate Nova Pro 34.1 - automatic dock output'in nyx
assert b'Five columns'in nyx and b'Console dock'in nyx and b'no unplug required'in nyx
for suffix in ('','-8GB'):
 name='hekate-nova-pro-v34.1'+suffix+'.zip';assert sha((o/name).read_bytes())==pkg['archives'][name]['sha256']
 with ZipFile(o/name)as z:
  assert len(z.namelist())==159 and z.read('bootloader/sys/nyx.bin')==nyx
  for n,h in json.loads(z.read('BUNDLE-MANIFEST.json')).items():assert sha(z.read(n))==h,n
  payload=bytearray(original)
  if suffix:payload[0x122]|=1
  assert z.read('bootloader/update.bin')==payload
  alias=next(n for n in z.namelist()if n.startswith('bootloader/payloads/hekate_nova_pro_'));assert z.read(alias)==payload
  assert z.read('bootloader/sys/Nova-Chinese-Simplified.nyxf')==(p/'nyx/nyx_gui/fonts/sd/Nova-Chinese-Simplified.nyxf').read_bytes()
  assert not any(n in z.namelist()for n in ('bootloader/nyx.ini','bootloader/hekate_ipl.ini'))
  with ZipFile(o/('hekate-nova-pro-v34.0.1'+suffix+'.zip'))as old:
   for n in old.namelist():
    if n.startswith(('wallpapers/','icone/','fonts/','bootloader/res/'))and not n.endswith('/'):assert z.read(n)==old.read(n),n
# Refresh the source tools and include the licensed font input and corpus so
# the Chinese subset can be regenerated without guessing the input revision.
target=o/'hekate-nova-pro-v34.1-sources.zip'
with ZipFile(target)as z:files={n:z.read(n)for n in z.namelist()}
for f in w.glob('*nova34_1*.py'):files['build-tools/'+f.name]=f.read_bytes()
for name in ('nova34_1-zh-characters.json',):files['build-tools/'+name]=(w/name).read_bytes()
for name in ('NotoSansCJKsc-Regular.otf','OFL.txt','SOURCES.json'):files['build-tools/nova33-language-resources/'+name]=(w/'nova33-language-resources'/name).read_bytes()
files['verification/nova34_1-chinese-font.json']=(w/'nova34_1-chinese-font.json').read_bytes()
for f in p.rglob('*'):
 rel=f.relative_to(p)
 if f.is_file()and not any(x in ('build','output','.git','__pycache__')for x in rel.parts)and f.name not in ('payload_00.h','payload_01.h'):assert files['hekate-nova-pro-v34.1/'+rel.as_posix()]==f.read_bytes(),str(rel)
with ZipFile(target,'w',ZIP_DEFLATED,compresslevel=6)as z:
 for n,b in sorted(files.items()):z.writestr(n,b)
pkg['archives'][target.name]={'bytes':target.stat().st_size,'sha256':sha(target.read_bytes()),'files':len(files)}
(w/'nova34_1-package-check.json').write_text(json.dumps(pkg,indent=2));(o/'hekate-nova-pro-v34.1-SHA256.txt').write_text(''.join(v['sha256']+'  '+n+'\n'for n,v in pkg['archives'].items()))
exe=o/'Hekate-Nova-Pro-v34.1-Installation-v1.7.exe';assert exe.is_file()
identity=ET.fromstring((d/'app.manifest').read_text()).find('{urn:schemas-microsoft-com:asm.v1}assemblyIdentity').attrib['version'];assert identity=='34.1.0.7'
note="""HEKATE NOVA PRO v34.1 — INSTALLATEUR WINDOWS 1.7

Choisir la lettre de la carte SD et installer. Standard pour une console normale ; 8GB expérimental uniquement pour une console physiquement modifiée en RAM. Les 159 fichiers sont intégrés et vérifiés, sans téléchargement supplémentaire. L'installateur ne partitionne pas la carte et n'injecte pas de payload.

Les configurations, appairages, fonds d'écran, icônes et polices personnels sont conservés. Les fichiers remplacés sont sauvegardés dans nova-backups. Utiliser le payload v34.1 fourni.

Réglages Nyx > Apparence > Disposition : choisir Tuiles, Carrousel, 5 tuiles verticales, Mosaïque, Panorama ou Dock console, puis Enregistrer et recharger. L'installation ne remplace pas la disposition enregistrée. Dans Dock console, choisir l'une des cinq icônes puis Ouvrir. Dans Mosaïque, l'assistant est la sixième tuile.

Les correctifs TV de v34.0.1 sont inclus. Pour une connexion automatique, garder la détection automatique du dock activée et sauvegardée dans les réglages TV / Dock.

Compilation ARM, en-têtes et 168 contrôles d'interface LVGL réels réussis sur PC, dont clics et choix en attente. Huit langues et tailles de texte 20/30/36 vérifiées. Installation complète et empreintes Standard / 8GB testées dans des dossiers temporaires. Aucun accès à une SD physique ni essai HDMI sur console effectué ici. Tester les nouvelles dispositions sur console.
"""
(d/'LIRE-MOI.txt').write_text(note,encoding='utf-8');(o/'INSTALLATEUR-NOVA-v1.7-LIRE-MOI.txt').write_text(note,encoding='utf-8')
report={'passed':True,'nova_version':'34.1','installer_version':'1.7','files_per_variant':159,'installer_bytes':exe.stat().st_size,'installer_sha256':sha(exe.read_bytes()),'native_tests':test,'home_ui_cases':168,'layouts':6,'languages':8,'physical_sd_written':False,'hardware_validated':False,'source_sha256':{f.name:sha(f.read_bytes())for f in d.iterdir()if f.is_file()},'system_dll_imports':re.findall(r'DLL Name: (.+)',(d/'build/pe-imports.txt').read_text())}
(o/'INSTALLATEUR-NOVA-v1.7-VERIFICATION.json').write_text(json.dumps(report,indent=2))
zipname=o/'Hekate-Nova-Pro-v34.1-Installateur-v1.7.zip'
with ZipFile(zipname,'w',ZIP_DEFLATED)as z:
 for f in (exe,o/'INSTALLATEUR-NOVA-v1.7-LIRE-MOI.txt',o/'INSTALLATEUR-NOVA-v1.7-VERIFICATION.json'):z.write(f,f.name)
source=o/'Hekate-Nova-Pro-Installateur-v1.7-sources.zip'
with ZipFile(source,'w',ZIP_DEFLATED)as z:
 for f in d.iterdir():
  if f.is_file():z.write(f,'nova-installer-1.7/'+f.name)
 for name in ('package_nova34_1.py','finish_nova34_1.py'):z.write(w/name,'build-tools/'+name)
(o/'INSTALLATEUR-NOVA-v1.7-SHA256.txt').write_text(''.join(sha(f.read_bytes())+'  '+f.name+'\n'for f in (exe,zipname,source)))
state={'version':'34.1','compiled':True,'published':False,'hardware_validated':False,'home_layouts':6,'new_home_layouts':['Five columns','Mosaic','Panorama','Console dock'],'real_lvgl_cases':168,'languages':8,'text_sizes':[20,30,36],'ui_preview':'outputs/preview-nova34.1/apercu-dispositions.png','tv_fixes_from':'34.0.1; same service and driver sources verified','packages_verified':True,'installer_version':'1.7','installer_native_tests':test['result'],'installer_sha256':report['installer_sha256'],'physical_sd_written':False}
(w/'nova34_1-status.json').write_text(json.dumps(state,indent=2))
notes=o/'NOTES-PROCHAINE-VERSION-NOVA.md'
if notes.exists():
 with notes.open('a',encoding='utf-8')as f:f.write('\n\n### 30 novembre 2026 — v34.1 / nouvelles dispositions\n\nAjout : cinq tuiles verticales égales, Mosaïque 3 × 2 avec assistant, Panorama et Dock console. Les six choix sont dans Apparence > Disposition. Aucun défilement vertical supplémentaire. 168 cas LVGL, huit langues et tailles 20/30/36 contrôlés sur PC ; compilation et installateur 1.7 vérifiés. Correctifs TV de v34.0.1 conservés sur sources identiques. À tester sur console : choix et sauvegarde des six dispositions, navigation tactile/Joy-Con et affichage TV. Publication GitHub non effectuée pour cette livraison.\n')
print(json.dumps(report,indent=2))
