"""Settings for the observability MCP server."""
from pydantic_settings import BaseSettings


class ObsSettings(BaseSettings):
    nanobot_victorialogs_url: str = "http://victorialogs:9428"
    nanobot_victoriatraces_url: str = "http://victoriatraces:10428"

    @property
    def victorialogs_url(self) -> str:
        return self.nanobot_victorialogs_url

    @property
    def victoriatraces_url(self) -> str:
        return self.nanobot_victoriatraces_url


settings = ObsSettings()
