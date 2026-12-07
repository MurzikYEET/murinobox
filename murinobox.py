#!/bin/python
import argparse
import backend

aparse = argparse.ArgumentParser(description="""Package manager for isolated applications mained on 'unshare' and 'proot'""")
backend.init_argparser(aparse)

if __name__ == "__main__":
    args = aparse.parse_args()
    match args.cmds:
        case "inst":backend.install(args.pkgpath,not args.force)
        case "ls":backend.list()
        case "run":backend.run(args.pkg,args.args)
        case "rm":backend.remove(args.pkg,True)
        case "rst":backend.removedata(args.pkg,True)
        case "cat":backend.cat(args.pkg)
        case _:print("Что блять? Константин что ты мне налил нахуй?")