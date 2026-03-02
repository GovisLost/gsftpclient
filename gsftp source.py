import csv
import msvcrt
import paramiko
import os
import getpass
import stat
import subprocess
import time
class GFTPClient:
    def __init__(self, server, user, heslo):
        self.id = 0
        self.server = server
        self.user = user
        self.heslo = heslo
        self.sel = 0
        self.top = 0
        self.win = 20
        self.ssh = paramiko.SSHClient()
        self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        self.ssh.connect(hostname=self.server, username=self.user, password=self.heslo)
        self.sftp = self.ssh.open_sftp()   
        self.dirs = self.sftp.listdir_attr()
        self.seln = self.dirs[self.sel].filename
        self.dwnlds = os.path.join(os.path.expanduser("~"), "Downloads")
        self.dirsc = self.sftp.getcwd()
    def get_credentials(self):
        return self.server, self.user, self.heslo
    def save_credentials(self):
        ls = [self.id, self.server, self.user, self.heslo]
        with open("credentials.csv", "w", newline="") as f:
            writer = csv.writer(f, quoting=csv.QUOTE_NONNUMERIC)
            writer.writerow(ls)
        self.id += 1
    def main(self):
        self.get_credentials()
        self.save_credentials()
        ssh, sftp = self.connect()
        if ssh and sftp:
            print("připojeno")
            if self.command():
                print("příkaz spuštěn")
            else:
                print("nepodařilo se spustit příkaz")
        else:
            print("nepodařilo se připojit")
    def shell(self):
        while True:
            command = input("govis sftp client> ").strip()
            if command == "e":
                os.system("cls")
                self.printm()
                break
            elif command == ("s"):
                self.sftp.get(self.seln, self.dwnlds + "/" + self.seln)
                print(self.seln, "bylo staženo do stažených souborů")
            elif command.startswith("n "):
                cesta = command[2:].strip()
                fn = os.path.basename(cesta)
                try:
                    self.sftp.put(cesta, self.dirsc + "/" + fn)
                    print(self.seln, "bylo nahráno")
                except:
                    print("nepodařilo se nahrát")
            elif command == "r":
                ver = input("u sure??????? j/n:")
                if ver == "j":
                    try:
                        self.sftp.remove(self.dirsc + "/" + self.seln)
                        print(self.seln, "bylo smazáno")
                    except:
                        print("nešlo smazat")
            elif command.startswith("m "):
                try:
                    cesta = command[2:].strip()
                    self.sftp.mkdir(cesta)
                    print("složka", cesta, "vytvořena")
                except:
                    print("nešla vytvořit složka")
            elif command == "h":
                print("""
    s     - stáhnout soubor
    n <cesta>     - nahrát soubor
    r       - vymaže složku/soubor
    m <cesta>     - vytvoří složku
    e            - vypne shell
    """)
            else:
                print("neznam h pro pomoc")
    def printm(self):
        for i in range(self.top, min(self.top + self.win, len(self.dirs))):
            prefix = "> " if i == self.sel else "  "
            print(f"{prefix}{self.dirs[i].filename}  ")
    def run_ui(self):   
        os.system("cls")
        print("Cesta:", self.dirsc)
        self.printm()
        while True:
            key = ord(msvcrt.getch())
            if key == 224:
                key2 = ord(msvcrt.getch())
                if key2 == 72:
                    self.sel = (self.sel - 1) % len(self.dirs)
                    if self.sel < self.top:
                        self.top -= 1
                elif key2 == 80:
                    self.sel = (self.sel + 1) % len(self.dirs)
                    if self.sel >= self.top + self.win:
                        self.top += 1
            elif key == 13:
                attrs = self.dirs[self.sel]
                if stat.S_ISDIR(attrs.st_mode):
                    self.sftp.chdir(attrs.filename)
                    self.dirs = self.sftp.listdir_attr()
                    self.sel = 0
                    self.top = 0
            elif key == 27:
                self.sftp.chdir("..")
                self.dirs = self.sftp.listdir_attr()
                self.sel = 0
                self.top = 0
            elif key == 99:
                self.shell()       
            print(f"\033[{min(self.win,len(self.dirs))+1}F", end="")
            os.system("cls")
            print(f"dir: {self.sftp.getcwd()}" + " " * 20)
            self.printm()
def choose_credentials():
    if not os.path.exists("credentials.csv"):
        print("No credentials file found.")
        time.sleep(3)
        prints()
        return None
    creds = []
    with open("credentials.csv", "r", newline="") as f:
        reader = csv.reader(f)
        for row in reader:
            if row: 
                creds.append(row)
    if not creds:
        print("No credentials found")
        time.sleep(3)
        prints()
        return None
    cred_choices = [f"ID {row[0]}: {row[1]} ({row[2]}) {row[3]}" for row in creds]
    cred_choices.append("Back")
    cred_sel = 0
    while True:
        os.system("cls")
        print("choose account: ")
        for i in range(len(cred_choices)):
            prefix = "> " if i == cred_sel else "  "
            print(f"{prefix}{cred_choices[i]}")
        key = ord(msvcrt.getch())
        if key == 224:
            key2 = ord(msvcrt.getch())
            if key2 == 72:
                cred_sel = (cred_sel - 1) % len(cred_choices)
            elif key2 == 80:
                cred_sel = (cred_sel + 1) % len(cred_choices)
        elif key == 13:
            selected_cred = creds[cred_sel]
            if cred_sel == len(cred_choices) - 1: 
                return None
            elif selected_cred == "back":
                prints()
            print(f"Selected: {selected_cred[1]} ({selected_cred[2]})")
            return selected_cred[1], selected_cred[2], selected_cred[3]        
choices = ["login","load","exit"]
csel = 0
def prints():
    os.system("cls")
    for i in range((len(choices))):
        prefix = "> " if i == csel else "  "
        print(f"{prefix}{choices[i]}  ")
    global w
    w = csel
while True:
    prints()
    key = ord(msvcrt.getch())
    if key == 224:
        key2 = ord(msvcrt.getch())
        if key2 == 72:
            csel = (csel - 1) % len(choices)
            prints()
        elif key2 == 80:
            csel = (csel + 1) % len(choices)
            prints()
    elif key == 13:
        if w == 0:
            server = input("server: ")
            user = input("user: ")
            heslo = getpass.getpass("heslo: ")
            client = GFTPClient(server, user, heslo)
            client.save_credentials()
            client.run_ui()
        elif w == 1:
            login_data = choose_credentials()
            if login_data:
                server, user, heslo = login_data
                print(f"Loading credentials for {user}@{server}")
                client = GFTPClient(server, user, heslo)
                client.run_ui()
            else:
                print("No credentials found.")
        elif w == 2:
            print("exiting...")
            break