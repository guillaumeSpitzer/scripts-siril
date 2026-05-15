def charger_image(siril, path):
    # Vérifier le répertoire côté Siril
    reponse = siril.cmd("pwd")
    print(f"DEBUG - charger_image - Répertoire actuel de Siril : {reponse}")

    # Vérifier le répertoire côté Python (pour être sûr)
    import os
    print(f"DEBUG - charger_image - Répertoire actuel de Python : {os.getcwd()}")

    siril.cmd(f"load {path}")
    siril.cmd("autostretch")
    return True

def rechercher_etoiles(siril):
    print("### Recherche d'étoiles en cours...")
    seuil = 0.5
    ms = 1000
    
    siril.cmd("setfindstar", f"-sigma={seuil}") # threshold
    siril.cmd("setfindstar", "-moffat")
    siril.cmd("findstar", "-out=etoiles.txt", f"-maxstars={ms}")

    return True