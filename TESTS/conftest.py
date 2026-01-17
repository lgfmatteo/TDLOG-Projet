import pytest
import sqlite3
import os
import sys

dossier_test = os.path.dirname(os.path.abspath(__file__))
racine_projet = os.path.dirname(dossier_test)
dossier_classes = os.path.join(racine_projet, 'classes_python')
if racine_projet not in sys.path:
    sys.path.append(racine_projet)
if dossier_classes not in sys.path:
    sys.path.append(dossier_classes)

from classe_quiz import Quiz
from app import app, obtenir_connexion_db

# on crée une base de données temporaire pour le test
@pytest.fixture
def client():
    # passage en mode test (info à flask)
    app.config['TESTING'] = True
    
    #client de test
    with app.test_client() as client:
        yield client

# on remplace la connexion BDD réelle par une fausse (Mocking)

@pytest.fixture(autouse=True)
def mock_db(monkeypatch):
    # On crée une BDD en mémoire vive (RAM) qui disparaîtra à la fin du test
    conn = sqlite3.connect(':memory:')
    conn.row_factory = sqlite3.Row
    
    # on crée nos fausses tables pour nos tests
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE Quiz (id INTEGER PRIMARY KEY, nom TEXT, description TEXT)")
    cursor.execute("CREATE TABLE Question (id INTEGER PRIMARY KEY, quiz_id INTEGER, type_question TEXT, sujet_question TEXT, énoncé TEXT, points INTEGER, réponse_correcte TEXT)")
   
    
    # ajout des fausses réponses
    cursor.execute("INSERT INTO Quiz (nom, description) VALUES ('Quiz Test', 'Description Test')")
    cursor.execute("INSERT INTO Question (quiz_id, type_question, sujet_question, énoncé, points, réponse_correcte) VALUES (1, 'simple', 'Test', '1+1?', 5, '2')")
    conn.commit()

    # on utilise la fausse connexion pour tester
    def fake_connexion():
        return conn
        
    # on remplace la vraie fonction par la fausse le temps du test
    monkeypatch.setattr('app.obtenir_connexion_db', fake_connexion)
    
    yield
    
    conn.close()