"""Verify and package installer 1.8; preserve all published 34.1 artifacts."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,json,re,xml.etree.ElementTree as ET
w=Path(__file__).resolve().parent;o=w.parent/'outputs';d=w/'nova-installer-1.8';sha=lambda b:hashlib.sha256(b).hexdigest()
tested=json.loads((d/'build/test-result.json').read_text());assert tested['passed']
old=json.loads((w/'nova34_1-package-check.json').read_text());assert old['passed']
inventories={}
for variant,suffix in ((4,''),(8,'-8GB')):
 base=o/('hekate-nova-pro-v34.1'+suffix+'.zip');assert sha(base.read_bytes())==old['archives'][base.name]['sha256']
 stage=d/'build'/('payload'+str(variant));files={f.relative_to(stage).as_posix():f.read_bytes()for f in stage.rglob('*')if f.is_file()}
 assert len(files)==160
 assert files['payload.bin']==files['bootloader/update.bin']
 assert bool(files['payload.bin'][0x122]&1)==bool(variant==8)
 inventory=json.loads(files['BUNDLE-MANIFEST.json']);assert set(inventory)==set(files)-{'BUNDLE-MANIFEST.json'}
 for n,h in inventory.items():assert sha(files[n])==h,n
 with ZipFile(base)as z:
  assert set(files)==set(z.namelist())|{'payload.bin'}
  for n in z.namelist():
   if n not in ('BUILD-INFO.json','BUNDLE-MANIFEST.json'):assert files[n]==z.read(n),n
 inventories[str(variant)]={n:sha(b)for n,b in sorted(files.items())}
identity=ET.fromstring((d/'app.manifest').read_text()).find('{urn:schemas-microsoft-com:asm.v1}assemblyIdentity').attrib['version'];assert identity=='34.1.0.8'
exe=o/'Hekate-Nova-Pro-v34.1-Installation-v1.8.exe';assert exe.is_file()
note="""HEKATE NOVA PRO v34.1 — INSTALLATEUR WINDOWS 1.8
3 décembre 2026

Cette révision améliore l'installation ; le programme Nova reste en v34.1.

- payload.bin à la racine est remplacé par le payload actuel, correspondant au choix Standard ou 8GB. Il est également fourni lors d'une nouvelle installation.
- Les anciens payloads Hekate Nova reconnus par leur nom de version sont retirés de la racine et de bootloader/payloads. La version installée et sa variante choisie restent en place.
- Les anciennes copies sont déplacées dans nova-backups/<installation>/obsolete-payloads en conservant leur chemin d'origine. Le précédent payload.bin est sauvegardé dans la même sauvegarde, à son emplacement relatif habituel.
- Le rapport installation.txt indique les fichiers retirés (RETIRE), copiés, identiques et personnalisations conservées. En cas d'échec avant la validation finale, les fichiers remplacés et retirés sont restaurés.
- Le nettoyage est limité à ces deux emplacements. Il ne parcourt pas les autres dossiers et ne retire pas les outils .bin d'autres projets, tels que fusee.bin. Les fichiers Hekate officiels ne sont pas assimilés à Nova.

Utilisation : lancer l'exécutable, choisir la lettre de la carte SD, garder Standard pour une console normale puis installer. Le choix 8GB expérimental est réservé à une console physiquement modifiée en RAM. Attendre la confirmation, puis éjecter la carte avec Windows. Aucun formatage requis ; aucune injection de payload effectuée par l'installateur.

Réglages, appairages, emuMMC, jeux, fonds, icônes et polices personnels sont conservés. Les anciens fichiers restent récupérables dans nova-backups. La liste active des payloads n'affiche plus les anciennes versions Nova retirées.

