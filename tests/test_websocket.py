def test_connect_correct_username(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        data = ws.receive_json()
        assert data["type"] == "event"
        assert data["username"] == "alice"

def test_send_and_receive_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        ws.send_json({"type": "message", "text": "Всем привет"})
        data = ws.receive_json()
        assert data["type"] == "message"
        assert data["text"] == "Всем привет"
        assert data["username"] == "alice"
        assert data["room_id"] == "python"

def test_two_clients_same_room(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws1:
        ws1.receive_json()
        with client.websocket_connect("/ws/rooms/python?username=bob") as ws2:
            ws2.receive_json()
            ws1.receive_json()
            
            ws1.send_json({"type": "message", "text": "Hello Bob"})
            
            msg1 = ws1.receive_json()
            msg2 = ws2.receive_json()
            
            assert msg1 == msg2
            assert msg1["text"] == "Hello Bob"

def test_different_rooms_isolation(client):
    with client.websocket_connect("/ws/rooms/room1?username=alice") as ws1:
        ws1.receive_json()
        with client.websocket_connect("/ws/rooms/room2?username=bob") as ws2:
            ws2.receive_json()
            
            ws1.send_json({"type": "message", "text": "Secret"})
            msg1 = ws1.receive_json()
            assert msg1["text"] == "Secret"

def test_long_message_error(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        long_text = "A" * 301
        ws.send_json({"type": "message", "text": long_text})
        data = ws.receive_json()
        assert data["type"] == "error"

def test_disconnect_removes_user(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        resp = client.get("/rooms/python/users")
        assert "alice" in resp.json()["users"]
        
    resp = client.get("/rooms/python/users")
    assert "alice" not in resp.json()["users"]