import math


class EauNeige:
    """Représente l'eau à refroidir et à transformer en neige/glace."""

    CP_EAU = 4186.0             # J/(kg·K)
    CP_GLACE = 2100.0           # J/(kg·K)
    CHALEUR_LATENTE = 334000.0  # J/kg (chaleur latente de fusion/solidification à 0 °C)
    TEMP_CONGELATION = 0.0      # °C

    def __init__(self, masse_kg: float, temp_initiale_c: float):
        if masse_kg <= 0:
            raise ValueError("La masse d'eau doit être strictement positive.")
        self.masse = masse_kg
        self.temp_initiale = temp_initiale_c

    def chaleur_sensible_eau(self) -> float:
        """Énergie thermique (J) à retirer pour amener l'eau liquide de temp_initiale à 0 °C."""
        if self.temp_initiale > self.TEMP_CONGELATION:
            return self.masse * self.CP_EAU * (self.temp_initiale - self.TEMP_CONGELATION)
        return 0.0

    def chaleur_latente_gel(self) -> float:
        """Énergie thermique (J) à extraire pour geler totalement la masse d'eau à 0 °C."""
        return self.masse * self.CHALEUR_LATENTE

    def chaleur_sensible_glace(self, temp_finale_c: float) -> float:
        """Énergie thermique (J) à retirer pour refroidir la glace/neige de 0 °C à temp_finale_c."""
        if temp_finale_c < self.TEMP_CONGELATION:
            return self.masse * self.CP_GLACE * (self.TEMP_CONGELATION - temp_finale_c)
        return 0.0

    def energie_extraction_totale(self, temp_finale_c: float = -10.0) -> float:
        """Calcule l'énergie thermique totale (en Joules) à extraire."""
        return (
            self.chaleur_sensible_eau()
            + self.chaleur_latente_gel()
            + self.chaleur_sensible_glace(temp_finale_c)
        )


class SystemeFrigorifique:
    """Modélise l'installation frigorifique / canon à neige."""

    def __init__(self, cop: float, puissance_frigorifique_w: float):
        if cop <= 0 or puissance_frigorifique_w <= 0:
            raise ValueError("Le COP et la puissance frigorifique doivent être positifs.")
        self.cop = cop
        self.puissance_frigorifique_w = puissance_frigorifique_w

    def energie_electrique_kwh(self, energie_thermique_j: float) -> float:
        """Calcule l'énergie électrique consommée (en kWh) pour extraire energie_thermique_j."""
        travail_j = energie_thermique_j / self.cop
        return travail_j / 3_600_000.0

    def masse_neige_par_kwh(self, temp_eau_c: float, temp_neige_c: float) -> float:
        """Calcule la masse de neige (kg) produite pour 1 kWh électrique consommé."""
        unite = EauNeige(masse_kg=1.0, temp_initiale_c=temp_eau_c)
        q_par_kg = unite.energie_extraction_totale(temp_finale_c=temp_neige_c)
        kwh_par_kg = self.energie_electrique_kwh(q_par_kg)
        return 1.0 / kwh_par_kg