Vérifications PC : 447 assertions natives avec extraction réelle des deux packs intégrés, comparaison des empreintes, remplacement de payload.bin Standard/8GB, nettoyage ciblé, sauvegardes, réinstallation, restauration après échec, fichiers verrouillés/lecture seule ou modifiés pendant l'installation, annulation et conservation des autres outils. Aucun accès à une carte SD physique effectué ici. Le payload et Nyx sont strictement identiques aux binaires publiés en v34.1.
"""
(o/'INSTALLATEUR-NOVA-v1.8-LIRE-MOI.txt').write_text(note,encoding='utf-8');(d/'LIRE-MOI.txt').write_text(note,encoding='utf-8')
report={'passed':True,'nova_version':'34.1','installer_version':'1.8','date':'2026-12-03','files_per_variant':160,'installer_bytes':exe.stat().st_size,'installer_sha256':sha(exe.read_bytes()),'native_tests':tested,'firmware_matches_published_v34_1':True,'physical_sd_written':False,'cleanup_directories':['SD root','bootloader/payloads'],'cleanup_backup_directory':'nova-backups/<installation>/obsolete-payloads','root_payload_bin':'current standard/8GB payload, replaces previous file','source_sha256':{f.name:sha(f.read_bytes())for f in d.iterdir()if f.is_file()},'variant_inventory':inventories,'system_dll_imports':re.findall(r'DLL Name: (.+)',(d/'build/pe-imports.txt').read_text())}
(o/'INSTALLATEUR-NOVA-v1.8-VERIFICATION.json').write_text(json.dumps(report,indent=2))
zpath=o/'Hekate-Nova-Pro-v34.1-Installateur-v1.8.zip'
with ZipFile(zpath,'w',ZIP_DEFLATED)as z:
 for f in (exe,o/'INSTALLATEUR-NOVA-v1.8-LIRE-MOI.txt',o/'INSTALLATEUR-NOVA-v1.8-VERIFICATION.json'):z.write(f,f.name)
source=o/'Hekate-Nova-Pro-Installateur-v1.8-sources.zip'
with ZipFile(source,'w',ZIP_DEFLATED)as z:
 for f in d.iterdir():
  if f.is_file():z.write(f,'nova-installer-1.8/'+f.name)
 for f in (w/'prepare_installer_1_8.py',w/'finish_installer_1_8.py'):z.write(f,'build-tools/'+f.name)
rows={
'fr':"Installateur 1.8 pour Nova v34.1 : payload.bin remplacé par la version actuelle ; anciennes copies Nova retirées de la racine et de bootloader/payloads, puis sauvegardées dans nova-backups. Conservation de la version courante, des autres outils .bin et des réglages. Restauration après échec et journal des retraits. 447 assertions Windows natives réussies ; aucune SD physique utilisée. Binaires Nova inchangés.",
'en':"Installer 1.8 for Nova v34.1: replace payload.bin with the current version; retire obsolete Nova copies from the SD root and bootloader/payloads into nova-backups. Preserve the current variant, unrelated .bin tools and settings. Roll back on failure and record retired files. 447 native Windows assertions passed; no physical SD used. Nova firmware binaries unchanged.",
'es':"Instalador 1.8 para Nova v34.1: sustituye payload.bin por la versión actual y retira las copias antiguas de Nova de la raíz y bootloader/payloads, guardándolas en nova-backups. Conserva la variante actual, otras herramientas .bin y los ajustes. Restauración tras error y registro de archivos retirados. 447 comprobaciones nativas Windows superadas, sin SD física. Binarios Nova sin cambios.",
'it':"Installatore 1.8 per Nova v34.1: aggiorna payload.bin e sposta le vecchie copie Nova dalla radice e da bootloader/payloads in nova-backups. Mantiene la variante corrente, gli altri strumenti .bin e le impostazioni. Ripristino in caso di errore e registro dei file rimossi. 447 verifiche Windows native superate, senza SD fisica. Binari Nova invariati.",
'de':"Installer 1.8 für Nova v34.1: payload.bin durch die aktuelle Version ersetzen; alte Nova-Kopien aus SD-Stammverzeichnis und bootloader/payloads nach nova-backups verschieben. Aktuelle Variante, andere .bin-Werkzeuge und Einstellungen bleiben erhalten. Wiederherstellung bei Fehlern und Protokoll entfernter Dateien. 447 native Windows-Prüfungen bestanden; keine physische SD verwendet. Nova-Binärdateien unverändert.",
'pt':"Instalador 1.8 para Nova v34.1: atualiza payload.bin e retira cópias antigas de Nova da raiz e de bootloader/payloads, guardando-as em nova-backups. Mantém a variante atual, outras ferramentas .bin e as definições. Restauração após falha e registo dos ficheiros retirados. 447 verificações Windows nativas aprovadas, sem SD física. Binários Nova inalterados.",
'ru':"Установщик 1.8 для Nova v34.1 заменяет payload.bin текущей версией и переносит старые копии Nova из корня SD и bootloader/payloads в nova-backups. Текущий вариант, другие инструменты .bin и настройки сохраняются. При ошибке файлы восстанавливаются, удаления записываются в журнал. Пройдено 447 проверок Windows без физической SD. Двоичные файлы Nova не изменены.",
'zh-CN':"Nova v34.1 的安装程序 1.8：用当前版本替换 payload.bin，并将 SD 根目录及 bootloader/payloads 中的旧版 Nova 副本移至 nova-backups。保留当前版本、其他 .bin 工具和设置。失败时恢复文件，并记录清理结果。已通过 447 项原生 Windows 检查，未使用实体 SD 卡。Nova 固件二进制文件未更改。"
}
assets=[exe,zpath,source,o/'INSTALLATEUR-NOVA-v1.8-LIRE-MOI.txt',o/'INSTALLATEUR-NOVA-v1.8-VERIFICATION.json']
for lang,text in rows.items():
 f=o/('CHANGELOG-INSTALLATEUR1.8-'+lang+'.md');f.write_text('# Hekate Nova Pro v34.1 — Installer 1.8\n\n'+text+'\n',encoding='utf-8');assets.append(f)
sums=o/'INSTALLATEUR-NOVA-v1.8-SHA256.txt';sums.write_text(''.join(sha(f.read_bytes())+'  '+f.name+'\n'for f in assets));assets.append(sums)
with ZipFile(zpath)as z:assert z.testzip()is None and sha(z.read(exe.name))==report['installer_sha256']
state={'compiled':True,'passed':True,'published':False,'nova_version':'34.1','installer_version':'1.8','native_tests':tested['result'],'physical_sd_written':False,'assets':{f.name:{'path':str(f),'bytes':f.stat().st_size,'sha256':sha(f.read_bytes())}for f in assets}}
(w/'nova-installer-1.8-status.json').write_text(json.dumps(state,indent=2));print(json.dumps({k:v for k,v in report.items()if k not in ('variant_inventory','source_sha256')},indent=2))
