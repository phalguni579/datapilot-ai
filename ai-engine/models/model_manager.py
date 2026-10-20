from typing import Any


class ModelManager:
    def __init__(self) -> None:
        self.models: dict[str, Any] = {}

    def register(self, name: str, model: Any) -> None:
        self.models[name] = model

    def get(self, name: str) -> Any:
        return self.models.get(name)

    def list_models(self) -> list[str]:
        return list(self.models.keys())
