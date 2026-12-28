#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Compresseur de dossiers - Interface graphique (thème AMOLED)
Compresse chaque sous-dossier d'un dossier parent en une archive séparée.
- L'utilisateur peut retirer de la liste les dossiers qu'il ne veut pas compresser.
- L'utilisateur écrit lui-même l'extension de sortie souhaitée (zip, cbz, cbr, etc.)
"""

import os
import shutil
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# ---------------------------------------------------------------------------
# Palette AMOLED (noir pur + accents violet / rose, inspirée d'un dashboard
# dark-mode moderne : fond totalement noir, cartes à peine plus claires,
# accents vifs pour les éléments interactifs)
# ---------------------------------------------------------------------------
NOIR = "#000000"
CARTE = "#0c0c10"
CARTE_ALT = "#131318"
BORDURE = "#1f1f27"
TEXTE = "#f2f2f5"
TEXTE_ATTENUE = "#8b8b96"
VIOLET = "#8b5cf6"
VIOLET_CLAIR = "#a78bfa"
ROSE = "#ec4899"
VERT = "#34d399"
ROUGE = "#f87171"
ORANGE = "#fb923c"
GRIS_BOUTON = "#1c1c22"
GRIS_BOUTON_SURVOL = "#25252d"


def points_rectangle_arrondi(x1, y1, x2, y2, rayon):
    """Génère les points d'un polygone arrondi (utilisé avec smooth=True)."""
    rayon = min(rayon, (x2 - x1) / 2, (y2 - y1) / 2)
    return [
        x1 + rayon, y1,
        x2 - rayon, y1,
        x2, y1,
        x2, y1 + rayon,
        x2, y2 - rayon,
        x2, y2,
        x2 - rayon, y2,
        x1 + rayon, y2,
        x1, y2,
        x1, y2 - rayon,
        x1, y1 + rayon,
        x1, y1,
    ]


class BoutonArrondi(tk.Canvas):
    """Bouton avec coins arrondis dessiné à la main (tkinter n'en propose pas)."""

    def __init__(self, parent, texte, commande, couleur, couleur_survol,
                 couleur_texte=TEXTE, largeur=180, hauteur=42, rayon=12,
                 police=("Segoe UI", 10, "bold"), bg_parent=CARTE):
        super().__init__(parent, width=largeur, height=hauteur, bg=bg_parent,
                         highlightthickness=0)
        self.commande = commande
        self.couleur = couleur
        self.couleur_survol = couleur_survol
        self.couleur_desactive = GRIS_BOUTON
        self.couleur_texte = couleur_texte
        self.largeur = largeur
        self.hauteur = hauteur
        self.etat = "normal"

        pts = points_rectangle_arrondi(1, 1, largeur - 1, hauteur - 1, rayon)
        self.forme = self.create_polygon(pts, smooth=True, fill=couleur, outline="")
        self.texte_id = self.create_text(largeur / 2, hauteur / 2, text=texte,
                                         fill=couleur_texte, font=police)

        self.bind("<Enter>", self._survol)
        self.bind("<Leave>", self._normal)
        self.bind("<Button-1>", self._clic)

    def _survol(self, event):
        if self.etat == "normal":
            self.itemconfig(self.forme, fill=self.couleur_survol)
            self.config(cursor="hand2")

    def _normal(self, event):
        if self.etat == "normal":
            self.itemconfig(self.forme, fill=self.couleur)
            self.config(cursor="")

    def _clic(self, event):
        if self.etat == "normal" and self.commande:
            self.commande()

    def desactiver(self, texte=None):
        self.etat = "desactive"
        self.itemconfig(self.forme, fill=self.couleur_desactive)
        self.itemconfig(self.texte_id, fill=TEXTE_ATTENUE)
        self.config(cursor="")
        if texte:
            self.itemconfig(self.texte_id, text=texte)

    def activer(self, texte=None):
        self.etat = "normal"
        self.itemconfig(self.forme, fill=self.couleur)
        self.itemconfig(self.texte_id, fill=self.couleur_texte)
        if texte:
            self.itemconfig(self.texte_id, text=texte)


def titre_avec_accent(parent, texte, couleur=VIOLET, bg=CARTE, taille=10):
    """Petit titre de section avec un point coloré devant, sans emoji."""
    ligne = tk.Frame(parent, bg=bg)
    pastille = tk.Canvas(ligne, width=8, height=8, bg=bg, highlightthickness=0)
    pastille.create_oval(0, 0, 8, 8, fill=couleur, outline="")
    pastille.pack(side="left", padx=(0, 8))
    tk.Label(ligne, text=texte, font=("Segoe UI", taille, "bold"),
             bg=bg, fg=TEXTE).pack(side="left")
    return ligne


class CompresseurApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Compresseur de dossiers")
        self.root.geometry("660x560")
        self.root.minsize(440, 320)
        self.root.resizable(True, True)
        self.root.configure(bg=NOIR)

        self.dossier_parent = tk.StringVar()
        self.extension_sortie = tk.StringVar(value="zip")
        self.ecraser_existant = tk.BooleanVar(value=False)

        # Liste des noms de dossiers actuellement retenus pour la compression
        self.dossiers_actifs = []

        self._preparer_style()
        self._build_scroll_container()
        self._build_ui()

    # ---------- Style ttk (progress bar) ----------
    def _preparer_style(self):
        self.style = ttk.Style()
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass
        self.style.configure(
            "Amoled.Horizontal.TProgressbar",
            troughcolor=CARTE_ALT,
            background=VIOLET,
            bordercolor=CARTE_ALT,
            lightcolor=VIOLET,
            darkcolor=VIOLET,
            thickness=8,
        )

    # ---------- Conteneur scrollable ----------
    def _build_scroll_container(self):
        """Crée un canvas scrollable pour que tout le contenu reste accessible
        même si la fenêtre est plus petite que le contenu."""
        canvas = tk.Canvas(self.root, bg=NOIR, highlightthickness=0)
        scrollbar_v = tk.Scrollbar(
            self.root, orient="vertical", command=canvas.yview,
            bg=CARTE, troughcolor=NOIR, activebackground=VIOLET,
            highlightthickness=0, relief="flat", elementborderwidth=0
        )
        self.container = tk.Frame(canvas, bg=NOIR)

        self.container.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas_window = canvas.create_window((0, 0), window=self.container, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar_v.set)

        # Le contenu suit la largeur du canvas
        def _resize_container(event):
            canvas.itemconfig(canvas_window, width=event.width)
        canvas.bind("<Configure>", _resize_container)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar_v.pack(side="right", fill="y")

        # Scroll à la molette de la souris (Windows/Mac)
        def _scroll_molette(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", _scroll_molette)

    # ---------- UI ----------
    def _build_ui(self):
        # --- En-tête ---
        entete = tk.Frame(self.container, bg=NOIR)
        entete.pack(fill="x", pady=(28, 4))

        badge = tk.Canvas(entete, width=10, height=10, bg=NOIR, highlightthickness=0)
        pts = points_rectangle_arrondi(0, 0, 10, 10, 3)
        badge.create_polygon(pts, smooth=True, fill=VIOLET, outline="")
        badge.pack(side="left", padx=(20, 8))

        tk.Label(
            entete, text="Compresseur de dossiers",
            font=("Segoe UI", 17, "bold"), bg=NOIR, fg=TEXTE
        ).pack(side="left")

        subtitle = tk.Label(
            self.container,
            text="Chaque sous-dossier devient une archive séparée",
            font=("Segoe UI", 9), bg=NOIR, fg=TEXTE_ATTENUE
        )
        subtitle.pack(anchor="w", padx=22, pady=(0, 18))

        # --- Sélection dossier parent ---
        frame_dossier = tk.Frame(self.container, bg=CARTE, padx=18, pady=16,
                                 highlightthickness=1, highlightbackground=BORDURE)
        frame_dossier.pack(fill="x", padx=20, pady=6)

        titre_avec_accent(frame_dossier, "Dossier parent", VIOLET, CARTE).pack(anchor="w")

        chemin_frame = tk.Frame(frame_dossier, bg=CARTE)
        chemin_frame.pack(fill="x", pady=(10, 0))

        entry_chemin = tk.Entry(chemin_frame, textvariable=self.dossier_parent,
                                font=("Segoe UI", 9), bg=CARTE_ALT, fg=TEXTE,
                                insertbackground=TEXTE, relief="flat",
                                highlightthickness=1, highlightbackground=BORDURE,
                                highlightcolor=VIOLET)
        entry_chemin.pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 10))

        BoutonArrondi(
            chemin_frame, "Parcourir", self.choisir_dossier,
            couleur=VIOLET, couleur_survol=VIOLET_CLAIR, largeur=120, hauteur=38,
            bg_parent=CARTE
        ).pack(side="right")

        # --- Liste des dossiers détectés ---
        frame_liste = tk.Frame(self.container, bg=CARTE, padx=18, pady=16,
                               highlightthickness=1, highlightbackground=BORDURE)
        frame_liste.pack(fill="both", expand=True, padx=20, pady=6)

        entete_liste = tk.Frame(frame_liste, bg=CARTE)
        entete_liste.pack(fill="x")

        titre_avec_accent(entete_liste, "Dossiers à compresser", ROSE, CARTE).pack(side="left")

        self.label_compteur = tk.Label(
            entete_liste, text="(0)", font=("Segoe UI", 9),
            bg=CARTE, fg=TEXTE_ATTENUE
        )
        self.label_compteur.pack(side="left", padx=(8, 0))

        list_container = tk.Frame(frame_liste, bg=CARTE)
        list_container.pack(fill="both", expand=True, pady=(10, 10))

        scrollbar = tk.Scrollbar(
            list_container, bg=CARTE, troughcolor=NOIR, activebackground=VIOLET,
            highlightthickness=0, relief="flat", elementborderwidth=0
        )
        scrollbar.pack(side="right", fill="y")

        self.listbox = tk.Listbox(
            list_container, bg=CARTE_ALT, fg=TEXTE, font=("Segoe UI", 9),
            selectmode="extended", relief="flat", highlightthickness=0,
            selectbackground=VIOLET, selectforeground="#ffffff",
            yscrollcommand=scrollbar.set, height=10, activestyle="none"
        )
        self.listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.listbox.yview)

        # Boutons pour gérer la liste
        boutons_liste = tk.Frame(frame_liste, bg=CARTE)
        boutons_liste.pack(fill="x")

        BoutonArrondi(
            boutons_liste, "Retirer la sélection", self.retirer_selection,
            couleur=GRIS_BOUTON, couleur_survol=GRIS_BOUTON_SURVOL,
            couleur_texte=ROUGE, largeur=180, hauteur=38, bg_parent=CARTE
        ).pack(side="left")

        BoutonArrondi(
            boutons_liste, "Recharger le dossier", self.rafraichir_liste,
            couleur=GRIS_BOUTON, couleur_survol=GRIS_BOUTON_SURVOL,
            couleur_texte=TEXTE, largeur=180, hauteur=38, bg_parent=CARTE
        ).pack(side="left", padx=(10, 0))

        # --- Options ---
        frame_options = tk.Frame(self.container, bg=CARTE, padx=18, pady=16,
                                 highlightthickness=1, highlightbackground=BORDURE)
        frame_options.pack(fill="x", padx=20, pady=6)

        titre_avec_accent(frame_options, "Options", ORANGE, CARTE).pack(anchor="w")

        opts_row = tk.Frame(frame_options, bg=CARTE)
        opts_row.pack(fill="x", pady=(10, 0))

        tk.Label(opts_row, text="Extension de sortie", font=("Segoe UI", 9),
                 bg=CARTE, fg=TEXTE_ATTENUE).pack(side="left")

        entry_extension = tk.Entry(
            opts_row, textvariable=self.extension_sortie,
            font=("Segoe UI", 9), bg=CARTE_ALT, fg=TEXTE,
            insertbackground=TEXTE, relief="flat", width=10,
            highlightthickness=1, highlightbackground=BORDURE, highlightcolor=VIOLET
        )
        entry_extension.pack(side="left", padx=(10, 10), ipady=5)

        tk.Label(opts_row, text="ex. zip, cbz, cbr, 7z", font=("Segoe UI", 8),
                 bg=CARTE, fg=TEXTE_ATTENUE).pack(side="left")

        check_ecraser = tk.Checkbutton(
            frame_options, text="Écraser les archives existantes",
            variable=self.ecraser_existant, bg=CARTE, fg=TEXTE,
            selectcolor=CARTE_ALT, activebackground=CARTE,
            font=("Segoe UI", 9), activeforeground=TEXTE,
            highlightthickness=0, bd=0
        )
        check_ecraser.pack(anchor="w", pady=(12, 0))

        note = tk.Label(
            frame_options,
            text="La compression utilise le format ZIP en interne, puis le fichier\n"
                 "est renommé avec l'extension choisie ci-dessus.",
            font=("Segoe UI", 8), bg=CARTE, fg=TEXTE_ATTENUE, justify="left"
        )
        note.pack(anchor="w", pady=(10, 0))

        # --- Barre de progression ---
        self.progress = ttk.Progressbar(
            self.container, orient="horizontal", mode="determinate",
            style="Amoled.Horizontal.TProgressbar"
        )
        self.progress.pack(fill="x", padx=20, pady=(16, 6))

        self.label_statut = tk.Label(
            self.container, text="Prêt", font=("Segoe UI", 9),
            bg=NOIR, fg=TEXTE_ATTENUE
        )
        self.label_statut.pack()

        # --- Bouton lancer ---
        self.btn_lancer = BoutonArrondi(
            self.container, "Compresser les dossiers listés", self.lancer_compression,
            couleur=ROSE, couleur_survol=VIOLET_CLAIR, couleur_texte="#ffffff",
            largeur=280, hauteur=48, rayon=14,
            police=("Segoe UI", 11, "bold"), bg_parent=NOIR
        )
        self.btn_lancer.pack(pady=18)

    # ---------- Logique liste ----------
    def choisir_dossier(self):
        chemin = filedialog.askdirectory(title="Choisir le dossier parent")
        if chemin:
            self.dossier_parent.set(chemin)
            self.rafraichir_liste()

    def rafraichir_liste(self):
        """Recharge la liste complète des sous-dossiers depuis le disque."""
        chemin = self.dossier_parent.get()
        if not chemin or not os.path.isdir(chemin):
            return

        self.dossiers_actifs = sorted(
            d for d in os.listdir(chemin)
            if os.path.isdir(os.path.join(chemin, d))
        )
        self._maj_affichage_liste()

    def retirer_selection(self):
        """Retire les dossiers sélectionnés de la liste (ils ne seront pas compressés)."""
        selection = self.listbox.curselection()
        if not selection:
            return

        noms_a_retirer = {self.listbox.get(i).strip() for i in selection}
        self.dossiers_actifs = [d for d in self.dossiers_actifs if d not in noms_a_retirer]
        self._maj_affichage_liste()

    def _maj_affichage_liste(self):
        self.listbox.delete(0, "end")
        if not self.dossiers_actifs:
            self.listbox.insert("end", "  Aucun dossier dans la liste")
            self.listbox.itemconfig(0, fg=TEXTE_ATTENUE)
        else:
            for d in self.dossiers_actifs:
                self.listbox.insert("end", f"  {d}")
        self.label_compteur.config(text=f"({len(self.dossiers_actifs)})")

    # ---------- Logique compression ----------
    def lancer_compression(self):
        chemin = self.dossier_parent.get()
        if not chemin or not os.path.isdir(chemin):
            messagebox.showerror("Erreur", "Choisis d'abord un dossier parent valide.")
            return

        if not self.dossiers_actifs:
            messagebox.showinfo("Info", "La liste des dossiers à compresser est vide.")
            return

        extension = self.extension_sortie.get().strip().lstrip(".")
        if not extension:
            messagebox.showerror("Erreur", "Indique une extension de sortie (ex: zip, cbz, cbr...).")
            return

        self.btn_lancer.desactiver("Compression en cours...")
        thread = threading.Thread(
            target=self._compresser_thread,
            args=(chemin, list(self.dossiers_actifs), extension),
            daemon=True
        )
        thread.start()

    def _compresser_thread(self, chemin, dossiers, extension):
        ecraser = self.ecraser_existant.get()

        total = len(dossiers)
        self.progress["maximum"] = total
        self.progress["value"] = 0

        reussites, erreurs, ignores = 0, 0, 0

        for i, nom_dossier in enumerate(dossiers, start=1):
            chemin_dossier = os.path.join(chemin, nom_dossier)
            chemin_base = os.path.join(chemin, nom_dossier)
            chemin_natif_zip = chemin_base + ".zip"
            chemin_final = f"{chemin_base}.{extension}"

            self._maj_statut(f"Compression de : {nom_dossier} ({i}/{total})")

            if os.path.exists(chemin_final) and not ecraser:
                ignores += 1
                self._maj_progress(i)
                continue

            try:
                shutil.make_archive(chemin_base, "zip", chemin_dossier)

                if extension.lower() != "zip":
                    if os.path.exists(chemin_final):
                        os.remove(chemin_final)
                    os.rename(chemin_natif_zip, chemin_final)

                reussites += 1
            except Exception as e:
                erreurs += 1
                print(f"Erreur sur {nom_dossier} : {e}")

            self._maj_progress(i)

        self._terminer(reussites, erreurs, ignores)

    def _maj_progress(self, valeur):
        self.root.after(0, lambda: self.progress.config(value=valeur))

    def _maj_statut(self, texte):
        self.root.after(0, lambda: self.label_statut.config(text=texte))

    def _terminer(self, reussites, erreurs, ignores):
        def afficher():
            self.btn_lancer.activer("Compresser les dossiers listés")
            self.label_statut.config(text="Terminé")
            message = f"{reussites} archive(s) créée(s)."
            if ignores:
                message += f"\n{ignores} ignorée(s) (déjà existante(s))."
            if erreurs:
                message += f"\n{erreurs} erreur(s) rencontrée(s)."
            messagebox.showinfo("Compression terminée", message)

        self.root.after(0, afficher)


if __name__ == "__main__":
    root = tk.Tk()
    app = CompresseurApp(root)
    root.mainloop()
