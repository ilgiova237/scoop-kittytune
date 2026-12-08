# KittyTune Scoop bucket

Community package definitions for [KittyTune](https://github.com/alan7383/KittyTuneDesktop).
The application and every download/update URL belong to Alan's original repository.
This repository holds installation recipes, not application binaries or an application fork.

## Install

```sh
scoop bucket add kittytune https://github.com/ilgiova237/scoop-kittytune
scoop install kittytune/kittytune
```

Initial published release: **2.0.0**. The recipe records the current version. Real Scoop install, 1.9-to-2.0 upgrade, launch, removal and user-data preservation passed before publication.

Quit KittyTune before updating through your package manager. Use that manager for
updates; the published app's in-app updater does not yet include the prepared
package-ownership integration. Normal uninstall preserves existing app data.

This is a custom community catalog; it is separate from Homebrew Cask/Scoop Extras.
The original project remains https://github.com/alan7383/KittyTuneDesktop.

## Automatic maintenance

A normal Python program checks Alan's highest stable release daily at 07:23 UTC.
It verifies uploaded asset metadata, file size and SHA-256, then checks the
portable executable's version/architecture or both DMGs' app identity/version
and minimum macOS. Only the package recipe can change. A current version is a
no-op; an unexpected layout, minimum OS, identity or checksum stops the update.
The workflow commits a verified version change directly to this catalog using
GitHub's built-in repository token. It uses no GPT service and never uploads
application binaries. Public-catalog install/remove checks and a real fixture
refresh run on pushes. The maintenance job also supports a manual Actions run.

Updater code is vendored with its existing project license. It does not depend
on development-fork branches at runtime. App releases and downloads remain
https://github.com/alan7383/KittyTuneDesktop.
