def test_selection_quiz(client):
    """Vérifie qu'on peut récupérer la liste des quiz"""
    # On simule une requête GET sur ton API
    reponse = client.get('/api/selection_quiz')
    
    # Assertions (Vérifications)
    assert reponse.status_code == 200  # Est-ce que le serveur a répondu OK ?
    data = reponse.get_json()
    assert len(data) > 0               # Est-ce qu'il y a au moins un quiz ?
    assert data[0]['nom'] == 'Quiz Test' # Est-ce que c'est bien notre donnée de test ?

def test_start_quiz(client):
    """Vérifie que le démarrage d'un quiz initialise bien la session"""
    # On appelle l'URL pour démarrer le quiz ID 1
    reponse = client.get('/api/quiz/start/1')
    
    assert reponse.status_code == 200
    data = reponse.get_json()
    assert data['nom'] == 'Quiz Test'
    
    # Vérification importante : Est-ce que la session contient les infos ?
    # Avec le client de test Flask, on peut inspecter le cookie de session
    with client.session_transaction() as sess:
        assert sess['quiz_id'] == 1
        assert sess['quiz_score'] == 0

def test_scenario_complet(client):
    """Un scénario réaliste : Start -> Get Question -> Répondre"""
    
    # 1. Démarrer
    client.get('/api/quiz/start/1')
    
    # 2. Récupérer la question
    reponse_q = client.get('/api/quiz/question')
    assert reponse_q.status_code == 200
    data_q = reponse_q.get_json()
    assert data_q['énoncé'] == '1+1?'
    
    # 3. Envoyer une BONNE réponse
    reponse_post = client.post('/api/reponse', json={'réponse_utilisateur': '2'})
    assert reponse_post.status_code == 200
    data_post = reponse_post.get_json()
    
    assert data_post['résultat_correct'] == True
    assert data_post['score'] == 5  # Le score a bien augmenté !

def test_triche_sans_session(client):
    """Vérifie qu'on ne peut pas répondre sans avoir démarré le jeu"""
    # On envoie une réponse direct sans faire /api/quiz/start avant
    reponse = client.post('/api/reponse', json={'réponse_utilisateur': '2'})
    
    # Ça doit échouer (Code 400 Bad Request selon ton code app.py)
    assert reponse.status_code == 400