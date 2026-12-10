import backend
import argparse

aparse = argparse.ArgumentParser(description="SDK for MurinoBox packages (.fog)")
backend.init_sdk_argparse(aparse)

if __name__ == "__main__":
    args = aparse.parse_args()
    match args.cmds:
        case "new":backend.newpkg_ui()
        case "edit":backend.editpkg()
        case "mk":backend.dir2fog()