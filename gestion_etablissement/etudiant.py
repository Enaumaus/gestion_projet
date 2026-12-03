from personne import Personne


class Etudiant(Personne):
    def __init__(self, nom, age, matricule, moyenne):
        super().__init__(nom, age)  # réutilise le constructeur parent
        self.matricule = matricule
        self.moyenne = moyenne      # passe par le setter : la valeur est validée

    @property
    def moyenne(self):
        return self._moyenne

    @moyenne.setter
    def moyenne(self, valeur):
        if not 0 <= valeur <= 20:
            raise ValueError("La moyenne doit être comprise entre 0 et 20.")
        self._moyenne = valeur

    @classmethod
    def depuis_csv(cls, ligne):
        """Crée un étudiant depuis une chaîne « nom,âge,matricule,moyenne »."""
        nom, age, matricule, moyenne = (m.strip() for m in ligne.split(","))
        return cls(nom, int(age), matricule, float(moyenne))

    def est_admis(self):
        return self.moyenne >= 10

    def afficher_informations(self):
        statut = "Admis" if self.est_admis() else "Non admis"
        print(f"Etudiant : {self.nom}")
        print(f"Age : {self.age} ans")
        print(f"Matricule : {self.matricule}")
        print(f"Moyenne : {self.moyenne:g}/20")
        print(f"Statut : {statut}")
