from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,json,xml.etree.ElementTree as ET
w=Path(__file__).resolve().parent;o=w.parent/'outputs';d=w/'nova-installer-1.9';sha=lambda b:hashlib.sha256(b).hexdigest()
tested=json.loads((d/'build/test-result.json').read_text());assert tested['passed']
base=json.loads((w/'nova34_1-package-check.json').read_text());inventories={}
note="""HEKATE NOVA PRO v34.1 — INSTALLATEUR ESSENTIEL 1.9
3 décembre 2026

L'installation copie uniquement 34 fichiers utiles à la console : payload.bin, bootloader/update.bin, modules de démarrage et diagnostic, ressources graphiques nécessaires, police Lecture, police chinoise requise, fond Carbon-Cyan et icônes par défaut.

Aucun dossier de documentation, outil de conversion, source, rapport de vérification, manifeste, BUILD-INFO, licence ou fichier LIRE-MOI n'est copié sur la SD. Les contrôles d'intégrité restent intégrés à l'exécutable. Les licences et attributions restent jointes à la distribution et accessibles par le bouton « Notice et licences (PC) » de l'installateur, sans ajout sur la carte.

Le nettoyage retire les anciennes versions Nova et les anciens fichiers superflus reconnus par leur nom et leur empreinte. Les journaux TV, Bluetooth et diagnostics Nova sont retirés ; les anciennes sauvegardes nova-backups sont également déplacées hors de la SD. Les dossiers devenus vides sont retirés. Les fichiers inconnus ou modifiés, réglages, appairages, emuMMC, jeux, outils tiers et bibliothèques personnelles de fonds/polices/icônes sont conservés.

Les fichiers retirés ou remplacés sont copiés et vérifiés avant retrait, dans une archive sur le PC :
%LOCALAPPDATA%/HekateNova/Backups/<installation>/
Le contenu nettoyé de la SD est dans retired-sd. L'archive conserve aussi le rapport installation.txt sur le PC. En cas d'échec traité par l'installateur, les anciens fichiers sont restaurés depuis cette archive.

Utilisation : lancer l'exécutable, choisir la lettre de la carte SD, sélectionner Standard pour une console normale, puis installer et attendre la validation. Le choix 8GB expérimental est réservé aux consoles physiquement modifiées en RAM. Aucun formatage ou injection de payload effectué. Les binaires Nova restent ceux de v34.1.

COMPLÉMENTS FACULTATIFS
Hekate-Nova-Pro-v34.1-Complements-PC.zip contient les outils pour fonds et polices, les documents et licences, les autres fonds/polices fournis et les données de construction historiques. Extraire sur le PC ; copier seulement les ressources choisies dans fonts, wallpapers ou icone si souhaité. La notice complète et les sources sont aussi disponibles sur GitHub.

INSTALLATION MANUELLE ESSENTIELLE
Les archives SD-Essentielle contiennent un dossier SD et des documents PC. Copier uniquement le contenu du dossier SD à la racine de la carte. La copie manuelle n'effectue pas le nettoyage automatique des anciennes installations.

Les journaux Nova peuvent être recréés lors de son utilisation ou de diagnostics ; ils ne font pas partie des fichiers installés. Cette révision ne modifie pas le programme Nova.

Vérifications : 250 assertions natives Windows, migration d'un ancien pack complet, installation neuve de 34 fichiers, archives sur PC et restauration vérifiée, conservation des fichiers personnels, licences intégrées et variantes Standard/8GB. Aucun accès à une carte SD physique pendant ces contrôles.

GitHub : https://github.com/Retrogendude/Hekate-nova-pro/releases/tag/v34.1
"""
(o/'INSTALLATEUR-NOVA-v1.9-LIRE-MOI.txt').write_text(note,encoding='utf-8');(d/'LIRE-MOI.txt').write_text(note,encoding='utf-8')
for variant,suffix in ((4,''),(8,'-8GB')):
 original=o/('hekate-nova-pro-v34.1'+suffix+'.zip');assert sha(original.read_bytes())==base['archives'][original.name]['sha256']
 stage=d/'build'/('payload'+str(variant));files={f.relative_to(stage).as_posix():f.read_bytes()for f in stage.rglob('*')if f.is_file()};assert len(files)==34
 assert set(files)==set(json.loads((d/'runtime-files.json').read_text()))
 with ZipFile(original)as z:
  for n,b in files.items():assert b==z.read('bootloader/update.bin'if n=='payload.bin'else n),n
 assert files['payload.bin']==files['bootloader/update.bin']and bool(files['payload.bin'][0x122]&1)==bool(variant==8)
 inventories[str(variant)]={n:sha(b)for n,b in files.items()}
 target=o/('Hekate-Nova-Pro-v34.1-SD-Essentielle'+suffix+'-v1.9.zip')
 with ZipFile(target,'w',ZIP_DEFLATED)as z:
  for n,b in sorted(files.items()):z.writestr('SD/'+n,b)
  z.writestr('Documents-PC/NOTICE.txt',note.encode());z.write(d/'licences-notice.txt','Documents-PC/LICENCES.txt')
 with ZipFile(target)as z:assert z.testzip()is None
