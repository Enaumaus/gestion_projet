from personne import Personne


class Enseignant(Personne):
    def __init__(self, nom, age, specialite, salaire):
        super().__init__(nom, age)
        self.specialite = specialite
        self.salaire = salaire

    def afficher_informations(self):
        print(f"Enseignant : {self.nom}")
        print(f"Age : {self.age} ans")
        print(f"Spécialité : {self.specialite}")
        print(f"Salaire : {self.salaire} FCFA")