class SimulationNeige:
    """Simule l'évolution temporelle de la température et de la congélation."""

    def __init__(
        self,
        eau: EauNeige,
        systeme: SystemeFrigorifique,
        temp_air_c: float,
        coeff_convection_h: float,
        surface_echange_m2: float,
    ):
        if temp_air_c >= 0.0:
            raise ValueError("La température de l'air/milieu froid doit être inférieure à 0 °C.")
        if coeff_convection_h <= 0 or surface_echange_m2 <= 0:
            raise ValueError("Le coefficient h et la surface d'échange doivent être positifs.")
        self.eau = eau
        self.systeme = systeme
        self.temp_air = temp_air_c
        self.h = coeff_convection_h
        self.aire = surface_echange_m2

    def simuler_evolution(self, dt: float = 0.5, temps_max: float = 20000.0) -> dict:
        """Simule pas à pas le refroidissement et le changement de phase à 0 °C."""
        if dt <= 0:
            raise ValueError("Le pas de temps dt doit être positif.")

        temp = self.eau.temp_initiale
        fraction_gelee = 0.0
        chaleur_latente_retiree = 0.0
        chaleur_latente_totale = self.eau.chaleur_latente_gel()
        t = 0.0

        temps_debut_gel = None
        temps_fin_gel = None
        historique = []

        while t <= temps_max:
            historique.append((round(t, 2), round(temp, 2), round(fraction_gelee * 100, 1)))

            q_point_conv = self.h * self.aire * (temp - self.temp_air)  # W
            dq = q_point_conv * dt  # J

            t += dt

            if temp > EauNeige.TEMP_CONGELATION:
                dT = -dq / (self.eau.masse * EauNeige.CP_EAU)
                temp = max(EauNeige.TEMP_CONGELATION, temp + dT)
                if math.isclose(temp, EauNeige.TEMP_CONGELATION, abs_tol=1e-6) and temps_debut_gel is None:
                    temps_debut_gel = t
            elif fraction_gelee < 1.0:
                if temps_debut_gel is None:
                    temps_debut_gel = t
                temp = EauNeige.TEMP_CONGELATION
                chaleur_latente_retiree += dq
                fraction_gelee = min(1.0, chaleur_latente_retiree / chaleur_latente_totale)
                if math.isclose(fraction_gelee, 1.0, abs_tol=1e-6) and temps_fin_gel is None:
                    temps_fin_gel = t
            else:
                break

        return {
            "temps_debut_gel_s": temps_debut_gel,
            "temps_fin_gel_s": temps_fin_gel,
            "historique": historique,
        }

    def etude_sensibilite(self, temperatures_air: list, cops: list, temp_neige_c: float = -10.0) -> list:
        """Évalue l'impact de T_air et du COP sur le rendement (kg de neige / kWh)."""
        resultats = []
        for t_air in temperatures_air:
            for cop_val in cops:
                sys_test = SystemeFrigorifique(
                    cop=cop_val,
                    puissance_frigorifique_w=self.systeme.puissance_frigorifique_w,
                )
                rendement = sys_test.masse_neige_par_kwh(
                    temp_eau_c=self.eau.temp_initiale,
                    temp_neige_c=temp_neige_c,
                )
                resultats.append({
                    "T_air_C": t_air,
                    "COP": cop_val,
                    "rendement_kg_par_kwh": round(rendement, 2),
                })
        return resultats


def main():
    print("=== SIMULATION DE LA FABRICATION ARTIFICIELLE DE NEIGE (POO - PYTHON) ===")
    print("Auteur : Belhadi Sidahmed | Université : USTHB, Bab Ezzouar\n")

    # Données initiales
    masse_eau = 100.0         # kg
    temp_initiale = 15.0      # °C
    temp_finale_neige = -10.0 # °C
    cop_systeme = 2.8
    puissance_frigo = 15000.0 # W

    eau = EauNeige(masse_kg=masse_eau, temp_initiale_c=temp_initiale)
    systeme = SystemeFrigorifique(cop=cop_systeme, puissance_frigorifique_w=puissance_frigo)
    simulation = SimulationNeige(
        eau=eau,
        systeme=systeme,
        temp_air_c=-12.0,
        coeff_convection_h=40.0,
        surface_echange_m2=3.0,
    )

    # Question 1 : Énergie thermique extraite et énergie électrique consommée
    q_total_j = eau.energie_extraction_totale(temp_finale_c=temp_finale_neige)
    energie_elec_kwh = systeme.energie_electrique_kwh(q_total_j)
    print("1. Énergie thermique et consommation électrique :")
    print(f"   - Chaleur extraite totale : {q_total_j / 1e6:.2f} MJ")
    print(f"   - Énergie électrique consommée : {energie_elec_kwh:.2f} kWh\n")

    # Question 2 : Simulation temporelle et palier de congélation à 0 °C
    res_sim = simulation.simuler_evolution(dt=1.0)
    print("2. Simulation temporelle du refroidissement et du changement de phase :")
    print(f"   - Début du palier à 0 °C : {res_sim['temps_debut_gel_s']} s")
    print(f"   - Fin de congélation complète : {res_sim['temps_fin_gel_s']} s\n")

    # Question 3 : Impact de T_air et du COP sur le rendement (kg/kWh)
    etude = simulation.etude_sensibilite(
        temperatures_air=[-8.0, -12.0, -18.0],
        cops=[2.2, 2.8, 3.5],
        temp_neige_c=temp_finale_neige,
    )
    print("3. Étude de l'impact du COP et des conditions sur le rendement (kg/kWh) :")
    for ligne in etude:
        print(
            f"   - T_air = {ligne['T_air_C']} °C | COP = {ligne['COP']} "
            f"=> Rendement = {ligne['rendement_kg_par_kwh']} kg/kWh"
        )


if __name__ == "__main__":
    main()
