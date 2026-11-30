
import streamlit as st
import pulp
import numpy as np
import matplotlib.pyplot as plt

# ==================================================
# 1. CONFIGURATION GENERALE
# ==================================================

st.set_page_config(
    page_title="PL Optimizer",
    page_icon="📊",
    layout="wide"
)

st.title("📊 PL Optimizer")
st.subheader("Application de programmation linéaire")

st.write(
    "Une application permettant de modéliser, résoudre "
    "et visualiser des problèmes de programmation linéaire."
)

st.sidebar.title("Navigation")

choix = st.sidebar.radio(
    "Choisissez une fonctionnalité :",
    ["Accueil", "Résolution par PuLP", "Approche graphique"]
)


# ==================================================
# 2. PAGE D'ACCUEIL
# ==================================================

if choix == "Accueil":

    st.header("Bienvenue sur PL Optimizer")

    st.write("""
    Cette application permet de résoudre des problèmes
    de programmation linéaire grâce à deux méthodes :

    **1. Résolution par PuLP :**
    - Maximisation ou minimisation.
    - Fonction objectif personnalisable.
    - Nombre de contraintes variable.
    - Résultats automatiques.

    **2. Approche graphique :**
    - Résolution des problèmes à deux variables.
    - Tracé des contraintes.
    - Visualisation de la région admissible.
    - Identification de la solution optimale.
    """)


# ==================================================
# 3. RESOLUTION AVEC PULP
# ==================================================

elif choix == "Résolution par PuLP":

    st.header("Résolution automatique avec PuLP")

    # Choix de l'optimisation
    type_optimisation = st.selectbox(
        "Type d'optimisation",
        ["Maximisation", "Minimisation"]
    )

    # Fonction objectif
    st.subheader("Fonction objectif")

    col1, col2 = st.columns(2)

    with col1:
        a = st.number_input(
            "Coefficient de x",
            value=3.0,
            key="pulp_a"
        )

    with col2:
        b = st.number_input(
            "Coefficient de y",
            value=2.0,
            key="pulp_b"
        )

    st.latex(f"Z = {a}x + {b}y")

    # Nombre de contraintes
    st.subheader("Contraintes")

    nombre_contraintes = st.number_input(
        "Nombre de contraintes",
        min_value=1,
        max_value=10,
        value=3,
        step=1,
        key="pulp_n"
    )

    contraintes = []

    for i in range(int(nombre_contraintes)):

        st.write(f"Contrainte {i+1}")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            coef_x = st.number_input(
                "Coefficient de x",
                value=1.0,
                key=f"pulp_x_{i}"
            )

        with col2:
            coef_y = st.number_input(
                "Coefficient de y",
                value=1.0,
                key=f"pulp_y_{i}"
            )

        with col3:
            signe = st.selectbox(
                "Signe",
                ["<=", ">=", "="],
                key=f"pulp_signe_{i}"
            )

        with col4:
            second_membre = st.number_input(
                "Second membre",
                value=4.0,
                key=f"pulp_b_{i}"
            )

        contraintes.append(
            (coef_x, coef_y, signe, second_membre)
        )

    # Résolution
    if st.button("Résoudre le problème", key="solve_pulp"):

        if type_optimisation == "Maximisation":
            probleme = pulp.LpProblem(
                "Mon_PL",
                pulp.LpMaximize
            )
        else:
            probleme = pulp.LpProblem(
                "Mon_PL",
                pulp.LpMinimize
            )

        # Variables de décision
        x = pulp.LpVariable("x", lowBound=0)
        y = pulp.LpVariable("y", lowBound=0)

        # Fonction objectif
        probleme += a*x + b*y

        # Ajout des contraintes
        for i, (coef_x, coef_y, signe, second_membre) in enumerate(contraintes):

            expression = coef_x*x + coef_y*y

            if signe == "<=":
                probleme += expression <= second_membre

            elif signe == ">=":
                probleme += expression >= second_membre

            else:
                probleme += expression == second_membre

        # Lancement du solveur
        probleme.solve(pulp.PULP_CBC_CMD(msg=False))

        statut = pulp.LpStatus[probleme.status]

        st.subheader("Résultats")

        st.write("Statut :", statut)

        if statut == "Optimal":

            valeur_x = pulp.value(x)
            valeur_y = pulp.value(y)
            valeur_z = pulp.value(probleme.objective)

            col1, col2, col3 = st.columns(3)

            col1.metric("Valeur de x", f"{valeur_x:.4f}")
            col2.metric("Valeur de y", f"{valeur_y:.4f}")
            col3.metric("Valeur optimale de Z", f"{valeur_z:.4f}")

        elif statut == "Infeasible":
            st.error("Le problème ne possède aucune solution réalisable.")

        elif statut == "Unbounded":
            st.error("Le problème est non borné.")

        else:
            st.warning("Le solveur n'a pas pu déterminer une solution optimale.")


# ==================================================
# 4. APPROCHE GRAPHIQUE
# ==================================================