assert ET.fromstring((d/'app.manifest').read_text()).find('{urn:schemas-microsoft-com:asm.v1}assemblyIdentity').attrib['version']=='34.1.0.9'
exe=o/'Hekate-Nova-Pro-v34.1-Installation-v1.9.exe';assert exe.is_file()
report={'passed':True,'nova_version':'34.1','installer_version':'1.9','date':'2026-12-03','files_per_variant':34,'old_installer_files_per_variant':160,'installer_bytes':exe.stat().st_size,'installer_sha256':sha(exe.read_bytes()),'native_tests':tested,'firmware_matches_published_v34_1':True,'physical_sd_written':False,'pc_backup_directory':'%LOCALAPPDATA%/HekateNova/Backups/<installation>','sd_documentation_or_tools_installed':False,'licence_notices_embedded':True,'default_assets_only_on_fresh_install':True,'existing_personal_assets_preserved':True,'variant_inventory':inventories,'source_sha256':{f.name:sha(f.read_bytes())for f in d.iterdir()if f.is_file()}}
(o/'INSTALLATEUR-NOVA-v1.9-VERIFICATION.json').write_text(json.dumps(report,indent=2))
zpath=o/'Hekate-Nova-Pro-v34.1-Installateur-v1.9.zip'
with ZipFile(zpath,'w',ZIP_DEFLATED)as z:
 for f in (exe,o/'INSTALLATEUR-NOVA-v1.9-LIRE-MOI.txt',o/'INSTALLATEUR-NOVA-v1.9-VERIFICATION.json'):z.write(f,f.name)
 z.write(d/'licences-notice.txt','Documents-PC/LICENCES.txt')
source=o/'Hekate-Nova-Pro-Installateur-v1.9-sources.zip'
with ZipFile(source,'w',ZIP_DEFLATED)as z:
 for f in d.iterdir():
  if f.is_file():z.write(f,'nova-installer-1.9/'+f.name)
 for name in ('prepare_installer_1_9.py','configure_installer_1_9.py','finish_installer_1_9.py'):z.write(w/name,'build-tools/'+name)
