from unittest.mock import Mock, patch

from django.test import SimpleTestCase
import requests

from my_projects.client import PredictionServiceError, get_prediction_by_req


class PredictionClientTests(SimpleTestCase):
    def test_request_has_timeout_and_returns_json(self):
        response = Mock()
        response.json.return_value = {"pred_type": "приседания"}
        with patch("my_projects.client.requests.post", return_value=response) as post:
            self.assertEqual(
                get_prediction_by_req("https://cv.test/video", {"video": "sample"}),
                response.json.return_value,
            )
        self.assertEqual(post.call_args.kwargs["timeout"], (3.0, 120.0))
        response.raise_for_status.assert_called_once()

    def test_timeout_and_invalid_json_are_controlled(self):
        for failure in [requests.Timeout("offline"), requests.HTTPError("bad gateway")]:
            with (
                self.subTest(failure=failure),
                patch("my_projects.client.requests.post", side_effect=failure),
            ):
                with self.assertRaises(PredictionServiceError):
                    get_prediction_by_req("https://cv.test", {})
        response = Mock()
        response.json.return_value = []
        with patch("my_projects.client.requests.post", return_value=response):
            with self.assertRaises(PredictionServiceError):
                get_prediction_by_req("https://cv.test", {})

    def test_missing_fields_are_controlled(self):
        response = Mock()
        response.json.return_value = {"error": "upstream failure"}
        with patch("my_projects.client.requests.post", return_value=response):
            with self.assertRaises(PredictionServiceError):
                get_prediction_by_req(
                    "https://cv.test/video",
                    {},
                    expected_fields=("pred_type", "pred_count", "tagged_gif"),
                )
