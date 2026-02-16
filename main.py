from kivymd.app import MDApp
from kivy.lang import Builder
from kivy.uix.screenmanager import Screen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.progressbar import MDProgressBar
from kivymd.uix.dialog import MDDialog
from kivymd.uix.textfield import MDTextField
from kivy.uix.spinner import Spinner
from kivy.metrics import dp
from kivymd.uix.tab import MDTabsBase
from kivy.uix.modalview import ModalView
from kivy.uix.boxlayout import BoxLayout
from database import Database
from kivymd.uix.snackbar import Snackbar
from kivy.lang import Builder
from kivymd.app import MDApp

from kivymd.uix.button import MDFlatButton
from kivymd.uix.list import OneLineListItem
from kivymd.uix.scrollview import MDScrollView
import sqlite3
from kivymd.uix.dialog import MDDialog
from kivymd.uix.list import OneLineListItem
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDFlatButton



db = Database()


# ✅ Classe pour les onglets
class Tab(MDBoxLayout, MDTabsBase):
    """Conteneur pour chaque onglet"""
    pass


# ---------------- LOGIN SCREEN ----------------
class LoginScreen(Screen):
    
 def do_login(self, username, password):
    role = db.verify_user(username.strip(), password.strip())
    app = MDApp.get_running_app()

    if role == "DP":
        self.manager.current = "dp_screen"

    elif role == "Formateur":
        # 🔹 اجلب اسم المدرّب الحقيقي من قاعدة البيانات
        c = db.conn.cursor()
        c.execute("SELECT nom FROM formateurs LIMIT 1")
        row = c.fetchone()
        if row:
            app.current_formateur = row["nom"]
        else:
            app.current_formateur = "Jean Dupont"

        print(f"✅ Formateur connecté: {app.current_formateur}")
        self.manager.current = "formateur_screen"

    else:
        self.ids.msg.text = "⚠️ اسم المستخدم أو كلمة المرور غير صحيحة"


