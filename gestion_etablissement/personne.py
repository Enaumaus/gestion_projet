class Personne:
    """Classe mère : une personne a un nom et un âge."""

    nombre_personnes = 0  # attribut de classe : compteur partagé par toutes les instances

    def __init__(self, nom, age):
        self.nom = nom
        self.age = age
        Personne.nombre_personnes += 1

    def se_presenter(self):
        print(f"{self.nom}, {self.age} ans")
