def test_users_me_returns_current_user(client):
    resp = client.get("/users/me", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert resp.status_code == 200
    assert resp.json() == {"id": 10, "role": "user"}

def test_user_without_header_gets_401(client):
    resp = client.get("/users/me")
    assert resp.status_code == 401

def test_normal_user_gets_403_on_admin_stats(client):
    resp = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert resp.status_code == 403

def test_admin_gets_stats(client):
    client.post("/tasks", headers={"X-User-Id": "1"}, json={"title": "Task 1", "priority": 1, "status": "todo"})
    resp = client.get("/admin/stats", headers={"X-User-Id": "99", "X-User-Role": "admin"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_tasks"] == 1
    assert data["by_status"]["todo"] == 1

def test_normal_user_cannot_delete_other_task(client):
    create_resp = client.post("/tasks", headers={"X-User-Id": "1"}, json={"title": "Task 1", "priority": 1})
    task_id = create_resp.json()["id"]
    
    del_resp = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "2"})
    assert del_resp.status_code == 404

def test_admin_can_delete_other_task(client):
    create_resp = client.post("/tasks", headers={"X-User-Id": "1"}, json={"title": "Task 1", "priority": 1})
    task_id = create_resp.json()["id"]
    
    del_resp = client.delete(f"/admin/tasks/{task_id}", headers={"X-User-Id": "99", "X-User-Role": "admin"})
    assert del_resp.status_code == 204
    
    get_resp = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "1"})
    assert get_resp.status_code == 404

def test_swagger_tags(client):
    resp = client.get("/openapi.json")
    assert resp.status_code == 200
    openapi = resp.json()
    paths = openapi["paths"]
    assert "tasks" in paths["/tasks"]["get"]["tags"]
    assert "users" in paths["/users/me"]["get"]["tags"]
    assert "admin" in paths["/admin/stats"]["get"]["tags"]