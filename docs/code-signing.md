# Code signing

**The Windows releases are not code-signed since 0.2.531.** The Azure Artifact Signing account the build signed
with was stopped in December 2026, and the build no longer signs. Releases 0.2.346 to 0.2.515 were signed: the
installer, `aion2calc.exe` and the app's Python extension modules, and from 0.2.347 the uninstaller
(`unins000.exe`), timestamped by Microsoft's timestamping service. The versions merged after 0.2.515, while
signing failed, were not released; 0.2.531, the first unsigned release, carries their changes.

What an unsigned release means for an install:
* Windows SmartScreen may warn when the installer runs ("Windows protected your PC"): **More info → Run anyway**.
* Windows 11's Smart App Control, when it is on, blocks an app with no valid signature outright, with no "Run
  anyway", so the app can't be installed while it is on.
* Each release still lists its files' SHA-256 in its notes and in `SHA256SUMS.txt`
  ([verify your download](../README.md#verify-your-download)), and the app checks an update's download against the
  SHA-256 GitHub lists for it before it runs the installer, as it did before.

## Team roles

| Role | Members |
|---|---|
| Committers and reviewers | [sam-t-anderson](https://github.com/sam-t-anderson) |
| Approvers (merge the release pull requests that publish a release) | [sam-t-anderson](https://github.com/sam-t-anderson) |

Every release is built from this repository by GitHub Actions (`.github/workflows/ci.yml`); while the releases
were signed, only files that workflow built were signed, from the repository's own release variables and secrets.

## Privacy

This program will not transfer any information to other networked systems unless specifically
requested by the user or the person installing or operating it. In detail:

| When | Connects to | Sends |
|---|---|---|
| At launch (skip with `--no-sync`) | metabot.gg | requests for public game data and icons; nothing about you |
| At launch, when a window opens, then hourly (a failed check is retried within minutes) | api.github.com | a request for the latest release of this app; nothing about you |
| When you import a character | the official AION 2 site | the character name and server you search for |
| When you import a fight by link | abysslogs.com or a2dil.com | the link you paste |
| When you press **Load the interactive map** on the Maps page (or chose to load it automatically) | interactivemap.app | a request for the provider's map page, which loads its own scripts; nothing about you |
| When Gear & Advice shows a recommended Pantheon board | aion2hub.com | requests for the decorations' pictures by item id; nothing about you |
| When you share a fight | the log server you set in **Settings** | that fight (and the character's stats when known) |
| With a log server set | that log server | requests for its public class statistics; nothing about you |

Everything else (your characters, fights, inventory and settings) stays in the data folder on your
computer. The installer changes no system settings, and the app uninstalls from **Settings →
Apps** (Windows) or by deleting it; your data folder is kept until you delete it.

## Signing again (maintainers)

The build signed with Azure Artifact Signing until it was taken out in 0.2.531. To sign the Windows releases again:

1. Turn on two-factor authentication on every account with write access to this repository.
2. In the [Azure portal](https://portal.azure.com), create an **Artifact Signing account** (the service was called
   Trusted Signing). Note its **endpoint** (it depends on the region, for example
   `https://eus.codesigning.azure.net/`) and its name.
3. In the account, complete **identity validation** (Public, for the person or organization that publishes the
   app), then create a **certificate profile** of type **Public Trust** from it. The old one was named
   `aion2calc`.
4. In **Microsoft Entra ID → App registrations**, register an app for the release workflow and create a client
   secret for it. In the signing account's **Access control (IAM)**, give that app the role **Artifact Signing
   Certificate Profile Signer**.
5. In this repository, **Settings → Secrets and variables → Actions**:
   * variables `AZURE_SIGNING_ENDPOINT` (the endpoint), `AZURE_SIGNING_ACCOUNT` (the account name) and
     `AZURE_SIGNING_PROFILE` (the certificate profile's name);
   * secrets `AZURE_TENANT_ID`, `AZURE_CLIENT_ID` and `AZURE_CLIENT_SECRET` (the app registration's directory
     ID, application ID and secret). Delete the old ones if they are still there, before setting them again.
6. Put the signing back into the build, as it was in the last signed release, `v0.2.515` (the signing parts were
   unchanged from then until 0.2.531). Reverting the pull request that took them out (#795, *Windows releases are
   no longer code-signed (0.2.531)*) does it, if the files have not moved on much; otherwise copy them over:
   * `git show v0.2.515:.github/workflows/ci.yml`, the build job's Windows steps: **Sign this build? (Windows)**
     (it signs only a build that publishes a new release, and a run started by hand), **List the files to sign
     (Windows)**, **Sign the app's files (Windows)** (`azure/artifact-signing-action@v2`, every `.exe`, `.dll`
     and `.pyd` of the bundle that is not signed already) and **Sign tool for the installer (Windows)** (SignTool
     from `Microsoft.Windows.SDK.BuildTools` 10.0.28000.2705 and the plugin from `Microsoft.ArtifactSigning.Client`
     1.0.146), all before **Windows installer**; that step's `env:` (`SIGN_COMMAND` and the three `AZURE_*`
     secrets, on a signed build only) and its `@('/DSign', "/Saion2calcsign=$env:SIGN_COMMAND")` arguments; **Check
     the signatures (Windows)** after it; the uninstaller check in **Install, update and a failed update
     (Windows)** (its `SIGNED` variable); and **Rehearse signing the installer (Windows)**, which signs Setup and
     the uninstaller with a throwaway certificate on every build that isn't signed for real.
   * `git show v0.2.515:packaging/windows/aion2calc.iss`, the `#ifdef Sign` block in `[Setup]`:
     `SignTool=aion2calcsign $f` and `SignedUninstaller=yes`. Inno Setup can sign the uninstaller it writes only
     while it compiles, so the compiler signs Setup and the uninstaller itself.
   * `git show v0.2.515:tests/test_packaging.py`, the test of those steps
     (`test_only_a_release_is_signed_and_the_compiler_signs_the_uninstaller`), in place of
     `test_the_windows_build_is_not_signed_and_the_docs_say_how_to_sign_it_again`.
7. Start **Actions → CI → Run workflow** on any branch and check that the Windows build's **Check the signatures**
   step passed. Right-click the installed `aion2calc.exe` (or `unins000.exe`) → **Properties → Digital
   Signatures** shows the signer.
8. Say so where the docs say the builds are unsigned: this page, the README (its badge was
   `[![Signed with Azure Artifact Signing](https://img.shields.io/badge/signed%20with-Azure%20Artifact%20Signing-0078D4)](docs/code-signing.md)`)
   and `docs/install.md`.

Each file signed takes one signature from the plan's monthly allowance (5,000 on the Basic plan), about 44 a
build, which is why only a build that publishes a new release was signed. The signed files name the account's
validated identity as their publisher. Artifact Signing costs about 10 USD a month (the Basic plan) and, for an
individual, validates a person living in the United States or Canada; an organization needs three years of
verifiable history.

### SignPath Foundation (free, on application)

[SignPath Foundation](https://signpath.org) signs open-source projects for free: free code signing
provided by [SignPath.io](https://about.signpath.io), certificate by SignPath Foundation, and signed
files name **SignPath Foundation** as the publisher. It reviews each project before accepting it
(apply at <https://signpath.org/apply.html>), and each signing request is approved by hand. Its
GitHub integration signs a build artifact after it is built, so the installer would have to be
built from files SignPath had already signed: the workflow would send the app bundle for signing
first, then build and send the installer. That workflow is not written yet; Azure Artifact Signing
above needs no application.
