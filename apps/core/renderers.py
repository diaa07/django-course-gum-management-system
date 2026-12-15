from http import HTTPStatus

from rest_framework.renderers import JSONRenderer


def default_message(status_code):
    try:
        return HTTPStatus(status_code).phrase
    except ValueError:
        return "Unknown Error"


class EnvelopeJSONRenderer(JSONRenderer):

    def render(self, data, accepted_media_type=None, renderer_context=None):
        renderer_context = renderer_context or {}
        response = renderer_context.get("response")

        if response is None:
            return super().render(data, accepted_media_type, renderer_context)

        status_code = response.status_code

        if getattr(response, "exception", False) or status_code >= 400:
            payload = (
                data
                if isinstance(data, dict)
                else {
                    "message": default_message(status_code),
                    "errors": {
                        "code": "error",
                        "fields": {},
                        "details": {"raw": data},
                    },
                }
            )
            envelope = {
                "status_code": status_code,
                "message": payload.get("message"),
                "data": None,
                "errors": payload.get("errors", None),
            }

        else:
            envelope = {
                "status_code": status_code,
                "message": self._success_message(response, renderer_context),
                "data": data,
                "errors": None,
            }

        return super().render(envelope, accepted_media_type, renderer_context)

    @staticmethod
    def _success_message(response, renderer_context):
        message = getattr(response, "message", None)
        if message:
            return str(message)

        view, request = renderer_context.get(
            "view"), renderer_context.get("request")
        messages = getattr(view, "success_messages", {}) if view else {}
        if request is not None and request.method in messages:
            return str(messages[request.method])
        return default_message(response.status_code)
