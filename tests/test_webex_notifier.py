"""Unit tests for Webex Teams SE notification formatting and HTTP delivery."""

from unittest.mock import MagicMock, patch
from netconfidant.config import AppConfig
from netconfidant.webex_notifier import send_webex_notification
from netconfidant.yang_builder import ChangeRequest


def test_webex_sim_mode_succeeds_without_network():
    cfg = AppConfig(mode="sim", webex_room_name="SE L1/L2 Room")
    req = ChangeRequest(ticket_id="TKT-55", engineer_name="Talento")
    res = send_webex_notification(cfg, req, verified=True)
    assert res.sent is True
    assert res.status_code == 200
    assert "TKT-55" in res.markdown_message
    assert "VERIFIED" in res.markdown_message


@patch("netconfidant.webex_notifier.requests.post")
def test_webex_live_mode_posts_bearer_json(mock_post):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"id": "webex-msg-999"}
    mock_post.return_value = mock_resp

    cfg = AppConfig(
        mode="live",
        webex_access_token="secret-token",
        webex_room_id="room-123",
    )
    req = ChangeRequest(ticket_id="TKT-77", engineer_name="Suarez")
    res = send_webex_notification(cfg, req, verified=True)

    assert res.message_id == "webex-msg-999"
    mock_post.assert_called_once()
    _, kwargs = mock_post.call_args
    assert kwargs["headers"]["Authorization"] == "Bearer secret-token"
    assert kwargs["json"]["roomId"] == "room-123"
