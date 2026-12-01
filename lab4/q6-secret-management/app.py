"""Application fetches credentials from the vault at startup (never from code, files, or Git)."""

import os
import hvac


def mask(secret: str) -> str:
    if len(secret) <= 2:
        return "*" * len(secret)
    return secret[:2] + "*" * (len(secret) - 2)


def main():
    client = hvac.Client(url=os.environ["VAULT_ADDR"], token=os.environ["VAULT_TOKEN"])
    assert client.is_authenticated(), "Vault authentication failed"

    db = client.secrets.kv.v2.read_secret_version(
        path="myapp/db",
        mount_point="secret",
        raise_on_deleted_version=True,
    )
    cfg = db["data"]["data"]
    ver = db["data"]["metadata"]["version"]

    print(f"[app] connected to vault, read secret/myapp/db (version {ver})")
    print(
        f"[app] DB_USER={cfg['username']} DB_PASSWORD={mask(cfg['password'])} "
        "(value held in memory only, masked in logs)"
    )


if __name__ == "__main__":
    main()
