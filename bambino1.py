import streamlit as st
from oauth2client.service_account import ServiceAccountCredentials
import gspread
import base64

#==================================ARRIERE-PLAN=====================================

with open("bambinn.jpg", "rb") as f:
    encoded = base64.b64encode(f.read()).decode()

st.markdown(
    f"""
    <style>
    .stApp {{
        background-image: url("data:image/jpg;base64,{encoded}");
        background-size: cover;
        background-position: center;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

#===================================PROGRAMME=======================================

st.title("LYCEE PRIVE BAMBINO ANTALAHA")
st.header("📚 L'INFORMATION DES ELEVES")

@st.cache_resource
def get_sheet():
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds_dict = dict(st.secrets["gcp_service_account"])
    creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
    client = gspread.authorize(creds)
    return client.open("Bambino").sheet1

sheet = get_sheet()

COLUMNS = ["Nom", "Prénoms", "Date et lieu de naissance", "Fils/Fille de", "Et de", "Immatricule", "Année d'entrée au Bambino", "Classe d'entrée au Bambino"]

def charger():
    try:
        data = sheet.get_all_records()
    except:
        return {}
    eleve = {}
    for row in data:
        nom = str(row.get("Nom", "")).strip()
        if nom:
            eleve[nom] = {k: str(row.get(k, "")) for k in COLUMNS if k != "Nom"}
    return eleve

def sauvegarder():
    sheet.clear()
    sheet.append_row(COLUMNS)
    for nom, infos in st.session_state.eleve.items():
        sheet.append_row([nom] + [infos.get(k, "") for k in COLUMNS if k != "Nom"])

if "eleve" not in st.session_state:
    st.session_state.eleve = charger()



#=============================AJOUT D'UN NOUVEl ELEVE======================================

st.header("➕ Ajouter un nouvel élève")

with st.form("ajout", clear_on_submit=True):
     
     col1, col2 = st.columns(2)
     with col1:
          nom = st.text_input("Nom *")
     with col2:
          prenom = st.text_input("Prénoms *")
     
     naissance = st.text_input("Date et lieu de naissance (ex: 23 Juin 2000 à Antalaha)")
     
     col3, col4 = st.columns(2)
     with col3:
          enfant_de = st.text_input("Fils/Fille de")
     with col4:
          enfant = st.text_input("Et de")

     immatricule = st.text_input("Immatricule")

     col5, col6 = st.columns(2)
     with col5:
          entree = st.text_input("Année d'entrée au Bambino")
     with col6:
          entree_classe = st.text_input("Classe d'entrée au Bambino")

     bouton_ajouter = st.form_submit_button("Ajouter l'élève")
     
     if bouton_ajouter:
        if nom == "" or prenom == "":
           st.error("Veuillez entrer le Nom et le Prénom de l'élève !")
        else:
             nom_complet = nom + " " + prenom
             if nom_complet in st.session_state.eleve:
                st.warning("Cet élève existe déjà !")
             else:
                  st.session_state.eleve[nom_complet] = {
                                                         "Nom" : nom,
                                                         "Prénoms" : prenom,
                                                         "Date et lieu de naissance" : naissance,
                                                         "Fils/Fille de" : enfant_de,
                                                         "Et de" : enfant,
                                                         "Immatricule" : immatricule,
                                                         "Année d'entrée au Bambino" : entree,
                                                         "Classe d'entrée au Bambino" : entree_classe }
                  sauvegarder()
                  st.success(f"{nom_complet} ajouté ✅!")

#======================================CHERCHER UN ELEVE====================================================

st.header("🔍 Rechercher un élève")

recherche = st.text_input("Veuillez entrer le nom ou le prénom de l'élève à chercher...").lower()

if recherche:
   trouves = []
   for n, infos in st.session_state.eleve.items():
       nom_complet = n + " " + infos.get("Prénoms", "")
       if recherche.lower() in nom_complet.lower():
          trouves.append(n)

   if trouves:
      for nom_trouves in trouves:
          infos = st.session_state.eleve[nom_trouves]
          nom_complet = nom_trouves + " " + infos.get("Prénoms", "")
          st.success(nom_complet.strip())
          st.markdown(f"<span style='color:grey'>**-Nom:**</span>  {nom_trouves}", unsafe_allow_html=True)

          for key, val in infos.items():
              st.markdown(f"<span style='color:grey'>**-{key}:**</span> {val}", unsafe_allow_html=True)

          if st.button(f"🚮 Supprimer", key=f"del_{nom_trouves}"):
             del st.session_state.eleve[nom_trouves]
             sauvegarder()
             st.success(f"{nom_trouves} supprimé de la liste!")
             
   else:
        st.error("Aucun élève trouvé")

else:
     st.header(f"📋 Tous les élèves ({len(st.session_state.eleve)})")

     for nom_eleve, infos in st.session_state.eleve.items():
         nom_affichage = infos.get("Nom", nom_eleve).strip()
         prenoms = infos.get("Prénoms", "").strip()
         nom_complet = nom_affichage + " " + prenoms
         if prenoms and prenoms.lower() not in nom_affichage.lower():
            new_affichage = f"{nom_affichage} {prenoms}"
         
         with st.expander(f"👤 {nom_complet}"): 
              st.markdown(f"<span style='color:grey'>**-Nom:**</span>  {nom_affichage}", unsafe_allow_html=True)
              for k, val in infos.items():
                  st.markdown(f"<span style='color:grey'>**-{k}:**</span> {val}", unsafe_allow_html=True)


              if st.button(f"🚮 Supprimer", key=f"del2_{nom_eleve}"):
                 del st.session_state.eleve[nom_eleve]
                 sauvegarder()
                 st.rerun()


   
                  
