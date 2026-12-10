# Murinobox
Murinobox - isolated package manager mained on `unshare` and `proot`

# How to install
1. Install `proot` and `python3` from your package manager.
```bash
sudo apt install proot 
sudo apt install python3 #In debian 
```
## Clone source code
2. Clone repository
```bash
git clone https://github.com/MurzikYEET/murinobox.git
```
3. Make `cd` to cloned directory
```bash
cd murinobox
```
4. Use via
```bash
python3 -m murinobox <some command>
```

# How to use
All commands can do see if you write
```bash
python3 -m murinobox -h #About all commands
python3 -m murinobox <some command> -h #If about one command
```
All commands from DrunTk (.fog SDK) can do see if you write
```bash
python3 -m druntk -h #About all commands
python3 -m druntk <some command> -h #If about one command
```
You also use backend methods if import `fogd.py` to your `.py` script.

# License and credits
Licensed under GNU LGPL v3\
[Proot-me](https://github.com/proot-me) : make `proot`, part of real isolation backend of Murinobox
Chris Allegretta : make `nano`, small friendly editor for GNU. `nano` used if you try edit `murino_meta.json` via `druntk`