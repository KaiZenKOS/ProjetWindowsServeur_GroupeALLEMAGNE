import csv
import unicodedata
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

def nettoyer_str(texte, is_nom=False, is_service=False):
    if not texte:
        return ""
    
    remplacements = {
        'à': 'a', 'á': 'a', 'â': 'a', 'ã': 'a', 'ä': 'a', 'å': 'a',
        'ò': 'o', 'ó': 'o', 'ô': 'o', 'õ': 'o', 'ö': 'o',
        'è': 'e', 'é': 'e', 'ê': 'e', 'ë': 'e',
        'ù': 'u', 'ú': 'u', 'û': 'u', 'ü': 'u',
        'ì': 'i', 'í': 'i', 'î': 'i', 'ï': 'i',
        'ç': 'c', 'ñ': 'n',
        'À': 'A', 'Á': 'A', 'Â': 'A', 'Ä': 'A',
        'È': 'E', 'É': 'E', 'Ê': 'E', 'Ë': 'E',
        'Ì': 'I', 'Í': 'I', 'Î': 'I', 'Ï': 'I',
        'Ò': 'O', 'Ó': 'O', 'Ô': 'O', 'Ö': 'O',
        'Ù': 'U', 'Ú': 'U', 'Û': 'U', 'Ü': 'U',
        'Ç': 'C', 'Ñ': 'N'
    }
    
    for accent, sans_accent in remplacements.items():
        texte = texte.replace(accent, sans_accent)

    try:
        texte = unicodedata.normalize('NFD', texte).encode('ascii', 'ignore').decode("utf-8")
    except Exception:
        pass

    texte = texte.strip()
    
    if is_nom or is_service:
        return texte.upper()
    else:
        return texte.title()

class NettoyeurApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Nettoyeur CSV")
        self.geometry("500x200")
        self.resizable(False, False)

        self.fichier_entree = tk.StringVar()
        
        self.creer_widgets()

    def creer_widgets(self):
        padding = {'padx': 15, 'pady': 10}

        lbl_info = ttk.Label(self, text="Sélectionnez le CSV. ", justify="left")
        lbl_info.pack(anchor='w', **padding)

        frame_file = ttk.Frame(self)
        frame_file.pack(fill='x', **padding)
        
        entry_file = ttk.Entry(frame_file, textvariable=self.fichier_entree)
        entry_file.pack(side='left', fill='x', expand=True)
        
        btn_browse = ttk.Button(frame_file, text="Parcourir", command=self.parcourir)
        btn_browse.pack(side='right', padx=(5, 0))

        btn_run = ttk.Button(self, text="NETTOYER MAINTENANT", command=self.lancer_nettoyage)
        btn_run.pack(fill='x', padx=15, pady=5)

        self.lbl_status = ttk.Label(self, text="En attente", foreground="gray")
        self.lbl_status.pack(pady=5)

    def parcourir(self):
        f = filedialog.askopenfilename(filetypes=[("Fichiers CSV", "*.csv")])
        if f:
            self.fichier_entree.set(f)

    def lancer_nettoyage(self):
        source = self.fichier_entree.get()
        if not source or not os.path.exists(source):
            messagebox.showwarning("Attention", "Sélectionnez un fichier valide.")
            return

        self.lbl_status.config(text="Nettoyage  en cours...", foreground="blue")
        self.update()

        try:
            dossier = os.path.dirname(source)
            nom_fichier = os.path.basename(source)
            nom_sans_ext, _ = os.path.splitext(nom_fichier)
            dest = os.path.join(dossier, f"{nom_sans_ext}_PROPRE_G3.csv")

            rows = []
            headers = []
            encodings = ['utf-8-sig', 'latin-1', 'cp1252', 'mbcs'] 
            
            content_read = False
            for enc in encodings:
                try:
                    with open(source, mode='r', encoding=enc) as f:
                        sample = f.read(1024)
                        f.seek(0)
                        sniffer = csv.Sniffer()
                        try:
                            dialect = sniffer.sniff(sample)
                            delimiter = dialect.delimiter
                        except:
                            delimiter = ','
                        
                        reader = csv.DictReader(f, delimiter=delimiter)
                        headers = reader.fieldnames
                        
                        if headers and ('Nom' in headers or 'Prénom' in headers or 'Prenom' in headers):
                            for row in reader:
                                rows.append(row)
                            content_read = True
                            print(f"Fichier Ok: {enc}")
                            break
                except Exception:
                    continue
            
            if not content_read:
                raise Exception("Erreur dans la lecture du fichier")

            cleaned_rows = []
            for row in rows:
                new_row = row.copy()
                
                if 'Nom' in new_row:
                    new_row['Nom'] = nettoyer_str(row['Nom'], is_nom=True)
                
                if 'Prénom' in new_row:
                    new_row['Prénom'] = nettoyer_str(row['Prénom'], is_nom=False)
                elif 'Prenom' in new_row:
                    new_row['Prenom'] = nettoyer_str(row['Prenom'], is_nom=False)

                if 'Département' in new_row:
                    new_row['Département'] = nettoyer_str(row['Département'], is_service=True)
                elif 'Service' in new_row:
                    new_row['Service'] = nettoyer_str(row['Service'], is_service=True)

                cleaned_rows.append(new_row)

            with open(dest, mode='w', newline='', encoding='utf-8-sig') as outfile:
                writer = csv.DictWriter(outfile, fieldnames=headers, delimiter=';')
                writer.writeheader()
                writer.writerows(cleaned_rows)

            self.lbl_status.config(text="Terminé !", foreground="green")
            messagebox.showinfo("Succès", f"Fichier nettoyé et créé :\n{dest}\n\n")

        except Exception as e:
            self.lbl_status.config(text="Erreur", foreground="red")
            messagebox.showerror("Erreur", f"Problème  : {str(e)}")

if __name__ == "__main__":
    app = NettoyeurApp()
    app.mainloop()
