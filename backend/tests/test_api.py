"""Smoke checks for auth and knowledge-base authorization."""
import os, tempfile
from fastapi.testclient import TestClient

_tmp=tempfile.mkdtemp(prefix='zhiwen-test-')
os.environ.update({
    'DATA_DIR':_tmp,
    'UPLOAD_DIR':os.path.join(_tmp,'uploads'),
    'ADMIN_USERNAME':'test-admin',
    'ADMIN_PASSWORD':'test-admin-password-2026',
    'APP_SECRET':'test-secret-for-automated-checks-2026',
    'DEEPSEEK_API_KEY':'',
})
from app.main import app

def test_admin_can_create_user_but_user_has_no_access_by_default():
    with TestClient(app) as client:
        assert client.get('/api/health').status_code==200
        assert client.post('/api/auth/login',json={'username':'test-admin','password':'test-admin-password-2026'}).status_code==200
        created=client.post('/api/users',json={'username':'limited-user','password':'limited-user-password-2026','role':'user'})
        assert created.status_code==200
        client.post('/api/auth/logout')
        assert client.post('/api/auth/login',json={'username':'limited-user','password':'limited-user-password-2026'}).status_code==200
        assert client.get('/api/kbs').json()==[]
        assert client.post('/api/ask',json={'question':'年假如何申请？','kb_id':1}).status_code==403
