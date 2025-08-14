import firebase_admin
import time
import google.generativeai as genai
from firebase_admin import credentials, db

#Indicquer le chemin de mes cles (FireBase et Gemini)

ma_cle_firebase = "ServiceAccountKey.json"
GEMINI_API_KEY = "AIzaSyAgavTOe3r9V7tIU94M817X8OlquO6YhWI"

#Charger mes cles

cred = credentials.Certificate(ma_cle_firebase)

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("models/gemini-1.5-flash") 

#URL de ma RealTime DataBase pour la connecter a FireBase

url_bdd = "https://friendlychat-84296-default-rtdb.firebaseio.com"

#Initialisons la base de donnees 

firebase_admin.initialize_app(cred, {'databaseURL' : url_bdd })

print("Connexion a FireBase reussie ! ")

''' Petite Application pour tester mon chat '''

# Deuxieme partie : Code python pour le ChatMail.

#Bon, ici preparons les messages

message = [
{
    "utilisateur" : "Jordas",
    "text" : " Bonjour, je suis Jordas. c'est quoi la Biochimie ? ",
    "duree" : int(time.time())
}
]

#Reference vers le dossier nommee Discussion

ref = db.reference("Discussion")

#Envoyer notre message

for msg in message:
    ref.push(msg)
print("Hey, ton message a ete envoyee")
 
''' Genrons les messages pour qu'ils soient en temps reels'''


# en temps reel 
def en_temps_reel(event):
    if event.data and isinstance(event.data, dict):
        utilisateur = event.data.get('utilisateur')
        text =event.data.get('text')

#Eviter que l'IA se reponde elle-meme
        if utilisateur and text and utilisateur != "IA":
            print(f"\nNouveau message de {utilisateur} : {text}")

        #Reccuperer les 5 derniers messages pour garder dans le contexte 
tous_les_messages = ref.order_by_child("duree").limit_to_last(5).get()
        #Contruire le contexte pour l'IA
contexte = []
messages_uniques = set()
print("Contexte envoyer a l'IA : ")
for _,m in tous_les_messages.items():
    if isinstance(m, dict) and "utilisateur" in m and "text" in m:
        identifiant = f"{m['utilisateur']} | {m['text']}"
        if identifiant not in messages_uniques:
             messages_uniques.add(identifiant)
             role = "utilisateur" if m["utilisateur"] != "IA" else "assistant" 
             contexte.append(f"{role} : {m['text']}")
for ligne in contexte: 
        print("  ", ligne)

#Envoyer ce contexte a l'IA pour avoir une reponse
prompt = "\n".join(contexte) + "\nassistant : "
reponse = model.generate_content(prompt)
reponse_text = reponse.text.strip()

print(f"Reponse de l'IA : {reponse_text}")

#publier la reponse sur real time database

ref.push({
    "utlistateur": "IA",
    "text" : reponse_text,
    "duree" :int(time.time())
})

print(" BotLink en ecoute en temps reel... ")
ref.listen(en_temps_reel)


