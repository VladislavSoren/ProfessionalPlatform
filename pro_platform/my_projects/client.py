"""HTTP-клиент CV-сервисов с ограниченным временем ожидания."""

import requests


class PredictionServiceError(RuntimeError):
    pass


def get_prediction_by_req(url: str, json_out: dict, *, expected_fields=()) -> dict:
    try:
        response = requests.post(url, json=json_out, timeout=(3.0, 120.0))
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, dict) or any(
            field not in payload for field in expected_fields
        ):
            raise ValueError("Ожидался объект JSON")
        return payload
    except (requests.RequestException, ValueError) as error:
        raise PredictionServiceError(
            "Сервис распознавания временно недоступен"
        ) from error