# ---------------- DIRECTEUR PÉDAGOGIQUE SCREEN ----------------
class DPScreen(Screen):
    dialog = None

    def on_pre_enter(self):
        self.refresh_stagiaires()
        self.refresh_groupes()
        self.refresh_formateurs()

    # ---------- STAGIAIRES ----------
    def refresh_stagiaires(self):
        container = self.ids.liste_stagiaires
        container.clear_widgets()
        stagiaires = db.get_stagiaires()

        for s in stagiaires:
            card = MDCard(
                orientation="horizontal",
                size_hint_y=None,
                height=dp(80),
                padding=dp(15),
                spacing=dp(10),
                md_bg_color=(0.15, 0.15, 0.15, 1),
                radius=[15, 15, 15, 15],
            )

            info_box = MDBoxLayout(orientation="vertical", spacing=3)
            info_box.add_widget(MDLabel(text=f"{s['nom']} {s['prenom']}", bold=True,
                                        theme_text_color="Custom", text_color=(1, 1, 1, 1)))
            info_box.add_widget(MDLabel(text=f"Groupe: {s['groupe_nom']}", theme_text_color="Hint"))

            btns = MDBoxLayout(spacing=10, size_hint_x=None, width=dp(200))
            btns.add_widget(MDRaisedButton(text="Modifier", md_bg_color=(0, 0.4, 0.7, 1),
                                           on_release=lambda x, sid=s["id"]: self.modifier_stagiaire(sid)))
            btns.add_widget(MDRaisedButton(text="Supprimer", md_bg_color=(0.6, 0, 0, 1),
                                           on_release=lambda x, sid=s["id"]: self.supprimer_stagiaire(sid)))

            card.add_widget(info_box)
            card.add_widget(btns)
            container.add_widget(card)
            
            
    # ---------- FILTRAGE PAR FILIÈRE ----------
    def filtrer_stagiaires_popup(self):
        """Fenêtre de filtre par groupe/filière"""
        groupes = [g["nom"] for g in db.list_groupes()]
        layout = BoxLayout(orientation="vertical", spacing=15, padding=20)
        self.filtre_spinner = Spinner(
            text="Choisir une filière",
            values=groupes, size_hint_y=None, height=dp(50)
        )

        btn_box = BoxLayout(orientation="horizontal", spacing=10, size_hint_y=None, height=dp(50))
        btn_box.add_widget(MDFlatButton(text="Annuler", on_release=lambda x: self.filter_popup.dismiss()))
        btn_box.add_widget(MDRaisedButton(text="Filtrer", md_bg_color=(0.2, 0.5, 0.2, 1),
                                          on_release=lambda x: self.filtrer_stagiaires()))

        layout.add_widget(MDLabel(text="Filtrer les stagiaires par groupe", halign="center", bold=True))
        layout.add_widget(self.filtre_spinner)
        layout.add_widget(btn_box)

        self.filter_popup = ModalView(size_hint=(0.5, 0.5), background_color=(0, 0, 0, 0.7))
        self.filter_popup.add_widget(layout)
        self.filter_popup.open()

    def filtrer_stagiaires(self):
        groupe_nom = self.filtre_spinner.text.strip()
        self.filter_popup.dismiss()
        if not groupe_nom or groupe_nom == "Choisir une filière":
            self.refresh_stagiaires()
            return

        stagiaires = [s for s in db.get_stagiaires() if s["groupe_nom"] == groupe_nom]
        container = self.ids.liste_stagiaires
        container.clear_widgets()

        for s in stagiaires:
            card = MDCard(
                orientation="horizontal",
                size_hint_y=None,
                height=dp(80),
                padding=dp(15),
                spacing=dp(10),
                md_bg_color=(0.15, 0.15, 0.15, 1),
                radius=[15, 15, 15, 15],
            )

            info_box = MDBoxLayout(orientation="vertical", spacing=3)
            info_box.add_widget(MDLabel(text=f"{s['nom']} {s['prenom']}", bold=True,
                                        theme_text_color="Custom", text_color=(1, 1, 1, 1)))
            info_box.add_widget(MDLabel(text=f"Groupe: {s['groupe_nom']}", theme_text_color="Hint"))

            btns = MDBoxLayout(spacing=10, size_hint_x=None, width=dp(200))
            btns.add_widget(MDRaisedButton(text="Modifier", md_bg_color=(0, 0.4, 0.7, 1),
                                           on_release=lambda x, sid=s["id"]: self.modifier_stagiaire(sid)))
            btns.add_widget(MDRaisedButton(text="Supprimer", md_bg_color=(0.6, 0, 0, 1),
                                           on_release=lambda x, sid=s["id"]: self.supprimer_stagiaire(sid)))

            card.add_widget(info_box)
            card.add_widget(btns)
            container.add_widget(card)

    def ajouter_stagiaire_popup(self):
        """Afficher une fenêtre modale stable pour ajouter un stagiaire"""
        groupes = [g["nom"] for g in db.list_groupes()]

        layout = BoxLayout(orientation="vertical", spacing=15, padding=20)

        self.nom_input = MDTextField(hint_text="Nom", mode="rectangle", size_hint_y=None, height=dp(50))
        self.prenom_input = MDTextField(hint_text="Prénom", mode="rectangle", size_hint_y=None, height=dp(50))
        self.groupe_spinner = Spinner(
            text="Choisir un groupe",
            values=groupes,
            size_hint_y=None,
            height=dp(50)
        )

        btn_box = BoxLayout(orientation="horizontal", spacing=10, size_hint_y=None, height=dp(50))
        btn_box.add_widget(MDFlatButton(text="Annuler", on_release=lambda x: self.add_popup.dismiss()))
        btn_box.add_widget(MDRaisedButton(text="Ajouter", md_bg_color=(0, 0.4, 0.7, 1),
                                          on_release=lambda x: self.save_stagiaire()))

        layout.add_widget(MDLabel(text="Ajouter un stagiaire", halign="center", bold=True))
        layout.add_widget(self.nom_input)
        layout.add_widget(self.prenom_input)
        layout.add_widget(self.groupe_spinner)
        layout.add_widget(btn_box)

        self.add_popup = ModalView(size_hint=(0.6, 0.6), background_color=(0, 0, 0, 0.7))
        self.add_popup.add_widget(layout)
        self.add_popup.open()

    def save_stagiaire(self):
        """Enregistrer le stagiaire depuis la fenêtre modale"""
        nom = self.nom_input.text.strip()
        prenom = self.prenom_input.text.strip()
        groupe = self.groupe_spinner.text.strip()

        if not nom or not prenom or groupe == "Choisir un groupe":
            return

        count = db.count_stagiaires_in_groupe(groupe)
        if count >= 20:
            self.add_popup.dismiss()
            dialog = MDDialog(
                title="Erreur",
                text=f"❌ Le groupe {groupe} a déjà 20 stagiaires !",
                buttons=[MDFlatButton(text="OK", on_release=lambda x: dialog.dismiss())]
            )
            dialog.open()
            return

        db.add_stagiaire(nom, prenom, groupe)
        self.add_popup.dismiss()

        # ✅ Met à jour les deux vues
        self.refresh_stagiaires()
        self.refresh_groupes()


    def modifier_stagiaire(self, stagiaire_id):
        """Ouvre une fenêtre stable pour modifier un stagiaire"""
        stagiaire = db.get_stagiaire_by_id(stagiaire_id)
        if not stagiaire:
            return

        groupes = [g["nom"] for g in db.list_groupes()]

        self.nom_input = MDTextField(text=stagiaire["nom"], hint_text="Nom",
                                     mode="rectangle", size_hint_y=None, height=dp(50))
        self.prenom_input = MDTextField(text=stagiaire["prenom"], hint_text="Prénom",
                                        mode="rectangle", size_hint_y=None, height=dp(50))
        self.groupe_spinner = Spinner(
            text=stagiaire["groupe_nom"] if stagiaire["groupe_nom"] else "Choisir un groupe",
            values=groupes,
            size_hint_y=None,
            height=dp(50)
        )

        btn_box = BoxLayout(orientation="horizontal", spacing=10, size_hint_y=None, height=dp(50))
        btn_box.add_widget(MDFlatButton(text="Annuler", on_release=lambda x: self.edit_popup.dismiss()))
        btn_box.add_widget(MDRaisedButton(text="Enregistrer", md_bg_color=(0, 0.4, 0.7, 1),
                                          on_release=lambda x: self.save_modification(stagiaire_id)))

        layout = BoxLayout(orientation="vertical", spacing=15, padding=20)
        layout.add_widget(MDLabel(text="Modifier un stagiaire", halign="center", bold=True))
        layout.add_widget(self.nom_input)
        layout.add_widget(self.prenom_input)
        layout.add_widget(self.groupe_spinner)
        layout.add_widget(btn_box)

        self.edit_popup = ModalView(size_hint=(0.6, 0.6), background_color=(0, 0, 0, 0.7))
        self.edit_popup.add_widget(layout)
        self.edit_popup.open()

    def save_modification(self, stagiaire_id):
        """Sauvegarder les changements du stagiaire"""
        nom = self.nom_input.text.strip()
        prenom = self.prenom_input.text.strip()
        groupe = self.groupe_spinner.text.strip()

        if not nom or not prenom or groupe == "Choisir un groupe":
            return

        db.update_stagiaire(stagiaire_id, nom, prenom, groupe)
        self.edit_popup.dismiss()

        # ✅ Met à jour les deux vues
        self.refresh_stagiaires()
        self.refresh_groupes()


    def supprimer_stagiaire(self, stagiaire_id):
        db.delete_stagiaire(stagiaire_id)
        self.refresh_stagiaires()
        self.refresh_groupes()  # ✅ compteur mis à jour
        
        
        
        
        
        
        


    # ---------- GROUPES ----------
    def refresh_groupes(self):
        container = self.ids.liste_groupes
        container.clear_widgets()
        groupes = db.list_groupes()

        for g in groupes:
            nom = g["nom"]
            count = db.count_stagiaires_in_groupe(nom)
            pourcentage = (count / 20) * 100
            color = (0, 0.8, 0, 1) if count < 15 else (1, 0.6, 0, 1) if count < 20 else (1, 0, 0, 1)

            box = MDBoxLayout(orientation="horizontal", padding=10, spacing=20, adaptive_height=True)
            box.add_widget(MDLabel(text=nom, bold=True))
            box.add_widget(MDLabel(text=f"Stagiaires: {count}/20"))
            bar = MDProgressBar(value=pourcentage, color=color, size_hint_x=0.5)
            box.add_widget(bar)
            container.add_widget(box)

    # ---------- FORMATEURS ----------
        # ---------- FORMATEURS ----------
        # ---------- FORMATEURS ----------
    def refresh_formateurs(self):
        container = self.ids.liste_formateurs
        container.clear_widgets()
        formateurs = db.get_formateurs()

        for f in formateurs:
            box = MDBoxLayout(orientation="horizontal", padding=10, spacing=20, adaptive_height=True)
            box.add_widget(MDLabel(text=f["nom"]))
            box.add_widget(MDLabel(text=f["email"]))
            btn_affecter = MDRaisedButton(
                text="Affecter",
                md_bg_color=(0, 0.4, 0.7, 1),
                on_release=lambda x, fid=f["id"]: self.affecter_formateur(fid)
            )
            box.add_widget(btn_affecter)
            container.add_widget(box)

    def affecter_formateur(self, formateur_id):
        """Ouvre une fenêtre pour affecter le formateur à un module et un groupe"""
        groupes = [g["nom"] for g in db.list_groupes()]
        modules = [m["nom"] for m in db.list_modules()]

        layout = BoxLayout(orientation="vertical", spacing=15, padding=20)

        self.groupe_spinner = Spinner(
            text="Choisir un groupe",
            values=groupes,
            size_hint_y=None,
            height=dp(50)
        )
        self.module_spinner = Spinner(
            text="Choisir un module",
            values=modules,
            size_hint_y=None,
            height=dp(50)
        )

        btn_box = BoxLayout(orientation="horizontal", spacing=10, size_hint_y=None, height=dp(50))
        btn_box.add_widget(MDFlatButton(text="Annuler", on_release=lambda x: self.affect_popup.dismiss()))
        btn_box.add_widget(MDRaisedButton(
            text="Valider",
            md_bg_color=(0, 0.4, 0.7, 1),
            on_release=lambda x: self.save_affectation(formateur_id)
        ))

        layout.add_widget(MDLabel(text="Affecter un formateur", halign="center", bold=True))
        layout.add_widget(self.groupe_spinner)
        layout.add_widget(self.module_spinner)
        layout.add_widget(btn_box)

        self.affect_popup = ModalView(size_hint=(0.6, 0.6), background_color=(0, 0, 0, 0.7))
        self.affect_popup.add_widget(layout)
        self.affect_popup.open()

    def save_affectation(self, formateur_id):
        """Sauvegarde l’affectation du formateur"""
        groupe = self.groupe_spinner.text.strip()
        module = self.module_spinner.text.strip()

        if groupe == "Choisir un groupe" or module == "Choisir un module":
            return

        db.affecter_formateur(formateur_id, groupe, module)
        self.affect_popup.dismiss()

        dialog = MDDialog(
            title=" Affectation réussie",
            text=f"Le formateur a été affecté au groupe {groupe} pour le module {module}.",
            buttons=[MDFlatButton(text="OK", on_release=lambda x: dialog.dismiss())]
        )
        dialog.open()


    def ajouter_formateur_popup(self):
        """Fenêtre d'ajout d'un formateur"""
        layout = BoxLayout(orientation="vertical", spacing=15, padding=20)

        self.nom_formateur = MDTextField(hint_text="Nom", mode="rectangle", size_hint_y=None, height=dp(50))
        self.email_formateur = MDTextField(hint_text="Email", mode="rectangle", size_hint_y=None, height=dp(50))
        self.specialite_formateur = MDTextField(hint_text="Spécialité", mode="rectangle", size_hint_y=None, height=dp(50))

        btn_box = BoxLayout(orientation="horizontal", spacing=10, size_hint_y=None, height=dp(50))
        btn_box.add_widget(MDFlatButton(text="Annuler", on_release=lambda x: self.add_formateur_popup.dismiss()))
        btn_box.add_widget(MDRaisedButton(
            text="Ajouter",
            md_bg_color=(0, 0.4, 0.7, 1),
            on_release=lambda x: self.save_formateur()
        ))

        layout.add_widget(MDLabel(text="Ajouter un formateur", halign="center", bold=True))
        layout.add_widget(self.nom_formateur)
        layout.add_widget(self.email_formateur)
        layout.add_widget(self.specialite_formateur)
        layout.add_widget(btn_box)

        self.add_formateur_popup = ModalView(size_hint=(0.6, 0.6), background_color=(0, 0, 0, 0.7))
        self.add_formateur_popup.add_widget(layout)
        self.add_formateur_popup.open()

    def save_formateur(self):
        """Sauvegarde le formateur"""
        nom = self.nom_formateur.text.strip()
        email = self.email_formateur.text.strip()
        specialite = self.specialite_formateur.text.strip()

        if not nom or not email:
            return

        # Enregistre dans la base
        db.add_formateur(nom, email, specialite)  # ⚠️ Ajoute cette méthode à ta classe Database
        self.add_formateur_popup.dismiss()
        self.refresh_formateurs()

