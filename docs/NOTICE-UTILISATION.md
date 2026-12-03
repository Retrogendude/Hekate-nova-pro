# Hekate Nova Pro — notice d’utilisation

Guide pour la **v34.1**, sur base Hekate 6.5.5 / Nyx 1.9.5. Mise à jour : 3 décembre 2026.

[Paquet d’installation v34.1](https://github.com/Retrogendude/Hekate-nova-pro/releases/tag/v34.1) · [Historique](../CHANGELOG.md) · [Notes de la v34.1](releases/v34.1.md)

Nova s’utilise sur une console disposant déjà d’une méthode de démarrage compatible avec Hekate. La méthode de lancement dépend du modèle et de l’installation existante.

## Choisir une disposition d’accueil

Dans **Réglages Nyx → Apparence → Disposition**, choisir l’un des six boutons puis **Enregistrer et recharger**. Fermer sans enregistrer annule le choix en attente. Une mise à jour garde la disposition déjà enregistrée.

| Disposition | Présentation |
|---|---|
| Tuiles | Grande tuile Démarrer et quatre raccourcis. |
| Carrousel | Cartes horizontales avec commande Ouvrir. |
| 5 tuiles verticales | Cinq colonnes de largeur et hauteur identiques, toutes visibles. |
| Mosaïque | Deux rangées de trois tuiles ; l’assistant est la sixième tuile. |
| Panorama | Grande tuile Démarrer horizontale, puis quatre raccourcis. |
| Dock console | Cinq icônes sous un aperçu ; choisir l’icône, puis Ouvrir. |

![Les quatre nouvelles dispositions, rendu du code sur PC](images/preview-v34.1/apercu-dispositions.png)

L’assistant reste en haut pour les autres dispositions. Fonds, polices, couleurs, transparences et icônes personnalisées s’appliquent aux nouveaux agencements.

## Installation et premier démarrage

**Installateur Windows 1.9** : télécharger `Hekate-Nova-Pro-v34.1-Installation-v1.9.exe`, sélectionner la lettre de la SD puis installer. Les fichiers remplacés sont sauvegardés et les préférences conservées. Utiliser ensuite le payload v34.1 fourni. L’installateur ne partitionne pas et n’injecte pas de payload.

## Installateur essentiel 1.9 — 3 décembre 2026

**Installation allégée : 34 fichiers utiles sur la SD, au lieu de 160.** L’exécutable passe d’environ 29,6 Mo à 9,5 Mo. Les binaires Nova restent ceux de v34.1.

- Modules de démarrage et diagnostic, ressources nécessaires, police Lecture et police chinoise requise, fond Carbon-Cyan et icônes par défaut.
- Aucun outil, source, dossier de documentation, rapport de vérification, manifeste, BUILD-INFO, licence ou LIRE-MOI installé sur la SD. Les vérifications restent intégrées à l’exécutable ; les notices de licence restent accessibles par le bouton **Notice et licences (PC)**.
- Nettoyage des anciens fichiers Nova reconnus, des journaux TV / Bluetooth / diagnostics et des anciens `nova-backups`. Copie vérifiée et archivage **sur le PC**, sous `%LOCALAPPDATA%/HekateNova/Backups`, avec restauration en cas d’échec traité par l’installateur. Les dossiers devenus vides sont retirés.
- Réglages, appairages, emuMMC, jeux, outils tiers, fichiers inconnus ou modifiés et bibliothèques personnelles de fonds/polices/icônes conservés.
- **250 assertions Windows natives réussies** : installation neuve de 34 fichiers, migration d’un ancien pack complet, sauvegarde PC et restauration, variantes Standard/8GB, licences intégrées et conservation des données. Aucun accès à une SD physique dans ces contrôles.

### Téléchargements conseillés

- **Installateur** : `Hekate-Nova-Pro-v34.1-Installation-v1.9.exe`, également fourni dans un ZIP.
- **Compléments facultatifs à extraire sur PC** : `Hekate-Nova-Pro-v34.1-Complements-PC.zip` — outils de fonds/polices, documentation, licences, autres ressources et informations historiques.
- **Copie manuelle essentielle** : `Hekate-Nova-Pro-v34.1-SD-Essentielle-v1.9.zip` ou son pack 8GB séparé. Copier uniquement le contenu du dossier **SD** sur la carte ; les documents PC restent à part. La copie manuelle n’effectue pas le nettoyage automatique.
- Sources de l’installateur, notice, changelogs en huit langues et empreintes `INSTALLATEUR-NOVA-v1.9-SHA256.txt` joints.

Les journaux Nova peuvent être recréés pendant son utilisation ; ils ne sont pas inclus dans l’installation essentielle. Les anciennes révisions restent disponibles à titre d’historique.

**Installation manuelle** :

1. Dans les fichiers de la [release v34.1](https://github.com/Retrogendude/Hekate-nova-pro/releases/tag/v34.1), télécharger **Hekate-Nova-Pro-v34.1-SD-Essentielle-v1.9.zip** et le décompresser sur l’ordinateur.
2. Console éteinte, conserver une copie du dossier bootloader et des réglages de la carte SD.
3. Copier uniquement le contenu du dossier **SD** de l’archive essentielle à la racine de la carte. Garder **Documents-PC** sur le PC. Fusionner les dossiers existants et remplacer les fichiers livrés par la mise à jour.
4. Conserver les configurations de démarrage, les fonds et polices personnels, ainsi que les fichiers privés d’appairage. Aucun formatage n’est nécessaire pour installer cette mise à jour.
5. Utiliser **payload.bin** avec la méthode habituelle si elle nécessite un payload externe. Le fichier **bootloader/update.bin** correspondant est également fourni.
6. Remettre la SD dans la console et démarrer Nova. Le payload et le fichier bootloader/sys/nyx.bin doivent appartenir à un ensemble cohérent.

Au premier lancement, le réglage de date et d’heure d’origine est accompagné du choix de langue. Le fond Carbon, les couleurs Nova et les fenêtres à 75 % de transparence sont les valeurs par défaut d’une nouvelle installation. Les préférences déjà enregistrées restent prioritaires lors d’une mise à jour.

### Organisation de la carte SD

```text
Racine de la carte SD/
├── bootloader/
│   ├── sys/
│   └── update.bin
├── fonts/
│   ├── Lecture.nyxf
│   ├── Lecture-renforcee.nyxf # complément facultatif
│   ├── Lecture-fixe.nyxf      # complément facultatif
│   └── MaPolice.nyxf          # facultatif
├── wallpapers/
│   ├── Nova-Carbon-Cyan.bmp
│   └── MonFond.bmp            # facultatif
└── icone/
    └── diagnostic.png        # exemple facultatif
```

Les fichiers MaPolice.nyxf, MonFond.bmp et diagnostic.png ci-dessus sont des exemples à ajouter soi-même.

## Se repérer dans les menus

| Menu | Utilisation |
|---|---|
| Accueil | Configurations de démarrage, payloads, emuMMC et accès aux diagnostics. |
| Outils | Stockage, sauvegarde/restauration, accès USB et partitionnement. |
| Infos | Informations matérielles et système. |
| Diagnostic | Catégories de contrôles, tests individuels ou complets, résultats et export. |
| Réglages | Langue, lecture, apparence et options système. |

Dans les grilles **Outils, Infos et Diagnostic**, un premier appui sélectionne la tuile et affiche son détail ; un second appui sur la même tuile l’ouvre. L’icône de réglages rapides en haut à droite donne accès aux réglages Nyx.

Pour démarrer un système, ouvrir **Démarrer** et choisir une configuration déjà présente sur la SD. Les entrées affichées dépendent des fichiers de démarrage de l’installation existante.

Après une personnalisation, utiliser **Enregistrer et recharger** pour appliquer et conserver les choix. Les changements propres au logo de démarrage sont visibles au prochain démarrage de Hekate.

## Ajouter et choisir un fond d’écran

1. Copier les images dans le dossier **wallpapers** à la racine de la SD.
2. Utiliser des **BMP non compressés, en 24 ou 32 bits**, d’au plus **1920 × 1080 pixels**.
3. Choisir un nom simple, par exemple **MonFond.bmp**, sans accents ni sous-dossier.
4. Dans **Réglages Nyx → Thèmes et couleurs → Fond et transparence**, sélectionner le fond souhaité.
5. Ajuster l’opacité, puis choisir **Enregistrer et recharger**.

Le fond **Nova-Carbon-Cyan.bmp** est inclus. Les images sont recadrées et mises à l’échelle au chargement. Le sélecteur présente jusqu’à 32 fonds.

Les fenêtres et les icônes disposent de réglages d’opacité distincts :

- **0 % d’opacité** : fond transparent.
- **100 % d’opacité** : fond opaque.
- **25 % d’opacité** correspond à **75 % de transparence**.

Le texte et les symboles restent visibles au-dessus des fonds. Les animations de fond ne font pas partie de la v32 ; le reflet de sélection reste désactivable dans les réglages.

### Convertir une image PNG ou JPG

Sur ordinateur Windows, conserver ensemble les fichiers du dossier **outils-fonds** fourni dans l’archive, puis glisser une image PNG ou JPG sur **convertir-fond.cmd**. Copier le BMP obtenu dans le dossier wallpapers de la SD.

Ce convertisseur nécessite Python 3 et Pillow. Leur préparation est décrite plus bas.

## Choisir et ajouter une police

Trois polices compatibles sont fournies dans **fonts**, à la racine du paquet :

| Fichier | Présentation |
|---|---|
| Lecture.nyxf | Police régulière, dérivée de Noto Sans. |
| Lecture-renforcee.nyxf | Trait renforcé pour le contraste. |
| Lecture-fixe.nyxf | Caractères à largeur fixe. |

Dans **Réglages → Apparence et lecture**, choisir la police et la taille du texte, puis **Enregistrer et recharger**. Les tailles principales proposées vont de 20 à 36 pixels ; les petits libellés utilisent une taille adaptée. Les rapports techniques conservent une police à chasse fixe pour aligner leurs colonnes.

### Ajouter sa propre police

1. Sur l’ordinateur, extraire le dossier **outils-polices** complet. Conserver ensemble convertir-police.cmd et ses sous-dossiers **tools** et **source**.
2. Glisser le fichier **TTF ou OTF** sur **outils-polices/convertir-police.cmd**.
3. Récupérer le fichier **.nyxf** créé à côté de la police d’origine.
4. Copier ce fichier dans **fonts**, à la racine de la SD, avec un nom simple tel que **MaPolice.nyxf**.
5. Recharger Nyx pour actualiser la liste, sélectionner la police et enregistrer.

La console charge les fichiers **NYXF** ; un fichier TTF ou OTF doit donc être converti avant son ajout. Le convertisseur produit les tailles prévues et utilise Noto Sans comme secours pour les caractères manquants. Sa couverture correspond aux alphabets latins, au cyrillique et à la ponctuation nécessaires aux sept langues proposées ; cela ne constitue pas une police universelle pour tous les systèmes d’écriture.

Le sélecteur accepte jusqu’à 16 fichiers supplémentaires. Employer un nom de moins de 64 caractères, composé de lettres sans accents, chiffres, espaces, tirets, points ou traits de soulignement. Un fichier absent ou invalide entraîne l’utilisation de la police intégrée.

Utiliser des polices dont la licence permet la conversion et, en cas de partage, la redistribution. Les variantes Lecture fournies sont accompagnées de la licence SIL OFL de leur source.

### Préparer les convertisseurs sous Windows

Les deux convertisseurs, fonds d’écran et polices, nécessitent **Python 3** et **Pillow** sur l’ordinateur. Une fois Python disponible, installer Pillow dans un terminal avec :

```text
python -m pip install Pillow
```

Puis utiliser les programmes .cmd fournis par glisser-déposer. Aucun convertisseur ni Python n’est nécessaire sur la console. Les polices et le fond Carbon déjà fournis sont prêts à l’emploi.

## Personnaliser les icônes et la tuile Démarrer

Pour remplacer les cinq petits pictogrammes de l’accueil, copier des PNG avec transparence dans **icone**, avec ces noms :

| Nom du fichier | Tuile |
|---|---|
| launch.png | Démarrer |
| configs.png | Configurations |
| payloads.png | Payloads |
| emummc.png | emuMMC |
| diagnostic.png | Diagnostic |

Privilégier une image carrée avec des marges transparentes. Les proportions sont conservées. Les images doivent rester dans les limites de **1920 × 1080 pixels** et **8 Mio**. Recharger Nyx après leur modification ; une icône absente ou invalide laisse le pictogramme Nova affiché.

Pour l’image de la grande tuile Démarrer / Launch, copier une image distincte dans icone, puis la choisir dans **Réglages Nyx → Thèmes et couleurs → Tuile Launch**. **Aucune image** restaure le fond normal de cette tuile. Le fond d’écran général reste choisi séparément depuis wallpapers et utilise les BMP.

## Diagnostics et test mémoire

Dans Diagnostic, sélectionner une catégorie puis lancer le contrôle souhaité ou le test complet. Les résultats et le bilan par composant sont consultables et exportables depuis les écrans de résultats. Les rapports sont enregistrés dans **bootloader/diagnostics**.

Les contrôles interactifs permettent notamment de vérifier boutons/sticks, couverture du tactile et mires d’écran. Le test mémoire s’exécute dans un programme séparé avec retour à Hekate ; choisir son mode puis exporter les résultats au retour. Un matériel instable peut empêcher le retour normal.

Un verdict PASS ne concerne que les contrôles réellement exécutés. Une identification correcte d’une puce ne certifie pas toutes ses fonctions. Le bilan distingue résultats mesurés, contrôles non effectués et observations manuelles.

## Partitionnement expert

Le mode expert propose trois rangées : emuMMC, Linux et Android. Les tailles sont placées à droite des barres ; les boutons **−/+** affinent le réglage, avec répétition si l’appui est maintenu.

- Les repères **29 Go Full** et **58 Go Full** conservent les allocations complètes Hekate selon le modèle.
- Les tailles affichées sont entières ; les réserves et alignements restent comptés dans les calculs.
- Android affiche son allocation totale, système inclus.
- Le récapitulatif inférieur regroupe les allocations et leur état sur une ligne.

Le partitionnement modifie le support après les confirmations prévues par Hekate. Conserver une sauvegarde des données avant cette opération. Installer ou mettre à jour Nova ne lance aucun partitionnement.

![Partitionnement expert Nova v32, rendu du code sur PC](images/partitionnement-v32.png)

## TV et Joy-Con sans fil

### Sortie TV

Dans les réglages Nyx, ouvrir l’onglet **TV / Dock**, puis les réglages **USB-C TV / Dock**. Choisir l’affichage sur le téléviseur seul ou sur le téléviseur et la console, ainsi que l’option de détection automatique du dock.

Le branchement de référence est une console compatible directement insérée dans un dock officiel alimenté, avec HDMI relié au téléviseur. La **Switch Lite ne dispose pas de sortie TV**. La validation matérielle dépend du modèle et du branchement ; les notices des versions TV décrivent les essais conservés.

### Première utilisation Bluetooth

1. Utiliser des Joy-Con déjà appairés à cette console, puis les fixer sur leurs rails.
2. Ouvrir **Joy-Con sans fil** depuis les réglages TV / Dock et choisir **Lire les appairages**.
3. Après un import valide, Bluetooth arrêté, choisir **Sauvegarder les appairages**.
4. Détacher les Joy-Con, choisir **Activer Bluetooth** et appuyer sur un bouton pour les réveiller. Laisser les sticks au repos un instant avant de naviguer.

Aux démarrages suivants, si les deux rails sont vides et qu’un fichier d’appairage valide a été sauvegardé, Nova peut le recharger et démarrer le service automatiquement, sans ouvrir sa fenêtre. La présence d’un Joy-Con sur un rail empêche cet automatisme. Un arrêt manuel reste respecté pour ce démarrage. Certains outils et diagnostics réservent les périphériques et arrêtent le service : le relancer manuellement ensuite si nécessaire.

La v32 redemande les rapports d’un Joy-Con devenu silencieux et peut reconnecter ce seul pair. **La portée de 2–3 mètres n’est pas encore garantie et reste à valider sur console.**

### Signaler un problème

Après l’essai, choisir **Arrêter Bluetooth** et conserver immédiatement **bootloader/bluetooth/last-session.txt**, avant de relancer ou de relire les appairages. Indiquer la version, le modèle, la distance et la présence ou non d’un dock.

Transmettre uniquement le rapport texte. **Ne pas publier joycon-pairing.bin, joycon-pairing.bak, prod.keys, title.keys ou des dumps personnels.** Les sauvegardes d’appairage contiennent des clés privées ; elles ne sont pas incluses dans les archives du projet.

## Sources et limites

Cette notice décrit la v32. Les notices historiques et résultats de vérification restent dans [les documents de chaque version](releases/v33.1.md) et [les releases](https://github.com/Retrogendude/Hekate-nova-pro/releases). Les contrôles sur PC et les périphériques simulés ne remplacent pas une validation sur la console réelle.

## Nouveautés v33.1 : langues, icônes et démarrage

Huit langues : anglais, français, espagnol, italien, russe, allemand, portugais et chinois simplifié. Le chinois utilise sa ressource obligatoire bootloader/sys/Nova-Chinese-Simplified.nyxf ; la police personnelle est conservée et le choix redevient disponible en quittant cette langue. La taille reste réglable. Les longs rapports chinois restent à relire.

Le choix de police Par défaut emploie Lecture.nyxf pour les langues latines et la famille intégrée pour le russe. Le choix Hekate d’origine utilise la police intégrée sans installation supplémentaire. Placer les polices NYXF personnelles dans /fonts ; un fichier TTF/OTF ne peut pas être chargé directement.

À la première installation sans nyx.ini : français, Carbon Cyan, taille 30, opacité fenêtres/icônes à 75 %, couleurs Nova fournies. Le réglage d’horloge d’origine est conservé. Les fichiers de configuration existants ont priorité et ne sont pas remplacés par le pack.

La tuile Démarrer utilise deux images : /icone/launch.png pour la petite icône en haut à gauche et le fichier choisi par launch_image, par défaut /icone/Launcher.png, pour le grand fond remplaçable dans Nova. Les autres icônes et les fonds BMP se trouvent dans /icone et /wallpapers. Conserver les caractères de casse des noms fournis et une copie des images personnelles avant remplacement.

Réglages > Options de démarrage regroupe Auto Boot, délai, Auto NoGC et Auto HOS Power Off. Le sélecteur Auto Boot présente les entrées existantes par pages. Le lien Luminosité rejoint le curseur déjà présent. Enregistrer après modification.

## Consoles modifiées RAM 8 Go

Choisir le pack standard pour les consoles normales. Le pack 8GB est expérimental et exclusivement destiné aux consoles physiquement modifiées ; ne pas mélanger son payload et le dossier bootloader d’un autre pack. Atmosphère 1.11.0 minimum et configuration mémoire adaptée sont nécessaires. Lire [le guide RAM 8 Go](RAM-8GO-V33.1.md) avant utilisation : profils Erista/Mariko, réglage memmode, limites et état des essais.

Le diagnostic préserve le mode 8 Go au lancement et au retour. Il accède aux adresses hautes et rapporte séparément capacité, zone testable et zone vérifiée. Sur 8192 Mio, 8176 Mio sont testables ; 16 Mio restent protégés. Les contrôles PC ne certifient pas les puces de remplacement et ne remplacent pas une validation sur chaque modèle.


## v33.3 — Halo à deux couleurs

Dans Interface > Thèmes et couleurs > Couleurs, Halo remplace le choix Fond. Choisir Couleur 1, régler la palette, puis Couleur 2. L’aperçu affiche le dégradé immédiatement ; les deux choix sont conservés entre onglets. Enregistrer et recharger applique et conserve les couleurs. Fermer sans sauvegarder abandonne les modifications. Les anciennes configurations gardent le bleu/violet par défaut et leur fond existant. Les corrections des contours de la v33.2 sont incluses.


## v34 — assistant et installateur Windows

L’assistant sur l’accueil prépare le partitionnement et, depuis alpha2, enchaîne la copie/relecture emuMMC après réussite. Depuis alpha3, 16 Go minimum ou 32 Go recommandé pour Linux et Android sont des choix explicites ; il n’y a pas de réduction silencieuse. L’accord autorise la suite et ne certifie pas une sauvegarde. Le partitionnement efface les données non sauvegardées. Linux/Android restent des partitions réservées, leur installation n’est pas automatisée. L’alpha4 corrige le faux échec de configuration emuMMC.

L’installateur Windows x64 propose la lettre de la SD et copie le pack, sans partitionner ni injecter de payload. Réglages, appairages et personnalisations existants sont conservés ; les fichiers remplacés sont archivés sur le PC à partir de l’installateur 1.9. Utiliser Standard pour une console normale. Le payload du même pack est fourni à la racine et dans bootloader/payloads.

## v34 alpha5–alpha7 — TV pendant les opérations longues

Le service TV est entretenu pendant les maintenances de copie/partitionnement et les attentes des boutons ; les rapports sont différés pour éviter les accès SD concurrents. Les replis HBR/RBR sont bornés. En alpha7, des captures CRC nouvelles, une source active, des compteurs valides sans erreur et des voies stables peuvent confirmer le flux lorsque SINK_STATUS reste nul. Le signal de TV branchée seul n’entraîne plus de commande Exit DP. Ces changements sont testés sur PC ; la stabilité alpha7 sur dock reste à confirmer.

Tester d’abord une image permanente au démarrage et après retrait/remise sur dock officiel. En cas de coupure, conserver les derniers bootloader/tv-test/run-*.txt et last-run.txt avec la version et le branchement. Consulter [l’historique](RELEASES-V33-V34.md) pour les différences de chaque alpha.


## v34.0 / v34.0.1 — affichage TV et démarrage déjà docké

La v34.1 inclut ces deux correctifs. La TV lit directement l’image de l’interface pendant les opérations longues. La détection passive identifie le mode de lecture du contrôleur USB-C avant l’auto-démarrage ; après une série d’échecs, elle réessaie sans imposer de retrait, avec pauses de 10/30/60 secondes. Stop TV et VOL− gardent la priorité.

Pour activer l’automatisme : **Réglages Nyx → TV / Dock → Détection automatique du dock**, puis sauvegarder. Cette préférence existante n’est pas forcée par la mise à jour. Tester plusieurs allumages en restant dans le dock officiel alimenté et relié en HDMI. En cas de problème, conserver les rapports de cette version. Les essais PC sont documentés dans la release ; la validation physique des corrections TV reste à effectuer.
