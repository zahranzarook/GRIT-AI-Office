# Signing and notarizing the Mac app

Goal: people download GRIT AI Office and macOS opens it with only the usual "downloaded from the internet, open it?"
question, never "Apple could not verify…" or **Open Anyway**.

This uses the same Apple set-up as GRIT Film Studio (see its `packaging/MAC_SIGNING.md`): the same Developer ID
certificate and the same App Store Connect API key. Nothing new is needed from Apple. Only the five secrets have to be
added to this repository too, because GitHub keeps secrets per repository.

## Add the five secrets

Repository **GRIT-AI-Office** › **Settings** › **Secrets and variables** › **Actions** › **New repository secret**.
Use exactly these names, with the same values as in GRIT-Film-Studio:

| Name | Value |
|---|---|
| `APPLE_CERT_P12_BASE64` | The Developer ID certificate as base64: in Terminal, `base64 -i ~/path/to/grit-developer-id.p12 \| pbcopy`, then paste. |
| `APPLE_CERT_PASSWORD` | The password chosen when exporting that `.p12`. |
| `APPLE_API_KEY_P8` | The whole text of `AuthKey_XXXXXXXXXX.p8`, including the BEGIN and END lines. |
| `APPLE_API_KEY_ID` | That key's Key ID (10 characters). |
| `APPLE_API_ISSUER_ID` | The Issuer ID shown above the keys in App Store Connect. |

GitHub can't show a secret again after it's saved, so copy the values from the files on your Mac, not from the other
repository. Never paste them anywhere else (chat, email, the repository).

## What the build then does

`packaging/mac/build.sh` calls `packaging/mac/sign_mac.sh`, which signs every program and library inside the app with
Apple's hardened runtime (Python and Node.js get the permissions in `entitlements.plist`), has Apple notarize the app,
staples the ticket, then signs, notarizes and staples the .dmg as well. Without the secrets it keeps the ad-hoc
signature, as before.

## Check it

Run **Actions › Test and build installers › Run workflow** (no release). In each Mac job the build ends with
`Signed, notarized and stapled` and Gatekeeper's answer `source=Notarized Developer ID`. If Apple refuses, the log
shows Apple's report, which names any file that needs fixing.

On a Mac, for a downloaded copy:

```
spctl --assess --type execute --verbose=4 "/Applications/GRIT AI Office.app"
```

It should say `accepted` and `source=Notarized Developer ID`.
