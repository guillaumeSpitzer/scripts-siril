"""
Installation des librairies Pillow et PyQt6 dans le venv de Siril se fait
avec la commande ensure_installed().
Si absentes, Siril les installera automatiquement (mais il faut que pip soit configuré dans le venv).
Sinon, ne fera rien et utilisera les versions déjà présentes.

"""

import sys
import os
import sirilpy as s
# Charge mes fonctions de prétraitement (chargement image, recherche étoiles, etc.)
from gs_pretraitement.fonctions import charger_image
from gs_pretraitement.fonctions import rechercher_etoiles

# 
from sirilpy.exceptions import SirilConnectionError

# SirilPy s'assure que les librairies nécessaires sont présentes dans le venv de Siril
s.ensure_installed("PyQt6", "Pillow")

from PyQt6 import QtWidgets, uic, QtGui # PyQt6 pour l'interface graphique, uic pour charger le .ui créé avec Qt Designer, QtGui pour manipuler les images
from PyQt6.QtCore import QThread, pyqtSignal # Pour exécuter les commandes Siril dans un thread séparé et éviter de geler l'interface pendant les calculs
from PIL import Image, ImageQt # Pillow pour manipuler les images et les convertir en format Qt pour affichage

# Récupérer le dossier où se trouve le script actuel
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UI_PATH = os.path.join(BASE_DIR, "interface.ui")

class SirilWorker(QThread):
    """Thread séparé pour que l'interface ne gèle pas pendant le calcul"""
    fini = pyqtSignal(str)

    def __init__(self, app_siril, commande):
        super().__init__()
        self.app_siril = app_siril
        self.commande = commande

    def run(self):
        # Exécution de la commande Siril
        reponse = self.app_siril.cmd(self.commande)
        self.fini.emit(reponse)


# --- FENÊTRE PRINCIPALE ---
class MaFenetre(QtWidgets.QDialog):
    def __init__(self):
        super().__init__()
        # Charge le fichier créé avec Qt Designer
        uic.loadUi(UI_PATH, self)

        # On définit la commande pour lancer Siril via Flatpak
        cmd_flatpak = "flatpak run org.siril.Siril"

        # On initialise l'interface avec cette commande
        self.siril = s.SirilInterface()

        # Connexion à Siril
        # self.siril = s.SirilInterface()
        try:
            self.siril.connect()
        except Exception as e:
            print(f"Erreur connexion : {e}")

        # Signaux des boutons (noms définis dans Qt Designer)
        # Fait le lien entre les boutons de l'interface et les fonctions à exécuter lors du clic
        self.btn_load.clicked.connect(self.charger_et_afficher)
        self.btn_findstars.clicked.connect(self.lancer_analyse)

    def charger_et_afficher(self):
        # 1. Commande Siril
        # self.siril.cmd("load M101.fit")
        
        # 2. Conversion avec Pillow pour affichage Qt
        # Note : Siril travaille souvent en 16/32 bits, Pillow aide à convertir pour l'écran
        #img_pil = Image.open("M101.jpg") # Version JPG de prévisualisation
        #q_img = ImageQt.ImageQt(img_pil)
        #pixmap = QtGui.QPixmap.fromImage(q_img)

        # Affichage dans le QLabel
        # self.label_image.setPixmap(pixmap.scaled(self.label_image.size()))

        charger_image(self.siril, "M101-1.fit") # Charge l'image dans Siril et applique un autostretch

       

    def lancer_analyse(self):
        # On lance dans un thread pour ne pas bloquer l'UI
        self.worker = SirilWorker(self.siril, "findstar")
        self.worker.fini.connect(self.maj_log)
        self.worker.start() # lance la fonction run() du thread, qui exécute la commande Siril et émet le signal à la fin

    def maj_log(self, texte):
        print(f"DEBUG WORKER - Réponse brute : '{texte}'")
        self.text_log.append(f'<span style="color:black;">{texte}</span>') # 'text_log' est un QTextEdit dans ton UI




# LANCEMENT DE L'APPLICATION
# --- LANCEMENT ---
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = MaFenetre() # Crée une instance de la fenêtre principale
    window.show() # Affiche la fenêtre
    sys.exit(app.exec()) # Démarre la boucle d'événements de l'application et attend sa fermeture pour terminer le script
