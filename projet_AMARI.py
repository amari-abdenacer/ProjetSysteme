import sys
import os
import re
import pymupdf


def chercher_pdf(dossier, liste_pdf):
    for nom in sorted(os.listdir(dossier)):
        chemin = os.path.join(dossier, nom)
        if os.path.isdir(chemin):
            chercher_pdf(chemin, liste_pdf)
        elif nom.lower().endswith(".pdf"):
            liste_pdf.append(chemin)

def extraire_texte(chemin):
    document = pymupdf.open(chemin)  
    texte = ""
    for page in document:
        texte = texte + page.get_text()
    document.close()
    return texte  

MOTIF = re.compile(r"^\s*(\d+(\.\d+)?\s*[.:]?)\s+(.+)$")

def decouper(texte):
    entetes = []
    for ligne in texte.split("\n"):
        trouve = MOTIF.match(ligne) 
        if trouve:
            numero = trouve.group(1).strip()
            titre = trouve.group(3).strip()
            entetes.append([numero, titre, ""])
        elif len(entetes) > 0:
            entetes[-1][2] = entetes[-1][2] + ligne + "\n"
    for entete in entetes:
        entete[2] = entete[2].strip()
    return entetes                          

def contient_mot(titre, mots_clefs):
    for mot in mots_clefs:
        if mot in titre.lower():
            return True
    return False

if len(sys.argv) < 3:
    print("Utilisation : python projrt_AMARI.py dossier mot1 mot2 ...")
    sys.exit()

racine = sys.argv[1]
mots_clefs = []
for mot in sys.argv[2:]:
    mots_clefs.append(mot.lower())

      
liste_pdf = []
chercher_pdf(racine, liste_pdf)

donnees = {}
for chemin in liste_pdf:
    donnees[chemin] = decouper(extraire_texte(chemin))

fichier = open("resultat.txt", "w", encoding="utf-8")
for chemin in donnees:
    for entete in donnees[chemin]:
        numero = entete[0]
        titre = entete[1]
        texte = entete[2]
        if contient_mot(titre, mots_clefs):
            print("\n----- " + chemin + " -----")
            print(numero + " " + titre)
            print(texte)
            reponse = input("Garder ce passage ? (o/n) ")
            if reponse.lower() == "o":
                fichier.write("[" + chemin + "]\n")
                fichier.write(titre + "\n")
                fichier.write(texte + "\n\n")
fichier.close()
print("\nTerminé : le résultat est dans resultat.txt")
        