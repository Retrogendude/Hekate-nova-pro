#include "install.h"
#include <stdio.h>
#include <wchar.h>
#include <string.h>
#include <stdlib.h>
static unsigned checks;static InstallContext *last;
#define C(x) do{++checks;if(!(x)){fprintf(stderr,"FAIL line %d: %s\n",__LINE__,#x);if(last)fprintf(stderr,"DETAIL: %ls\n",last->error);return 1;}}while(0)
static void WriteFixture(const wchar_t*root,const wchar_t*name,const char*text){
    wchar_t p[MAX_PATH];if(!SafePath(root,name,TRUE,p))abort();HANDLE f=CreateFileW(p,GENERIC_WRITE,0,NULL,CREATE_ALWAYS,FILE_ATTRIBUTE_NORMAL,NULL);if(f==INVALID_HANDLE_VALUE)abort();DWORD n;WriteFile(f,text,(DWORD)strlen(text),&n,NULL);CloseHandle(f);
}
static BOOL Equals(const wchar_t*root,const wchar_t*name,const char*text){
    wchar_t p[MAX_PATH];if(!SafePath(root,name,FALSE,p))return FALSE;HANDLE f=CreateFileW(p,GENERIC_READ,FILE_SHARE_READ,NULL,OPEN_EXISTING,0,NULL);if(f==INVALID_HANDLE_VALUE)return FALSE;char buf[2048];DWORD n=0;BOOL ok=ReadFile(f,buf,2047,&n,NULL);buf[n]=0;CloseHandle(f);return ok&&!strcmp(buf,text);
}
static BOOL Missing(const wchar_t*root,const wchar_t*name){wchar_t p[MAX_PATH];return SafePath(root,name,FALSE,p)&&GetFileAttributesW(p)==INVALID_FILE_ATTRIBUTES;}
static BOOL Has(const wchar_t*root,const wchar_t*name,const char*fragment){
    wchar_t p[MAX_PATH];if(!SafePath(root,name,FALSE,p))return FALSE;
    HANDLE f=CreateFileW(p,GENERIC_READ,FILE_SHARE_READ,NULL,OPEN_EXISTING,0,NULL);if(f==INVALID_HANDLE_VALUE)return FALSE;
    char b[65536];DWORD n=0;BOOL ok=ReadFile(f,b,sizeof b-1,&n,NULL);b[n]=0;CloseHandle(f);return ok&&strstr(b,fragment)!=NULL;
}
static void Context(InstallContext*c,const wchar_t*base,const wchar_t*name,int variant){memset(c,0,sizeof*c);last=c;swprintf(c->root,MAX_PATH,L"%ls\\%ls",base,name);CreateDirectoryW(c->root,NULL);swprintf(c->backupBase,MAX_PATH,L"%ls\\pc",base);c->fixture=TRUE;c->variant=variant;}
static const PackageFile*Canonical(int variant){int count;const PackageFile*f=PackageFiles(variant,&count);for(int i=0;i<count;i++)if(!wcscmp(f[i].name,L"payload.bin"))return &f[i];return NULL;}
static BOOL CurrentPayload(const wchar_t*root,int variant){wchar_t path[MAX_PATH];const PackageFile*f=Canonical(variant);return f&&SafePath(root,L"payload.bin",FALSE,path)&&HashFileMatches(path,f->sha256);}
static void RacePayload(int pos,int max,const wchar_t*text,BOOL committing,void*user){
    (void)text;InstallContext*c=user;
    if(committing&&pos==max/2){WriteFixture(c->root,L"hekate_nova_pro_6.5.5_v1.bin","EXTERNALLY CHANGED PAYLOAD");c->progress=NULL;}
}
static void LatePayload(int pos,int max,const wchar_t*text,BOOL committing,void*user){
    (void)text;InstallContext*c=user;
    if(committing&&pos==max-1){WriteFixture(c->root,L"hekate_nova_pro_6.5.5_v99.bin","LATE PAYLOAD");c->progress=NULL;}
}
static unsigned FileCount(const wchar_t*folder){
    wchar_t mask[MAX_PATH],path[MAX_PATH];swprintf(mask,MAX_PATH,L"%ls\\*",folder);WIN32_FIND_DATAW data;HANDLE find=FindFirstFileW(mask,&data);unsigned count=0;if(find==INVALID_HANDLE_VALUE)return 0;
    do{if(!wcscmp(data.cFileName,L".")||!wcscmp(data.cFileName,L".."))continue;if(data.dwFileAttributes&FILE_ATTRIBUTE_REPARSE_POINT)abort();swprintf(path,MAX_PATH,L"%ls\\%ls",folder,data.cFileName);count+=data.dwFileAttributes&FILE_ATTRIBUTE_DIRECTORY?FileCount(path):1;}while(FindNextFileW(find,&data));FindClose(find);return count;
}
static BOOL NoDir(const wchar_t*root,const wchar_t*name){wchar_t probe[MAX_PATH],path[MAX_PATH];swprintf(probe,MAX_PATH,L"%ls/.probe",name);if(!SafePath(root,probe,FALSE,path))return FALSE;*wcsrchr(path,L'\\')=0;return GetFileAttributesW(path)==INVALID_FILE_ATTRIBUTES;}
int wmain(int argc,wchar_t**argv){
    C(argc==2);wchar_t absolute[MAX_PATH];C(GetFullPathNameW(argv[1],MAX_PATH,absolute,NULL)>0);C(GetFileAttributesW(absolute)!=INVALID_FILE_ATTRIBUTES);
    C(ValidRelative(L"bootloader/sys/nyx.bin"));C(!ValidRelative(L"../outside"));C(!ValidRelative(L"foo/../bar"));C(!ValidRelative(L"C:/Windows/a"));C(!ValidRelative(L"/outside"));C(!ValidRelative(L"\\\\server\\a"));C(!ValidRelative(L"foo//bar"));C(!ValidRelative(L"foo/bar."));C(!ValidRelative(L"foo/a:b"));
    InstallContext c={0};wcscpy(c.root,L"C:\\");C(!ValidateDrive(&c));wcscpy(c.root,L"C:\\Windows\\");C(!ValidateDrive(&c));
    Context(&c,absolute,L"standard",0);
    WriteFixture(c.root,L"bootloader/nyx.ini","USER SETTINGS");WriteFixture(c.root,L"bootloader/hekate_ipl.ini","USER BOOT");WriteFixture(c.root,L"bootloader/bluetooth/pairing.bin","USER PAIRING");
    WriteFixture(c.root,L"emuMMC/emummc.ini","USER EMUMMC");WriteFixture(c.root,L"Nintendo/save.dat","USER SAVE");WriteFixture(c.root,L"fonts/Lecture.nyxf","USER FONT");WriteFixture(c.root,L"wallpapers/Nova-Carbon-Cyan.bmp","USER WALL");WriteFixture(c.root,L"icone/Launcher.png","USER ICON");WriteFixture(c.root,L"bootloader/sys/nyx.bin","OLD NYX");
    WriteFixture(c.root,L"bootloader/payloads/User-Tool.bin","PERSONAL PAYLOAD");
    C(InstallPackage(&c));C(c.copied>20&&c.preserved==3);
    C(Equals(c.root,L"bootloader/payloads/User-Tool.bin","PERSONAL PAYLOAD"));
    C(Has(c.backup,L"installation.txt","payload.bin"));
    C(Equals(c.root,L"bootloader/nyx.ini","USER SETTINGS"));C(Equals(c.root,L"bootloader/hekate_ipl.ini","USER BOOT"));C(Equals(c.root,L"bootloader/bluetooth/pairing.bin","USER PAIRING"));C(Equals(c.root,L"emuMMC/emummc.ini","USER EMUMMC"));C(Equals(c.root,L"Nintendo/save.dat","USER SAVE"));
    C(Equals(c.root,L"fonts/Lecture.nyxf","USER FONT"));C(Equals(c.root,L"wallpapers/Nova-Carbon-Cyan.bmp","USER WALL"));C(Equals(c.root,L"icone/Launcher.png","USER ICON"));C(Equals(c.backup,L"bootloader/sys/nyx.bin","OLD NYX"));
    int count;const PackageFile*files=PackageFiles(0,&count);for(int i=0;i<count;++i){if(!wcscmp(files[i].name,L"fonts/Lecture.nyxf")||!wcscmp(files[i].name,L"wallpapers/Nova-Carbon-Cyan.bmp")||!wcscmp(files[i].name,L"icone/Launcher.png"))continue;wchar_t p[MAX_PATH];C(SafePath(c.root,files[i].name,FALSE,p)&&HashFileMatches(p,files[i].sha256));}
    C(count==34);C(CurrentPayload(c.root,0));
    C(InstallPackage(&c));C(c.copied==0&&c.preserved==8);C(Equals(c.root,L"bootloader/nyx.ini","USER SETTINGS"));
    Context(&c,absolute,L"eight",1);C(InstallPackage(&c));files=PackageFiles(1,&count);for(int i=0;i<count;++i){wchar_t p[MAX_PATH];C(SafePath(c.root,files[i].name,FALSE,p)&&HashFileMatches(p,files[i].sha256));}
    Context(&c,absolute,L"rollback",0);WriteFixture(c.root,L"bootloader/sys/nyx.bin","OLD NYX");WriteFixture(c.root,L"bootloader/nyx.ini","USER SETTINGS");files=PackageFiles(0,&count);int index=0;while(index<count&&wcscmp(files[index].name,L"bootloader/sys/nyx.bin"))++index;C(index<count);c.failCommit=index+2;
    C(!InstallPackage(&c));C(!c.rollbackIncomplete);C(Equals(c.root,L"bootloader/sys/nyx.bin","OLD NYX"));C(Equals(c.root,L"bootloader/nyx.ini","USER SETTINGS"));C(Missing(c.root,L"BUILD-INFO.json"));C(Missing(c.root,L"bootloader/update.bin"));
    Context(&c,absolute,L"missing-after-copy",0);WriteFixture(c.root,L"bootloader/sys/nyx.bin","OLD NYX");c.failFinalVerify=index+1;
    C(!InstallPackage(&c));C(!c.rollbackIncomplete);C(wcsstr(c.error,L"manque")!=NULL);C(Equals(c.root,L"bootloader/sys/nyx.bin","OLD NYX"));C(Missing(c.root,L"BUILD-INFO.json"));
    Context(&c,absolute,L"stage-failure",0);WriteFixture(c.root,L"bootloader/sys/nyx.bin","OLD NYX");c.failStage=2;C(!InstallPackage(&c));C(Equals(c.root,L"bootloader/sys/nyx.bin","OLD NYX"));C(Missing(c.root,L"BUILD-INFO.json"));
    Context(&c,absolute,L"cancel",0);WriteFixture(c.root,L"bootloader/sys/nyx.bin","OLD NYX");c.cancel=CreateEventW(NULL,TRUE,TRUE,NULL);C(!InstallPackage(&c));C(Equals(c.root,L"bootloader/sys/nyx.bin","OLD NYX"));C(Missing(c.root,L"BUILD-INFO.json"));CloseHandle(c.cancel);
    Context(&c,absolute,L"links",0);C(!InstallPackage(&c));C(Missing(c.root,L"BUILD-INFO.json"));
    wchar_t sentinel[MAX_PATH];swprintf(sentinel,MAX_PATH,L"%ls\\sentinel",absolute);C(Equals(sentinel,L"keep.txt","EXTERNAL SENTINEL"));
    Context(&c,absolute,L"cleanup",0);
    WriteFixture(c.root,L"payload.bin","OLD ROOT PAYLOAD");
    WriteFixture(c.root,L"hekate_nova_pro_6.5.5_v33_1.bin","OLD NOVA ROOT");
    WriteFixture(c.root,L"Hekate-Nova-Pro-v33.3.bin","OLD MIXED CASE");
    WriteFixture(c.root,L"bootloader/payloads/hekate_nova_6.5.4_v12.bin","OLD NOVA ALIAS");
    WriteFixture(c.root,L"bootloader/payloads/hekate_nova_pro_6.5.5_v34_1_8GB_EXPERIMENTAL.bin","OLD OTHER VARIANT");
    WriteFixture(c.root,L"hekate_nova_pro_6.5.5_v34_1.bin","OLD CURRENT FILENAME");
    WriteFixture(c.root,L"bootloader/payloads/fusee.bin","OTHER TOOL");WriteFixture(c.root,L"hekate_ctcaer_6.5.5.bin","OFFICIAL HEKATE");
    WriteFixture(c.root,L"hekate_novak_v33.bin","UNRELATED NAME");WriteFixture(c.root,L"hekate_nova_pro_notes.bin","UNVERSIONED TOOL");
    WriteFixture(c.root,L"assets/hekate_nova_pro_v1.bin","OUTSIDE ACTIVE PAYLOAD FOLDERS");
    C(InstallPackage(&c));C(c.retired==5);C(CurrentPayload(c.root,0));
    C(Missing(c.root,L"hekate_nova_pro_6.5.5_v33_1.bin"));C(Missing(c.root,L"Hekate-Nova-Pro-v33.3.bin"));
    C(Missing(c.root,L"bootloader/payloads/hekate_nova_6.5.4_v12.bin"));C(Missing(c.root,L"bootloader/payloads/hekate_nova_pro_6.5.5_v34_1_8GB_EXPERIMENTAL.bin"));
    C(Equals(c.backup,L"payload.bin","OLD ROOT PAYLOAD"));C(Equals(c.backup,L"retired-sd/hekate_nova_pro_6.5.5_v34_1.bin","OLD CURRENT FILENAME"));
    C(Equals(c.backup,L"retired-sd/hekate_nova_pro_6.5.5_v33_1.bin","OLD NOVA ROOT"));
    C(Equals(c.backup,L"retired-sd/Hekate-Nova-Pro-v33.3.bin","OLD MIXED CASE"));
    C(Equals(c.backup,L"retired-sd/bootloader/payloads/hekate_nova_6.5.4_v12.bin","OLD NOVA ALIAS"));
    C(Has(c.backup,L"installation.txt","RETIRE  hekate_nova_pro_6.5.5_v33_1.bin"));
    C(Equals(c.root,L"bootloader/payloads/fusee.bin","OTHER TOOL"));C(Equals(c.root,L"hekate_ctcaer_6.5.5.bin","OFFICIAL HEKATE"));
    C(Equals(c.root,L"hekate_novak_v33.bin","UNRELATED NAME"));C(Equals(c.root,L"hekate_nova_pro_notes.bin","UNVERSIONED TOOL"));
    C(Equals(c.root,L"assets/hekate_nova_pro_v1.bin","OUTSIDE ACTIVE PAYLOAD FOLDERS"));
    C(InstallPackage(&c));C(c.copied==0&&c.retired==0);C(CurrentPayload(c.root,0));

    Context(&c,absolute,L"cleanup-eight",1);WriteFixture(c.root,L"payload.bin","OLD STANDARD");WriteFixture(c.root,L"hekate_nova_pro_6.5.5_v34_1.bin","OLD STANDARD NAMED");
    C(InstallPackage(&c));C(c.retired==1);C(CurrentPayload(c.root,1));C(Missing(c.root,L"hekate_nova_pro_6.5.5_v34_1.bin"));
    C(Equals(c.backup,L"payload.bin","OLD STANDARD"));C(Equals(c.backup,L"retired-sd/hekate_nova_pro_6.5.5_v34_1.bin","OLD STANDARD NAMED"));

    for(int fail=1;fail<=3;fail++){
        wchar_t fixture[64];swprintf(fixture,64,L"cleanup-fail-%d",fail);Context(&c,absolute,fixture,0);
        WriteFixture(c.root,L"payload.bin","OLD BOOT");WriteFixture(c.root,L"hekate_nova_pro_v1.bin","FIRST OLD");WriteFixture(c.root,L"bootloader/payloads/hekate_nova_pro_v2.bin","SECOND OLD");c.failCommit=fail;
        C(!InstallPackage(&c));C(!c.rollbackIncomplete&&c.retired==0);C(Equals(c.root,L"payload.bin","OLD BOOT"));
        C(Equals(c.root,L"hekate_nova_pro_v1.bin","FIRST OLD"));C(Equals(c.root,L"bootloader/payloads/hekate_nova_pro_v2.bin","SECOND OLD"));
        C(Missing(c.root,L"bootloader/update.bin"));
    }
    Context(&c,absolute,L"cleanup-final-failure",0);WriteFixture(c.root,L"payload.bin","OLD BOOT");WriteFixture(c.root,L"hekate_nova_pro_v1.bin","OLD NOVA");c.failFinalVerify=index+1;
    C(!InstallPackage(&c));C(!c.rollbackIncomplete&&c.retired==0);C(Equals(c.root,L"payload.bin","OLD BOOT"));C(Equals(c.root,L"hekate_nova_pro_v1.bin","OLD NOVA"));
    Context(&c,absolute,L"cleanup-stage-failure",0);WriteFixture(c.root,L"payload.bin","OLD BOOT");WriteFixture(c.root,L"hekate_nova_pro_v1.bin","OLD NOVA");c.failStage=2;
    C(!InstallPackage(&c));C(c.retired==0);C(Equals(c.root,L"payload.bin","OLD BOOT"));C(Equals(c.root,L"hekate_nova_pro_v1.bin","OLD NOVA"));
    Context(&c,absolute,L"cleanup-cancel",0);WriteFixture(c.root,L"payload.bin","OLD BOOT");WriteFixture(c.root,L"hekate_nova_pro_v1.bin","OLD NOVA");c.cancel=CreateEventW(NULL,TRUE,TRUE,NULL);
    C(!InstallPackage(&c));C(c.retired==0);C(Equals(c.root,L"payload.bin","OLD BOOT"));C(Equals(c.root,L"hekate_nova_pro_v1.bin","OLD NOVA"));CloseHandle(c.cancel);
    Context(&c,absolute,L"cleanup-readonly",0);WriteFixture(c.root,L"hekate_nova_pro_v1.bin","READONLY NOVA");wchar_t readonly[MAX_PATH];C(SafePath(c.root,L"hekate_nova_pro_v1.bin",FALSE,readonly));C(SetFileAttributesW(readonly,FILE_ATTRIBUTE_READONLY));
    C(InstallPackage(&c));C(c.retired==1&&Missing(c.root,L"hekate_nova_pro_v1.bin"));C(Equals(c.backup,L"retired-sd/hekate_nova_pro_v1.bin","READONLY NOVA"));
    Context(&c,absolute,L"cleanup-locked",0);WriteFixture(c.root,L"payload.bin","OLD BOOT");WriteFixture(c.root,L"hekate_nova_pro_v1.bin","LOCKED NOVA");wchar_t locked[MAX_PATH];C(SafePath(c.root,L"hekate_nova_pro_v1.bin",FALSE,locked));HANDLE lock=CreateFileW(locked,GENERIC_READ,FILE_SHARE_READ,NULL,OPEN_EXISTING,0,NULL);C(lock!=INVALID_HANDLE_VALUE);
    C(!InstallPackage(&c));CloseHandle(lock);C(!c.rollbackIncomplete&&c.retired==0);C(Equals(c.root,L"payload.bin","OLD BOOT"));C(Equals(c.root,L"hekate_nova_pro_v1.bin","LOCKED NOVA"));
    Context(&c,absolute,L"cleanup-race",0);WriteFixture(c.root,L"payload.bin","OLD BOOT");WriteFixture(c.root,L"hekate_nova_pro_6.5.5_v1.bin","ORIGINAL");c.progress=RacePayload;c.user=&c;
    C(!InstallPackage(&c));C(c.retired==0&&!c.rollbackIncomplete);C(Equals(c.root,L"hekate_nova_pro_6.5.5_v1.bin","EXTERNALLY CHANGED PAYLOAD"));C(Equals(c.root,L"payload.bin","OLD BOOT"));
    Context(&c,absolute,L"cleanup-late-file",0);WriteFixture(c.root,L"payload.bin","OLD BOOT");c.progress=LatePayload;c.user=&c;
    C(!InstallPackage(&c));C(!c.rollbackIncomplete);C(Equals(c.root,L"hekate_nova_pro_6.5.5_v99.bin","LATE PAYLOAD"));C(Equals(c.root,L"payload.bin","OLD BOOT"));
    Context(&c,absolute,L"minimal-fresh",0);wchar_t emptyDir[MAX_PATH];swprintf(emptyDir,MAX_PATH,L"%ls\\nova-backups",c.root);CreateDirectoryW(emptyDir,NULL);swprintf(emptyDir,MAX_PATH,L"%ls\\nova-backups\\empty",c.root);CreateDirectoryW(emptyDir,NULL);swprintf(emptyDir,MAX_PATH,L"%ls\\documentation",c.root);CreateDirectoryW(emptyDir,NULL);swprintf(emptyDir,MAX_PATH,L"%ls\\outils-fonds",c.root);CreateDirectoryW(emptyDir,NULL);C(InstallPackage(&c));C(FileCount(c.root)==34);C(CurrentPayload(c.root,0));
    C(Missing(c.root,L"LICENSE"));C(Missing(c.root,L"LIRE-MOI.txt"));C(Missing(c.root,L"BUILD-INFO.json"));C(Missing(c.root,L"BUNDLE-MANIFEST.json"));
    C(NoDir(c.root,L"documentation"));C(NoDir(c.root,L"verification"));C(NoDir(c.root,L"outils-fonds"));C(NoDir(c.root,L"outils-polices"));C(NoDir(c.root,L"sources"));C(NoDir(c.root,L"nova-backups"));
    C(wcsncmp(c.root,c.backup,wcslen(c.root))!=0);C(Has(c.backup,L"installation.txt","Installer 1.9"));
    HRSRC notice=FindResourceW(NULL,MAKEINTRESOURCEW(201),RT_RCDATA);C(notice!=NULL);DWORD bytes=SizeofResource(NULL,notice);C(bytes>20000);char*licences=calloc(bytes+1,1);C(licences!=NULL);memcpy(licences,LockResource(LoadResource(NULL,notice)),bytes);C(strstr(licences,"GNU GENERAL PUBLIC LICENSE")!=NULL);C(strstr(licences,"BlueKitchen")!=NULL);C(strstr(licences,"LodePNG")!=NULL);free(licences);
    Context(&c,absolute,L"legacy-migration",0);C(InstallPackage(&c));C(c.retired>100);C(CurrentPayload(c.root,0));
    C(NoDir(c.root,L"nova-backups"));C(NoDir(c.root,L"outils-fonds"));C(NoDir(c.root,L"outils-polices"));C(NoDir(c.root,L"verification"));C(NoDir(c.root,L"licenses"));C(NoDir(c.root,L"sources"));
    C(Missing(c.root,L"BUILD-INFO.json"));C(Missing(c.root,L"BUNDLE-MANIFEST.json"));C(Missing(c.root,L"LICENSE"));C(Missing(c.root,L"LIRE-MOI.txt"));
    C(Missing(c.root,L"bootloader/tv-test/last-run.txt"));C(Missing(c.root,L"bootloader/tv-test/run-001.txt"));C(Missing(c.root,L"bootloader/diagnostics/hwtest_0000ABCD.txt"));C(Missing(c.root,L"bootloader/bluetooth/last-session.txt"));
    C(Equals(c.root,L"bootloader/bluetooth/joycon-pairing.bin","PAIRING PRIVATE STUB"));C(Equals(c.root,L"bootloader/nyx.ini","USER CONFIG"));C(Equals(c.root,L"documentation/Mes-notes.txt","PERSONAL NOTES"));C(Equals(c.root,L"documentation/TV-SOURCES.md","PERSONAL MODIFIED DOCUMENT"));
    C(Equals(c.backup,L"retired-sd/nova-backups/old/installation.txt","OLD INSTALLER REPORT"));C(Equals(c.backup,L"retired-sd/nova-backups/old/obsolete-payloads/old.bin","OLD ARCHIVE"));C(Equals(c.backup,L"retired-sd/bootloader/tv-test/last-run.txt","TV LOG"));
    C(InstallPackage(&c));C(c.copied==0&&c.retired==0);C(NoDir(c.root,L"nova-backups"));
    Context(&c,absolute,L"pc-backup-failure",0);WriteFixture(c.root,L"hekate_nova_pro_v1.bin","OLD ONE");WriteFixture(c.root,L"hekate_nova_pro_v2.bin","OLD TWO");WriteFixture(c.root,L"payload.bin","OLD BOOT");c.failPcCopy=2;
    C(!InstallPackage(&c));C(!c.rollbackIncomplete);C(Equals(c.root,L"hekate_nova_pro_v1.bin","OLD ONE"));C(Equals(c.root,L"hekate_nova_pro_v2.bin","OLD TWO"));C(Equals(c.root,L"payload.bin","OLD BOOT"));
    Context(&c,absolute,L"refuse-sd-backup",0);wcscpy(c.backupBase,c.root);WriteFixture(c.root,L"payload.bin","OLD BOOT");C(!InstallPackage(&c));C(Equals(c.root,L"payload.bin","OLD BOOT"));
    printf("PASS: %u native assertions; 34-file essential SD, old full-pack migration, PC backup and verified retirement/rollback, no SD manifests/logs/tools, embedded licences, preserved settings/pairing/assets/unrelated files, standard/8GB binaries and failure/cancel/path guards. No physical SD written.\n",checks);return 0;
}
