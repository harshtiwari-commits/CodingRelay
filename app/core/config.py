import ssl
from urllib.parse import quote, urlsplit, urlunsplit

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    admin_password: str = ""
    database_url: str = ""
    db_host: str = "localhost"
    db_port: int = 5432
    db_user: str = "postgres"
    db_password: str = ""
    db_name: str = "coding_relay"
    db_sslmode: str = "disable"
    port: int = 8080
    allowed_origins: str = "*"

    @property
    def origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]


settings = Settings()


def _ssl_context(sslmode: str):
    if sslmode == "disable":
        return None
    if sslmode in ("prefer", "require", "verify-ca"):
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        return ctx
    return True


def database_url() -> tuple[str, dict]:
    raw = settings.database_url
    if raw:
        parts = urlsplit(raw)
        query = dict(p.split("=", 1) for p in parts.query.split("&") if "=" in p)
        sslmode = query.pop("sslmode", settings.db_sslmode)
        netloc = parts.netloc
        url = urlunsplit(("postgresql+asyncpg", netloc, parts.path, "", ""))
        if parts.scheme == "postgresql+asyncpg":
            url = raw.split("?")[0]
        args = {}
        ctx = _ssl_context(sslmode)
        if ctx is not None:
            args["ssl"] = ctx
        return url, args
    user = quote(settings.db_user, safe="")
    password = quote(settings.db_password, safe="")
    url = (
        f"postgresql+asyncpg://{user}:{password}@"
        f"{settings.db_host}:{settings.db_port}/{settings.db_name}"
    )
    args = {}
    ctx = _ssl_context(settings.db_sslmode)
    if ctx is not None:
        args["ssl"] = ctx
    return url, args


BANNER = r"""
\t███████╗██╗ █████╗ ███╗   ███╗      ██╗   ██╗██╗████████╗
\t██╔════╝██║██╔══██╗████╗ ████║      ██║   ██║██║╚══██╔══╝
\t███████╗██║███████║██╔████╔██║█████╗██║   ██║██║   ██║
\t╚════██║██║██╔══██║██╚██╔╝██║╚════╝╚██╗ ██╔╝██║   ██║
\t███████║██║██║  ██║██║ ╚═╝ ██║       ╚████╔╝ ██║   ██║
\t╚══════╝╚═╝╚═╝  ╚═╝╚═╝     ╚═╝        ╚═══╝  ╚═╝   ╚═╝
"""
