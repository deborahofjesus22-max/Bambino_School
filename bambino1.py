import streamlit as st
from oauth2client.service_account import ServiceAccountCredentials
import gspread
import base64

#==================================ARRIERE-PLAN=====================================

with open("bambin.jpeg", "rb") as f:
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
        nom_complet = str(row.get("Nom", "")).strip()
        if nom_complet:
            infos = {k: str(row.get(k, "")) for k in COLUMNS if k != "Nom"}
            prenom_val = str(row.get("Prénoms", "")).strip()
            nom_val = nom_complet.replace(prenom_val, "").strip() if prenom_val else nom_complet
            infos["Nom"] = nom_val
            infos["Prénoms"] = prenom_val
            eleve[nom_complet] = infos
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
          nom = st.text_input("Nom *").strip()
     with col2:
          prenom = st.text_input("Prénoms *").strip()
     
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
                  st.success(f"{nom_complet} ajouté(e) ✅!")

#======================================CHERCHER UN ELEVE====================================================

st.header("🔍 Rechercher un élève")
recherche = st.text_input("Veuillez entrer le nom ou le prénom de l'élève à chercher...").lower().strip()
if recherche:
    trouve = False
    for n, infos in list(st.session_state.eleve.items()):
        if recherche.lower() in n.lower():
            trouve = True
            st.success(n.strip())
            st.markdown(f"<span style='color:grey'>**-Nom:**</span>  {infos.get('Nom', '')}", unsafe_allow_html=True)
            st.markdown(f"<span style='color:grey'>**-Prénoms:**</span>  {infos.get('Prénoms', '')}", unsafe_allow_html=True)
            for key, val in infos.items():
                if key in ["Nom", "Prénoms"]:
                    continue
                st.markdown(f"<span style='color:grey'>**-{key}:**</span> {val}", unsafe_allow_html=True)
            if st.button(f"🚮 Supprimer", key=f"del_{n}"):
                del st.session_state.eleve[n]
                sauvegarder()
                st.success(f"{n} a été supprimé(e) de la liste!")
                
    if not trouve:      
        st.error("Aucun élève trouvé")

else:
     st.header(f"📋 Tous les élèves ({len(st.session_state.eleve)})")

     for nom_eleve, infos in st.session_state.eleve.items():
         prenoms = infos.get("Prénoms", "").strip()
         nom_val = infos.get("Nom", "").strip()
         with st.expander(f"👤 {nom_eleve}"): 
              st.markdown(f"<span style='color:grey'>**-Nom:**</span>  {nom_val}", unsafe_allow_html=True)
              st.markdown(f"<span style='color:grey'>**-Prénoms:**</span>  {prenoms}", unsafe_allow_html=True)
              for k, val in infos.items():
                  if k in ["Nom", "Prénoms"]:
                      continue
                  st.markdown(f"<span style='color:grey'>**-{k}:**</span> {val}", unsafe_allow_html=True)

              if st.button(f"🚮 Supprimer", key=f"del2_{nom_eleve}"):
                 del st.session_state.eleve[nom_eleve]
                 sauvegarder()
                 st.rerun()


   
                  
