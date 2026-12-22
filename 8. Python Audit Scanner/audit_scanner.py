#!/usr/bin/env python3
"""Hybrid Identity Vulnerability & Posture Audit Scanner.

Concurrently audits on-premises Active Directory (via LDAP) and Microsoft
Entra ID (via Microsoft Graph API) for SPN/AES, Pre-Auth, MFA, and stale
application secret risks.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json
import os
import sys
from typing import Any

from ldap3 import ALL, Connection, NTLM, Server
import msal
import requests

AES_ONLY_MASK = 24  # AES128 (8) + AES256 (16)
STALE_SECRET_DAYS = 180


def require_env(name: str, default: str | None = None) -> str:
    """Return an environment variable or exit cleanly if missing."""
    value = os.getenv(name, default)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def audit_onprem_ad() -> dict[str, Any]:
    """Query on-prem AD for Kerberoasting (SPN/AES) and AS-REP Roasting risks."""
    server_ip = require_env("AD_SERVER", "192.168.56.10")
    bind_user = require_env("AD_USER")
    bind_pass = require_env("AD_PASSWORD")
    search_base = require_env("AD_BASE_DN", "DC=corp,DC=local")

    server = Server(server_ip, get_info=ALL)
    conn = Connection(
        server, user=bind_user, password=bind_pass, authentication=NTLM, auto_bind=True
    )

    try:
        # 1. SPN Risk: Kerberoastable users without strict AES128/AES256 enforcement
        spn_filter = (
            "(&(objectCategory=person)(objectClass=user)"
            "(servicePrincipalName=*)(!(samAccountName=krbtgt)))"
        )
        conn.search(
            search_base,
            spn_filter,
            attributes=["samAccountName", "servicePrincipalName", "msDS-SupportedEncryptionTypes"],
        )
        kerberoastable = []
        for entry in conn.entries:
            enc_types = entry["msDS-SupportedEncryptionTypes"].value or 0
            if enc_types != AES_ONLY_MASK:
                kerberoastable.append(
                    {
                        "samAccountName": str(entry.samAccountName),
                        "spns": [str(s) for s in entry.servicePrincipalName],
                        "supportedEncryptionTypes": enc_types,
                    }
                )

        # 2. Pre-Auth Disabled Risk: AS-REP Roastable accounts (UAC bit 4194304)
        preauth_filter = (
            "(&(objectCategory=person)(objectClass=user)"
            "(userAccountControl:1.2.840.113556.1.4.803:=4194304))"
        )
        conn.search(search_base, preauth_filter, attributes=["samAccountName"])
        asrep_roastable = [str(entry.samAccountName) for entry in conn.entries]

        return {
            "kerberoastable_users": kerberoastable,
            "asrep_roastable_users": asrep_roastable,
        }
    finally:
        conn.unbind()


def _graph_get_all(url: str, headers: dict[str, str]) -> list[dict[str, Any]]:
    """Paginate through Microsoft Graph API @odata.nextLink responses."""
    items: list[dict[str, Any]] = []
    next_url: str | None = url
    while next_url:
        resp = requests.get(next_url, headers=headers, timeout=30)
        resp.raise_for_status()
        payload = resp.json()
        items.extend(payload.get("value", []))
        next_url = payload.get("@odata.nextLink")
    return items


def audit_entra_id() -> dict[str, Any]:
    """Query Microsoft Graph API for non-MFA users and stale (>180d) app secrets."""
    tenant_id = require_env("ENTRA_TENANT_ID")
    client_id = require_env("ENTRA_CLIENT_ID")
    client_secret = require_env("ENTRA_CLIENT_SECRET")

    authority = f"https://login.microsoftonline.com/{tenant_id}"
    app = msal.ConfidentialClientApplication(
        client_id, authority=authority, client_credential=client_secret
    )
    token_resp = app.acquire_token_for_client(scopes=["https://graph.microsoft.com/.default"])
    if "access_token" not in token_resp:
        raise RuntimeError(
            f"MSAL token acquisition failed: {token_resp.get('error_description', token_resp)}"
        )

    headers = {"Authorization": f"Bearer {token_resp['access_token']}"}

    # 3. Non-MFA Registered Cloud Users
    reg_details = _graph_get_all(
        "https://graph.microsoft.com/v1.0/reports/authenticationMethods/userRegistrationDetails",
        headers,
    )
    unregistered_mfa = [
        user["userPrincipalName"]
        for user in reg_details
        if not user.get("isMfaRegistered", False)
    ]

    # 4. Stale App Secrets (>180 Days old)
    cutoff = datetime.now(timezone.utc) - timedelta(days=STALE_SECRET_DAYS)
    apps = _graph_get_all("https://graph.microsoft.com/v1.0/applications", headers)
    stale_secrets = []
    for app_obj in apps:
        for cred in app_obj.get("passwordCredentials", []):
            start_raw = cred.get("startDateTime")
            if not start_raw:
                continue
            start_dt = datetime.fromisoformat(start_raw.replace("Z", "+00:00"))
            if start_dt < cutoff:
                stale_secrets.append(
                    {
                        "appId": app_obj.get("appId"),
                        "displayName": app_obj.get("displayName"),
                        "keyId": cred.get("keyId"),
                        "startDateTime": start_raw,
                        "endDateTime": cred.get("endDateTime"),
                    }
                )

    return {
        "unregistered_mfa_users": unregistered_mfa,
        "stale_app_secrets_over_180d": stale_secrets,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Hybrid AD & Entra ID Security Posture Scanner")
    parser.add_argument("--output", help="Optional path to write JSON report")
    args = parser.parse_args()

    print("[*] Running concurrent AD (LDAP) and Entra ID (Graph API) audits...")
    with ThreadPoolExecutor(max_workers=2) as pool:
        ad_future = pool.submit(audit_onprem_ad)
        entra_future = pool.submit(audit_entra_id)
        report = {
            "generated_utc": datetime.now(timezone.utc).isoformat(),
            "onprem_findings": ad_future.result(),
            "cloud_findings": entra_future.result(),
        }

    rendered = json.dumps(report, indent=2)
    print("\n=== HYBRID IDENTITY AUDIT REPORT ===")
    print(rendered)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(rendered + "\n")
        print(f"\n[+] Report saved to {args.output}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"[-] Audit failed: {exc}", file=sys.stderr)
        sys.exit(1)
