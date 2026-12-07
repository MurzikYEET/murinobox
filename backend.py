import argparse
import os
import zipfile
import json
import colorama
import platform
import subprocess
import shutil

print_pass = lambda txt:print(colorama.Fore.BLACK,colorama.Back.GREEN," "+txt+" ",colorama.Style.RESET_ALL)
print_err = lambda txt:print(colorama.Fore.WHITE,colorama.Back.RED," "+txt+" ",colorama.Style.RESET_ALL)
apppath = lambda package:os.path.join("/usr/bin/murino",package)
rootfspath = lambda package:os.path.join(rootrunner_home(),".murinobox","pkgs",package,"rootfs")
datafspath = lambda package:os.path.join(rootrunner_home(),".murinobox","pkgs",package,"datafs")
sandboxpath = lambda package:os.path.join(rootrunner_home(),".murinobox","pkgs",package)
#mounts = ["proc","dev","sys","tmp","lib","lib64","appdata","elfroot"]

#Methods
def rootrunner_home():
    sudo_user = os.environ.get("SUDO_USER")
    if sudo_user:
        return os.path.expanduser(f"~{sudo_user}")
    return os.environ.get("HOME", "/")
def whorunsudo():
    sudo_user = os.environ.get("SUDO_USER")
    if sudo_user:
        return sudo_user
    try:
        result = subprocess.run(["whoami"], capture_output=True, text=True, check=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError:
        return "root"

def init_argparser(parser:argparse.ArgumentParser):
    cmds = parser.add_subparsers(title="Commands",dest="cmds")

    inst = cmds.add_parser("inst",help="Installing new package. Run only via sudo")
    inst.add_argument("pkgpath",help="Path to package file")
    inst.add_argument("-f","--force",default=False,help="Install without questions")

    cmds.add_parser("ls",help="Shows all packages")

    runc = cmds.add_parser("run",help="Running package")
    runc.add_argument("pkg",help="Target package to run")
    runc.add_argument("-a","--args",default="",help="Arguments for programm")

    rm = cmds.add_parser("rm",help="Removing package")
    rm.add_argument("pkg",help="Target package to full removing")

    rst = cmds.add_parser("rst",help="Removing package's datafs and rootfs")
    rst.add_argument("pkg",help="Target package to removing data")

    cat = cmds.add_parser("cat",help="Show info about package")
    cat.add_argument("pkg",help="Target package to inspect")

#Commands
def install(path,ask_when_forbidden_mount=True):
    with zipfile.ZipFile(path,"r") as pkg:
        print("Opened zip stream for .fog file : ",path)
        try:
            #Open pkg
            pkg.extract("murino_meta.json","/tmp");print("Meta extracted")
            with open("/tmp/murino_meta.json","r",encoding="utf-8") as f:
                print("Opened file stream")
                parsed = json.load(f)
                pkgname = parsed["package"]
                print("Defined package name : ",pkgname)

            #Creating folders

            #Need
            os.makedirs(apppath(pkgname));print("Created package folder : ",apppath(pkgname))
            os.makedirs(rootfspath(pkgname));print("Created RootFS folder : ",rootfspath(pkgname))
            os.makedirs(datafspath(pkgname));print("Created DataFS folder : ",datafspath(pkgname))
            for i in ["appdata","elfroot"]:
                os.makedirs(os.path.join(rootfspath(pkgname),i))
                print("Created folder : ",os.path.join(rootfspath(pkgname),i))

            #Not need
            for bind in parsed["binds"]:
                if (bind["host"].startswith("/home") or bind["host"].startswith("/root")) and ask_when_forbidden_mount:
                    if input("Package can read /home/* or /root, continue? y/N : ").lower() != "y":
                        raise Exception("Aborted by user")
                guest_path = str(bind["guest"]).lstrip("/")
                full_path = os.path.join(rootfspath(pkgname), guest_path)
                os.makedirs(full_path, exist_ok=True)
                print("Created custom folder : ", full_path)

            #Unpack
            try:
                pkg.extractall(apppath(pkgname));print(".fog file extracted")
                subprocess.run(["chmod", "-R", "+x", apppath(pkgname)], check=True);print("Made +x for all extracted files")
                subprocess.run(["chown", "-R", f"{whorunsudo()}:{whorunsudo()}", apppath(pkgname)], check=True);print("Made you as owner for all extracted files")
                subprocess.run(["chown", "-R", f"{whorunsudo()}:{whorunsudo()}", sandboxpath(pkgname)], check=True);print("Made you as owner for sandbox")
            except Exception:
                raise PermissionError("Cannot use chmod or chown for package") 

            print_pass("ЕСТЬ БЛЯЯЯ")
            print_pass("SUCCESFULLY")
        except PermissionError:
            print_err("Иди нахуй долбаеб")
            raise PermissionError("murinobox cant install packages without root permissions")
        finally:
            os.remove("/tmp/murino_meta.json")
        
def list():
    out = colorama.Back.GREEN+colorama.Fore.BLACK+" Packages : "+colorama.Style.RESET_ALL+"\n"
    rawout = ""
    for i in os.scandir("/usr/bin/murino"):
        if i.is_dir():
            out += i.name+"\n"
            rawout += i.name+"\n"
    print(out)
    return 

def run(package,args=""):
    with open(os.path.join(apppath(package), "murino_meta.json"), "r", encoding="utf-8") as f:
        meta = json.load(f)
        
    arch = platform.machine()
    #try:binpath = os.path.join(apppath(package), meta["exec"] + "_" + arch)
    #except:
    binpath = os.path.join(apppath(package),meta["package"])
        
    rfp = rootfspath(package)
    dfp = datafspath(package)

    #Creating folders in virtual root
    #for i in mounts:
    #    if i != "appdata" and i != "elfroot":
    #        if not os.path.exists(os.path.join(rfp, i)):os.makedirs(os.path.join(rfp, i), exist_ok=True)
    if not os.path.exists(os.path.join(rfp, "appdata")):os.makedirs(os.path.join(rfp, "appdata"), exist_ok=True)
    if not os.path.exists(os.path.join(rfp, "elfroot")):os.makedirs(os.path.join(rfp, "elfroot"), exist_ok=True)

    mnt_targets = []

    #Add custom mounts from murino_meta.json
    for bind in meta["binds"]:
        host_path = bind["host"]
        guest_path = os.path.join(rfp, bind["guest"].lstrip("/"))
        if not os.path.exists(guest_path):os.makedirs(guest_path, exist_ok=True)
        mnt_targets.append(f" -b {host_path}:{bind['guest']}")

    #Add mounts
    mnt_targets.append(f"-b {dfp}:/appdata")
    mnt_targets.append(f"-b {apppath(package)}:/elfroot")

    #Mk script
    script = f"\nproot -r {rfp} -i {os.getuid()}:{os.getgid()}{' '.join(mnt_targets)} -w / /elfroot/{meta['package']} {args}"

    cmd = [
        "unshare", "--mount", "--user", "--map-root-user",
        "bash", "-c", script
    ]

    #print("Init script:\n",script,"\n//END")
    print(f"Starting : {package}...")
    try:
        subprocess.run(cmd)
    except Exception as e:
        print_err(f"ST4RTUP ERR0R : {e}")

def remove(package,ask=False):
    if input("Remove package? y/N : ").lower() != "y":raise Exception("Aborted by user")
    print("Шакалим качество и убиваем пакет...")
    paths_to_remove = [
        sandboxpath(package),
        apppath(package)
    ]
    for curpath in paths_to_remove:
        if os.path.exists(curpath):
            def on_rm_error(func, path, exc_info):
                os.chmod(path,0o777)
                func(path)
            try:
                shutil.rmtree(curpath, onerror=on_rm_error)
            except Exception as e:
                print(f"ERR0R {curpath}: {e}")
                return

    print_pass("Пакет распался на органы ^_^. Удаленно")
    print_pass("Package removed")

def removedata(package,ask=False):
    if input("Remove data? y/N : ").lower() != "y":print("Aborted");return
    print("Шакалим качество и убиваем данные пакета...")

    #Destroy
    target = sandboxpath(package)
    if os.path.exists(target):
        def on_rm_error(func, path, exc_info):
            os.chmod(path, os.stat.S_IWRITE)
            func(path)
        try:
            shutil.rmtree(target, onerror=on_rm_error)
        except Exception as e:
            print(f"ERR0R {target}: {e}")
            return
    #And recreate
    pkgname = package
    with open(os.path.join(apppath(pkgname),"murino_meta.json"),"r",encoding="utf-8") as file:
        parsed = json.load(file)
    os.makedirs(apppath(pkgname));print("Created package folder : ",apppath(pkgname))
    os.makedirs(rootfspath(pkgname));print("Created RootFS folder : ",rootfspath(pkgname))
    os.makedirs(datafspath(pkgname));print("Created DataFS folder : ",datafspath(pkgname))
    for i in ["appdata","elfroot"]:os.makedirs(os.path.join(rootfspath(pkgname),i))
    for bind in parsed["binds"]:
        guest_path = str(bind["guest"]).lstrip("/")
        full_path = os.path.join(rootfspath(pkgname), guest_path)
        os.makedirs(full_path, exist_ok=True)
        print("Created custom folder : ", full_path)

    print_pass("Данные распались на органы ^_^. Удаленны")
    print_pass("Data removed")

def cat(package):
    path2pkg = os.path.join(apppath(package),"murino_meta.json")
    with open(path2pkg,"r",encoding="utf-8") as f:
        print(f.read())