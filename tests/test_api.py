from fastapi.testclient import TestClient

from ecommerce_support_api.main import app


client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_demo_examples_endpoint() -> None:
    response = client.get("/demo/examples")

    assert response.status_code == 200
    assert response.json()
    assert {"label", "message", "description"} <= set(response.json()[0])


def test_session_endpoint_empty() -> None:
    response = client.get("/sessions/test-api-empty")

    assert response.status_code == 200


def test_clear_session_endpoint() -> None:
    response = client.delete("/sessions/test-api-clear")

    assert response.status_code == 200
    assert response.json()["status"] == "cleared"


def test_chat_creates_trace() -> None:
    response = client.post(
        "/chat",
        json={"session_id": "test-api-trace", "user_id": "USER-10003", "message": "refund policy"},
    )

    assert response.status_code == 200
    trace_id = response.json()["trace_id"]
    trace_response = client.get(f"/traces/{trace_id}")
    assert trace_response.status_code == 200
    assert trace_response.json()["trace_id"] == trace_id


def test_list_traces_endpoint() -> None:
    response = client.get("/traces", params={"limit": 5})

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_ticket_workflow_endpoints() -> None:
    chat_response = client.post(
        "/chat",
        json={
            "session_id": "test-ticket-api",
            "user_id": "USER-10003",
            "message": "订单 ORD-10003 商品坏了，我要投诉到媒体曝光",
        },
    )
    assert chat_response.status_code == 200
    ticket_id = chat_response.json()["debug"]["tool_result"]["ticket_id"]

    get_response = client.get(f"/tickets/{ticket_id}")
    assert get_response.status_code == 200
    assert get_response.json()["priority"] == "high"

    update_response = client.patch(f"/tickets/{ticket_id}", json={"ticket_status": "in_progress"})
    assert update_response.status_code == 200
    assert update_response.json()["ticket_status"] == "in_progress"

    escalate_response = client.post(
        f"/tickets/{ticket_id}/escalate",
        json={"reason": "用户要求人工处理"},
    )
    assert escalate_response.status_code == 200
    assert escalate_response.json()["ticket_status"] == "escalated"
