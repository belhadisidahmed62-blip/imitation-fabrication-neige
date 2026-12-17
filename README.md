Exercice : Étude de la solidification de l’eau

On considère une masse de 1 kg d’eau initialement à une température de 20 °C. On souhaite transformer cette eau en glace à une température finale de −5 °C.

Données :

- (m = 1\ kg)
- (T_i = 20,°C)
- (T_f = -5,°C)
- (C_{eau} = 4,18\ kJ/(kg.K))
- (L_f = 334\ kJ/kg)
- (C_{glace} = 2,09\ kJ/(kg.K))

Travail demandé :

1. Calculer la quantité de chaleur extraite pour refroidir l’eau de 20 °C à 0 °C.
2. Calculer la quantité de chaleur extraite pendant la solidification de l’eau à 0 °C.
3. Calculer la quantité de chaleur extraite pour refroidir la glace de 0 °C à −5 °C.
4. Déterminer la quantité de chaleur totale extraite pendant toute la transformation.
5. class Eau:
    def init(self, masse, temp_initiale):
        self.masse = masse
        self.temp_initiale = temp_initiale
        self.cp_eau = 4.18
        self.Lf = 334
        self.cp_glace = 2.09

    def calculer_chaleur(self):
        q1 = self.masse * self.cp_eau * self.temp_initiale
        q2 = self.masse * self.Lf
        q3 = self.masse * self.cp_glace * 5

        q_totale = q1 + q2 + q3

        return q1, q2, q3, q_totale


masse = 1
temp = 20

eau = Eau(masse, temp)

q1, q2, q3, q_totale = eau.calculer_chaleur()

print("Q1 =", q1, "kJ")
print("Q2 =", q2, "kJ")
print("Q3 =", q3, "kJ")
print("Q totale =", q_totale, "kJ")
Le résultat:
Q1 = 83.6 kJ
Q2 = 334.0 kJ
Q3 = 10.45 kJ
Q totale = 428.05 kJ
