from app.models.request import RequestAnalysis


REQUEST_SCHEMA_NAME = "support_request"
REQUEST_SCHEMA = RequestAnalysis.model_json_schema()