rows={
'fr':"Installateur essentiel 1.9 : 34 fichiers utiles sur la SD au lieu de 160. Documentation, licences, outils de fonds/polices, sources, manifests et rapports hors de la SD. Compléments séparés sur PC/GitHub ; licences intégrées accessibles depuis l'exécutable. Nettoyage des anciens fichiers Nova reconnus et journaux, transfert de nova-backups vers une archive vérifiée sur le PC, restauration après échec. Réglages, appairages, outils tiers et fichiers personnels conservés. 250 assertions Windows natives réussies ; binaires Nova v34.1 inchangés.",
'en':"Essential installer 1.9: 34 runtime files on SD instead of 160. Documentation, licences, wallpaper/font tools, sources, manifests and reports stay off SD. Separate PC/GitHub extras; embedded licence notices remain accessible. Clean recognized old Nova files and logs, archive nova-backups on PC with verified copies and restore on failure. Preserve settings, pairing, third-party tools and personal files. 250 native Windows assertions passed; Nova v34.1 binaries unchanged.",
'es':"Instalador esencial 1.9: 34 archivos en SD en vez de 160. Documentos, licencias, herramientas de fondos/fuentes, código, manifiestos e informes fuera de la SD. Complementos separados en PC/GitHub y licencias integradas accesibles. Limpieza de archivos Nova y registros reconocidos, traslado verificado de nova-backups al PC y restauración tras error. Ajustes, emparejamientos, herramientas y archivos personales conservados. 250 comprobaciones Windows superadas; binarios Nova v34.1 sin cambios.",
'it':"Installatore essenziale 1.9: 34 file sulla SD invece di 160. Documenti, licenze, strumenti per sfondi/font, sorgenti, manifesti e rapporti fuori dalla SD. Complementi separati su PC/GitHub e licenze integrate accessibili. Pulizia dei vecchi file Nova e registri riconosciuti, archivio nova-backups verificato sul PC e ripristino in caso di errore. Impostazioni, associazioni e file personali conservati. 250 verifiche Windows superate; binari Nova v34.1 invariati.",
'de':"Essentieller Installer 1.9: 34 Laufzeitdateien statt 160 auf der SD. Dokumente, Lizenzen, Hintergrund-/Schriftwerkzeuge, Quellen, Manifeste und Berichte bleiben auf PC/GitHub. Lizenztexte sind im Installer zugänglich. Erkannte alte Nova-Dateien und Protokolle bereinigen, nova-backups geprüft auf dem PC archivieren, bei Fehlern wiederherstellen. Einstellungen, Kopplungen und persönliche Dateien erhalten. 250 native Windows-Prüfungen bestanden; Nova-v34.1-Binärdateien unverändert.",
'pt':"Instalador essencial 1.9: 34 ficheiros na SD em vez de 160. Documentação, licenças, ferramentas de fundos/fontes, código, manifestos e relatórios fora da SD. Complementos separados no PC/GitHub e licenças integradas acessíveis. Limpeza de ficheiros Nova e registos reconhecidos, arquivo verificado de nova-backups no PC e restauração após falha. Definições, emparelhamentos e ficheiros pessoais mantidos. 250 verificações Windows aprovadas; binários Nova v34.1 inalterados.",
'ru':"Основной установщик 1.9: 34 рабочих файла на SD вместо 160. Документы, лицензии, инструменты фонов/шрифтов, исходники, манифесты и отчёты вынесены на ПК/GitHub; тексты лицензий доступны в установщике. Очистка распознанных старых файлов и журналов Nova, проверенный перенос nova-backups на ПК и восстановление при ошибке. Настройки, сопряжения и личные файлы сохранены. Пройдено 250 проверок Windows; двоичные файлы Nova v34.1 не изменены.",
'zh-CN':"精简安装程序 1.9：SD 仅安装 34 个运行文件，而非 160 个。文档、许可证、背景与字体转换工具、源代码、清单及报告保留在 PC/GitHub；安装程序内可查看许可证。清理可识别的旧 Nova 文件与日志，将 nova-backups 验证归档至 PC，失败时恢复。保留设置、配对、第三方工具及个人文件。已通过 250 项原生 Windows 检查，Nova v34.1 二进制文件未更改。"
}
assets=[exe,zpath,source,o/'INSTALLATEUR-NOVA-v1.9-LIRE-MOI.txt',o/'INSTALLATEUR-NOVA-v1.9-VERIFICATION.json',o/'Hekate-Nova-Pro-v34.1-Complements-PC.zip',o/'Hekate-Nova-Pro-v34.1-SD-Essentielle-v1.9.zip',o/'Hekate-Nova-Pro-v34.1-SD-Essentielle-8GB-v1.9.zip',o/'INSTALLATEUR-NOVA-v1.9.png']
for lang,text in rows.items():
 f=o/('CHANGELOG-INSTALLATEUR1.9-'+lang+'.md');f.write_text('# Hekate Nova Pro v34.1 — Installer 1.9\n\n'+text+'\n',encoding='utf-8');assets.append(f)
sums=o/'INSTALLATEUR-NOVA-v1.9-SHA256.txt';sums.write_text(''.join(sha(f.read_bytes())+'  '+f.name+'\n'for f in assets));assets.append(sums)
with ZipFile(zpath)as z:assert z.testzip()is None and sha(z.read(exe.name))==report['installer_sha256']
status={'compiled':True,'passed':True,'published':False,'installer_version':'1.9','nova_version':'34.1','native_tests':tested['result'],'files_per_variant':34,'physical_sd_written':False,'assets':{f.name:{'path':str(f),'bytes':f.stat().st_size,'sha256':sha(f.read_bytes())}for f in assets}}
(w/'nova-installer-1.9-status.json').write_text(json.dumps(status,indent=2));print(json.dumps({k:v for k,v in report.items()if k not in ('source_sha256','variant_inventory')},indent=2))
