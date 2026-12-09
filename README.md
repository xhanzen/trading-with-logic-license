# Trading with Logic — GitHub License Registry

Owner: `xhanzen`  
Product: `TWL_PRO`  
Repository: `xhanzen/trading-with-logic-license`

This public repository stores a minimal license registry for the Trading with Logic MT5 EA. It does **not** contain EA source code, client names, raw license keys, MT5 login IDs, server names, or access tokens.

## Registry URLs

- License registry: https://raw.githubusercontent.com/xhanzen/trading-with-logic-license/main/licenses.json
- Version metadata: https://raw.githubusercontent.com/xhanzen/trading-with-logic-license/main/versions.json

## Files

- `licenses.json`: public list of activation hashes, status, and UTC expiry.
- `versions.json`: public EA release metadata.
- `license_admin.py`: local helper to create, extend, and revoke licenses.

## Create a license

Run locally with Python 3.10+:

```bash
python license_admin.py add --login 12345678 --server "ValetaxIntl-Live2" --days 30
```

The tool prints a random key once. Store it securely and send it privately to the client. The raw key is never written to this repository.

The activation hash is SHA-256 of this exact UTF-8 value:

```text
UPPERCASE_LICENSE_KEY|MT5_LOGIN|EXACT_MT5_SERVER_NAME
```

The MT5 server string must match exactly. The EA integration must implement this exact normalization and hash algorithm.

## Extend a license

```bash
python license_admin.py extend --key "TWL-..." --login 12345678 --server "ValetaxIntl-Live2" --days 30
```

## Revoke a license

```bash
python license_admin.py revoke --key "TWL-..." --login 12345678 --server "ValetaxIntl-Live2"
```

After running an admin command, commit and push the changed `licenses.json` to `main`. GitHub Actions or the GitHub web interface can be used to publish that change.

## Important security and operational limits

1. This is a lightweight GitHub-only license gate, not strong anti-tamper protection. A determined user can patch a client-side EA binary.
2. Never put a GitHub Personal Access Token, password, or other secret in the EA or this public repository.
3. Anyone can read this registry. It stores only high-entropy activation hashes, status, and expiry—not raw keys or account details.
4. GitHub raw content may be cached, so revocation may not be instantaneous.
5. The EA must fail closed for **new entries** when a license cannot be validated, while continuing to manage already-open positions safely (SL, TP, BE, SL+).
6. The current EA has not yet been integrated with this registry. Do not market or distribute it as license-protected until the MQL5 integration is complete, compiled in MetaEditor, and tested on demo accounts.

## Registry schema

Each record has:

- `activation_hash`: lowercase SHA-256 hex digest of the activation string.
- `status`: `active` or `revoked`.
- `expires_utc`: ISO-8601 UTC timestamp ending in `Z`.