# ---------------- FORMATEUR SCREEN ----------------
class FormateurScreen(Screen):
    def on_pre_enter(self):
        formateur_name = getattr(MDApp.get_running_app(), "current_formateur", "Formateur")
        if "formateur_nom" in self.ids:
            self.ids.formateur_nom.text = f"Bienvenue {formateur_name}!"

        modules_count = len(db.list_modules())
        groupes_count = len(db.list_groupes())
        notes_count = 15  # Exemple statique
        if "stats_label" in self.ids:
            self.ids.stats_label.text = (
                f"Statistiques :\n"
                f"• Modules affectés : {modules_count}\n"
                f"• Groupes à charge : {groupes_count}\n"
                f"• Notes à saisir : {notes_count}"
            )

    def afficher_stagiaires(self):
        """Récupère les stagiaires selon affectations du formateur et ouvre la page de saisie"""
        try:
            formateur_name = getattr(MDApp.get_running_app(), "current_formateur", "Formateur")
            groupe_nom = ""
            module_nom = ""

            # اختبر وجود الحقول في الـ KV
            if "groupe_field" in self.ids:
                groupe_nom = self.ids.groupe_field.text.strip()
            if "module_field" in self.ids:
                module_nom = self.ids.module_field.text.strip()

            stagiaires = db.get_stagiaires_for_affectation(formateur_name, groupe_nom if groupe_nom else None, module_nom if module_nom else None)
            if not stagiaires:
                Snackbar(text="⚠️ Aucun stagiaire trouvé pour ces critères.").open()
                return

            # نجهز شاشة السaisie_notes ونعبي الملاحظات
            app = MDApp.get_running_app()
            app.root.current = "saisie_notes_screen"
            # بعد التنقل، نملأ قائمة الـ notes
            saisi_screen = app.root.get_screen("saisie_notes_screen")
            notes_list = saisi_screen.ids.notes_list
            notes_list.clear_widgets()

            for s in stagiaires:
                # بطاقة لكل متدرّب
                card = MDCard(orientation="vertical", padding=12, spacing=8, size_hint_y=None, height=dp(160), md_bg_color=(0.15,0.15,0.15,1), radius=[12])
                # header اسم المتدرّب
                header = MDLabel(text=f"[b]{s['stagiaire']}[/b]  -  [i]{s['groupe']} / {s['module']}[/i]", markup=True, halign="left")
                # حقول الدرجات
                fields = MDBoxLayout(orientation="horizontal", spacing=8, size_hint_y=None, height=dp(48))
                cc1 = MDTextField(hint_text="CC1", size_hint_x=0.22, input_filter="float")
                cc2 = MDTextField(hint_text="CC2", size_hint_x=0.22, input_filter="float")
                cc3 = MDTextField(hint_text="CC3", size_hint_x=0.22, input_filter="float")
                efm = MDTextField(hint_text="EFM", size_hint_x=0.22, input_filter="float")
                # نخزّن بيانات مفيدة كخاصية للـ card لكي نعرف من هو وأي موديول
                card.stagiaire = s["stagiaire"]
                card.groupe = s["groupe"]
                card.module = s["module"]
                # إضافة الحقول
                fields.add_widget(cc1)
                fields.add_widget(cc2)
                fields.add_widget(cc3)
                fields.add_widget(efm)

                # زر لحفظ هذه الملاحظة بشكل فردي (اختياري)
                btn_box = MDBoxLayout(orientation="horizontal", size_hint_y=None, height=dp(36), spacing=8)
                save_btn = MDRaisedButton(text="Enregistrer (individuel)", md_bg_color=(0,0.4,0.7,1))
                # ربط الفعل: حفظ ملاحظة هذا المتدرب فقط
                def save_one(instance_btn, card=card, cc1=cc1, cc2=cc2, cc3=cc3, efm=efm):
                    self._save_single_note(card, cc1.text.strip(), cc2.text.strip(), cc3.text.strip(), efm.text.strip())
                save_btn.bind(on_release=save_one)
                btn_box.add_widget(save_btn)

                # add widgets to card
                card.add_widget(header)
                card.add_widget(fields)
                card.add_widget(btn_box)

                # attach fields to card so that save_all can iterate
                card._field_cc1 = cc1
                card._field_cc2 = cc2
                card._field_cc3 = cc3
                card._field_efm = efm

                notes_list.add_widget(card)

        except Exception as e:
            Snackbar(text=f"⚠️ Erreur: {e}").open()

    def _save_single_note(self, card, cc1_text, cc2_text, cc3_text, efm_text):
        # Validate and save one note
        try:
            if not (cc1_text and cc2_text and cc3_text and efm_text):
                Snackbar(text="⚠️ Tous les champs sont obligatoires pour l'enregistrement individuel !").open()
                return
            cc1 = float(cc1_text); cc2 = float(cc2_text); cc3 = float(cc3_text); efm = float(efm_text)
            if not (0 <= cc1 <= 20 and 0 <= cc2 <= 20 and 0 <= cc3 <= 20 and 0 <= efm <= 20):
                raise ValueError
            moyenne_cc = (cc1 + cc2 + cc3) / 3.0
            finale = moyenne_cc * 0.25 + efm * 0.75
            # find stagiaire id and module id
            c = db.conn.cursor()
            c.execute("SELECT id FROM stagiaires WHERE nom || ' ' || prenom = ?", (card.stagiaire,))
            s = c.fetchone()
            c.execute("SELECT id FROM modules WHERE nom = ?", (card.module,))
            m = c.fetchone()
            if not s or not m:
                Snackbar(text="❌ Erreur: stagiaire ou module introuvable.").open()
                return
            db.upsert_note(s["id"], m["id"], cc1, cc2, cc3, efm, finale)
            Snackbar(text=f"✅ Note enregistrée pour {card.stagiaire}: {finale:.2f}").open()
        except ValueError:
            Snackbar(text="❌ Les notes doivent être entre 0 et 20.").open()
        except Exception as e:
            Snackbar(text=f"⚠️ Erreur: {e}").open()


