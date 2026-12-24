from app import create_app

def test_health():
    client = create_app().test_client()
    response = client.get('/api/health')
    assert response.status_code == 200
    assert response.json['service'] == 'ReadMate'

def test_analyse_requires_text():
    client = create_app().test_client()
    assert client.post('/api/analyse', json={}).status_code == 400

def test_assist_rejects_unknown_task():
    client = create_app().test_client()
    response = client.post('/api/assist', json={'text': 'hello', 'task': 'unknown'})
    assert response.status_code == 400

def test_spelling_requires_word():
    client = create_app().test_client()
    assert client.post('/api/spelling', json={}).status_code == 400

def test_document_requires_file():
    client = create_app().test_client()
    assert client.post('/api/documents/extract').status_code == 400
