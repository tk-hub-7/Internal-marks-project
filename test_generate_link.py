from app import app

with app.test_client() as client:
    with client.session_transaction() as sess:
        sess['faculty_id'] = 'test'
    resp = client.post('/students/generate-form-link', json={'semester':'1-1','branch':'CSE'})
    print(resp.json)
