import requests

API_KEY = "a271fef9b6364e81a769b5ff853b098e"
headers = {'X-Auth-Token': API_KEY}

# Test 1 : Vérifier si la clé est valide
print("🔑 Test de la clé API...")
r1 = requests.get("https://api.football-data.org/v4/competitions/", headers=headers)
print(f"Code: {r1.status_code}")
if r1.status_code == 200:
    print("✅ Clé valide !")
elif r1.status_code == 403:
    print("❌ Accès refusé. Vérifie que ton compte est activé.")
elif r1.status_code == 401:
    print("❌ Clé invalide.")

# Test 2 : Bundesliga spécifiquement
print("\n⚽ Test Bundesliga...")
r2 = requests.get("https://api.football-data.org/v4/competitions/BL1/matches", headers=headers)
print(f"Code: {r2.status_code}")
if r2.status_code == 200:
    data = r2.json()
    print(f"✅ {len(data.get('matches', []))} matchs trouvés")
else:
    print(f"❌ Erreur: {r2.text[:200]}")