from enseignant import Enseignant
from etudiant import Etudiant
from personne import Personne


def main():
    print("========== GESTION DE L'ETABLISSEMENT ==========\n")

    # 1. Créer au moins deux étudiants et un enseignant
    ama = Etudiant("Ama", 21, "ET001", 15)
    kodjo = Etudiant.depuis_csv("Kodjo,22,ET002,8.5")   # 5. création depuis une chaîne CSV
    folly = Enseignant("Folly", 30, "Génie logiciel", 250000)

    # 2. Afficher les informations des personnes
    # 6. Vérifier le statut d'admission de chaque étudiant (dans afficher_informations)
    for personne in (ama, kodjo, folly):
        personne.afficher_informations()
        print()

    # 3. Modifier la moyenne d'un étudiant et vérifier la nouvelle valeur
    ama.moyenne = 18
    print(f"Nouvelle moyenne de {ama.nom} : {ama.moyenne}/20")

    # 4. Tenter d'affecter une moyenne invalide et intercepter ValueError
    try:
        ama.moyenne = 25
    except ValueError as erreur:
        print(f"Erreur interceptée : {erreur}")
    print(f"Moyenne inchangée : {ama.moyenne}/20\n")

    # 7. Afficher le nombre total de personnes créées
    print(f"Nombre total de personnes : {Personne.nombre_personnes}")


if __name__ == "__main__":
    main()
