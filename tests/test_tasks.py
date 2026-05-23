def test_create_task(client):
    response = client.post("/tasks", headers={"X-User-Id": "1"}, json={
        "title": "Test Task",
        "priority": 1
    })
    assert response.status_code == 201
    assert response.json()["title"] == "Test Task"

def test_create_task_title_too_short(client):
    response = client.post("/tasks", headers={"X-User-Id": "1"}, json={
        "title": "Te",
        "priority": 1
    })
    assert response.status_code == 422

def test_unauthorized_no_header(client):
    response = client.post("/tasks", json={
        "title": "Test Task",
        "priority": 1
    })
    assert response.status_code == 401

def test_user_sees_only_own_tasks(client):
    client.post("/tasks", headers={"X-User-Id": "1"}, json={"title": "Task 1", "priority": 1})
    client.post("/tasks", headers={"X-User-Id": "2"}, json={"title": "Task 2", "priority": 1})
    
    response = client.get("/tasks", headers={"X-User-Id": "1"})
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Task 1"

def test_filter_tasks(client):
    client.post("/tasks", headers={"X-User-Id": "1"}, json={"title": "Task 1", "priority": 1, "status": "todo"})
    client.post("/tasks", headers={"X-User-Id": "1"}, json={"title": "Task 2", "priority": 5, "status": "done"})
    
    response = client.get("/tasks?status=done&min_priority=3", headers={"X-User-Id": "1"})
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Task 2"

def test_update_task_status(client):
    create_resp = client.post("/tasks", headers={"X-User-Id": "1"}, json={"title": "Task 1", "priority": 1})
    task_id = create_resp.json()["id"]
    
    patch_resp = client.patch(f"/tasks/{task_id}/status", headers={"X-User-Id": "1"}, json={"status": "done"})
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "done"

def test_error_404_other_user_task(client):
    create_resp = client.post("/tasks", headers={"X-User-Id": "1"}, json={"title": "Task 1", "priority": 1})
    task_id = create_resp.json()["id"]
    
    get_resp = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "2"})
    assert get_resp.status_code == 404

def test_delete_task(client):
    create_resp = client.post("/tasks", headers={"X-User-Id": "1"}, json={"title": "Task 1", "priority": 1})
    task_id = create_resp.json()["id"]
    
    del_resp = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "1"})
    assert del_resp.status_code == 204
    
    get_resp = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "1"})
    assert get_resp.status_code == 404

def test_health_check(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"