class SaisieNotesScreen(Screen):
    def save_all_notes(self):
        """Parcourt toutes les cartes dans notes_list et enregistre les notes"""
        try:
            notes_list = self.ids.notes_list
            if not notes_list.children:
                Snackbar(text="⚠️ Aucune note à sauvegarder.").open()
                return

            saved_count = 0
            for card in notes_list.children[::-1]:  # children are reversed order often
                # each card possède _field_cc1/_field_cc2/_field_cc3/_field_efm et stagiaire/module
                cc1_text = getattr(card, "_field_cc1").text.strip()
                cc2_text = getattr(card, "_field_cc2").text.strip()
                cc3_text = getattr(card, "_field_cc3").text.strip()
                efm_text = getattr(card, "_field_efm").text.strip()
                if not (cc1_text and cc2_text and cc3_text and efm_text):
                    # skip incomplete lines (or you can force fail)
                    continue
                try:
                    cc1 = float(cc1_text); cc2 = float(cc2_text); cc3 = float(cc3_text); efm = float(efm_text)
                    if not (0 <= cc1 <= 20 and 0 <= cc2 <= 20 and 0 <= cc3 <= 20 and 0 <= efm <= 20):
                        continue
                except:
                    continue

                moyenne_cc = (cc1 + cc2 + cc3) / 3.0
                finale = moyenne_cc * 0.25 + efm * 0.75

                # resolve ids
                c = db.conn.cursor()
                c.execute("SELECT id FROM stagiaires WHERE nom || ' ' || prenom = ?", (card.stagiaire,))
                s = c.fetchone()
                c.execute("SELECT id FROM modules WHERE nom = ?", (card.module,))
                m = c.fetchone()
                if not s or not m:
                    continue

                db.upsert_note(s["id"], m["id"], cc1, cc2, cc3, efm, finale)
                saved_count += 1

            Snackbar(text=f"✅ {saved_count} notes enregistrées.").open()

        except Exception as e:
            Snackbar(text=f"⚠️ Erreur lors de la sauvegarde: {e}").open()
# ===================== SAISIE DES NOTES =====================



# ===================== SUIVI DES MODULES =====================
class SuiviModulesScreen(Screen):
    def on_pre_enter(self):
        """Afficher la progression des modules"""
        c = db.conn.cursor()
        c.execute("""
            SELECT m.nom, a.heures_realisees, m.heures_totales
            FROM modules m
            LEFT JOIN avancement a ON m.id = a.module_id
        """)
        rows = c.fetchall()

        if not rows:
            Snackbar(text="Aucun module trouvé.").open()
            return

        print("\n📊 Progression des modules:")
        for nom, heures, total in rows:
            total = total or 1
            progression = (heures or 0) / total * 100
            print(f" - {nom}: {progression:.1f}% ({heures or 0}h sur {total}h)")


# ===================== APP =====================
class GestionApp(MDApp):
    def build(self):
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "BlueGray"
        return Builder.load_file("app.kv")

    def logout(self):
        self.root.current = "login_screen"

    def show_notes_screen(self):
        self.root.current = "saisie_notes_screen"

    def back_to_formateur(self):
        self.root.current = "formateur_screen"


if __name__ == "__main__":
    GestionApp().run()