elif choix == "Approche graphique":

    st.header("Résolution graphique")

    st.write(
        "Cette méthode permet de résoudre visuellement "
        "un programme linéaire à deux variables."
    )

    # Fonction objectif
    st.subheader("Fonction objectif")

    col1, col2 = st.columns(2)

    with col1:
        a = st.number_input(
            "Coefficient de x",
            value=3.0,
            key="graph_a"
        )

    with col2:
        b = st.number_input(
            "Coefficient de y",
            value=2.0,
            key="graph_b"
        )

    st.latex(f"Z = {a}x + {b}y")

    # Type d'optimisation
    type_graphique = st.selectbox(
        "Type d'optimisation",
        ["Maximisation", "Minimisation"],
        key="graph_type"
    )

    # Nombre de contraintes
    st.subheader("Contraintes")

    n = st.number_input(
        "Nombre de contraintes",
        min_value=1,
        max_value=10,
        value=3,
        step=1,
        key="graph_n"
    )

    contraintes_graph = []

    for i in range(int(n)):

        st.write(f"Contrainte {i+1}")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            cx = st.number_input(
                "Coefficient de x",
                value=1.0,
                key=f"graph_x_{i}"
            )

        with col2:
            cy = st.number_input(
                "Coefficient de y",
                value=1.0,
                key=f"graph_y_{i}"
            )

        with col3:
            signe = st.selectbox(
                "Signe",
                ["<=", ">=", "="],
                key=f"graph_signe_{i}"
            )

        with col4:
            droite = st.number_input(
                "Second membre",
                value=4.0,
                key=f"graph_b_{i}"
            )

        contraintes_graph.append((cx, cy, signe, droite))

    # Lancement de la méthode graphique
    if st.button("Tracer et résoudre", key="solve_graph"):

        # Création du problème PuLP pour trouver l'optimum
        if type_graphique == "Maximisation":
            probleme = pulp.LpProblem(
                "PL_Graphique",
                pulp.LpMaximize
            )
        else:
            probleme = pulp.LpProblem(
                "PL_Graphique",
                pulp.LpMinimize
            )

        x = pulp.LpVariable("x", lowBound=0)
        y = pulp.LpVariable("y", lowBound=0)

        probleme += a*x + b*y

        for cx, cy, signe, droite in contraintes_graph:

            expression = cx*x + cy*y

            if signe == "<=":
                probleme += expression <= droite
            elif signe == ">=":
                probleme += expression >= droite
            else:
                probleme += expression == droite

        probleme.solve(pulp.PULP_CBC_CMD(msg=False))

        statut = pulp.LpStatus[probleme.status]

        st.subheader("Résultats")

        if statut != "Optimal":

            st.error(f"Statut du problème : {statut}")

            if statut == "Infeasible":
                st.write("La région admissible est vide.")

            elif statut == "Unbounded":
                st.write("La fonction objectif n'est pas bornée.")

        else:

            solution_x = pulp.value(x)
            solution_y = pulp.value(y)
            solution_z = pulp.value(probleme.objective)

            col1, col2, col3 = st.columns(3)

            col1.metric("x optimal", f"{solution_x:.4f}")
            col2.metric("y optimal", f"{solution_y:.4f}")
            col3.metric("Z optimal", f"{solution_z:.4f}")

            # Préparation du graphique
            fig, ax = plt.subplots(figsize=(9, 6))

            x_max = max(10, solution_x * 1.5 + 2)
            y_max = max(10, solution_y * 1.5 + 2)

            valeurs_x = np.linspace(0, x_max, 500)

            # Tracé des contraintes
            for i, (cx, cy, signe, droite) in enumerate(contraintes_graph):

                if cy != 0:

                    valeurs_y = (droite - cx * valeurs_x) / cy

                    ax.plot(
                        valeurs_x,
                        valeurs_y,
                        label=f"C{i+1}: {cx}x + {cy}y {signe} {droite}"
                    )

                elif cx != 0:

                    position_x = droite / cx

                    ax.axvline(
                        position_x,
                        label=f"C{i+1}: x = {position_x:.2f}"
                    )

            # Point optimal
            ax.scatter(
                solution_x,
                solution_y,
                color="red",
                s=100,
                label="Solution optimale",
                zorder=5
            )

            ax.annotate(
                f"({solution_x:.2f}, {solution_y:.2f})",
                (solution_x, solution_y),
                xytext=(8, 8),
                textcoords="offset points"
            )

            ax.set_xlim(0, x_max)
            ax.set_ylim(0, y_max)

            ax.set_xlabel("x")
            ax.set_ylabel("y")
            ax.set_title("Représentation graphique du PL")

            ax.grid(True)
            ax.legend()

            st.pyplot(fig)

            st.info(
                "Le point rouge représente la solution optimale. "
                "Les droites représentent les frontières des contraintes."
            )

st.sidebar.markdown("---")
st.sidebar.caption("PL Optimizer — Projet de programmation linéaire")
