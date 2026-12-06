<p align="center">
  <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/logo_bobine_icon.png" width="96" height="96" alt="Bobine">
</p>

<h1 align="center">bobine-packages</h1>

<p align="center">
  Dépôts APT, DNF et pacman signés pour <a href="https://github.com/FantasmaGlad/Bobine">Bobine</a>.
</p>

<p align="center">
  <a href="https://packages.bobine.fit/fr/">packages.bobine.fit</a>,
  <a href="https://packages.bobine.fit/bobine.gpg">Clé de signature</a>,
  <a href="../../README.md">English</a>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/gitlab.svg" width="16" height="16" valign="middle" alt="GitLab">&nbsp;Copie de secours : <a href="https://gitlab.com/FantasmaGlad/bobine-packages">GitLab</a>
</p>

<p align="center">
  <a href="https://github.com/FantasmaGlad/bobine-packages/actions/workflows/verify-repo.yml"><img src="https://github.com/FantasmaGlad/bobine-packages/actions/workflows/verify-repo.yml/badge.svg?branch=main" alt="Verify"></a>
</p>

## Clé et canaux

Clé de signature sur [packages.bobine.fit/bobine.gpg](https://packages.bobine.fit/bobine.gpg). Canaux : `stable`, `beta`, `canary` (remplacer `stable` ci-dessous).

```text
B77D 96D7 2F84 F36A CAA3  F872 9CBF 497D 829E E15A
```

## <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Icons/distros/debian.svg" width="20" height="20" valign="middle" alt="Debian"> Debian, Ubuntu (APT)

```bash
url=https://packages.bobine.fit
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL "$url/bobine.gpg" \
  | sudo gpg --dearmor --yes -o /etc/apt/keyrings/bobine.gpg
echo "deb [signed-by=/etc/apt/keyrings/bobine.gpg] $url/debian stable main" \
  | sudo tee /etc/apt/sources.list.d/bobine.list > /dev/null
sudo apt update && sudo apt install bobine
```

## <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Icons/distros/fedora.svg" width="20" height="20" valign="middle" alt="Fedora"> Fedora 41+, RHEL 10 (DNF 5)

```bash
repo=https://packages.bobine.fit/fedora/bobine-stable.repo
sudo dnf config-manager addrepo --from-repofile="$repo"
sudo dnf install bobine
```

Fedora 39 et 40 (DNF 4) : `sudo dnf config-manager --add-repo "$repo"`.

## <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Icons/distros/arch.svg" width="20" height="20" valign="middle" alt="Arch Linux"> Arch Linux (pacman)

```bash
curl -fsSL https://packages.bobine.fit/bobine.gpg | sudo pacman-key --add -
sudo pacman-key --lsign-key B77D96D72F84F36ACAA3F8729CBF497D829EE15A
```

Ajouter à `/etc/pacman.conf`, puis lancer `sudo pacman -Syu bobine` :

```ini
[bobine]
SigLevel = Required DatabaseOptional
Server = https://packages.bobine.fit/arch/stable/$arch
```

## Licence

Consultation seule, tous droits réservés : [LICENSE](../../LICENSE).

Signaler une vulnérabilité : [SECURITY.md](../SECURITY.md). Contribuer : [CONTRIBUTING.md](../CONTRIBUTING.md).

## Sites liés

| Site | Contenu |
| :--- | :--- |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/logo_bobine_icon.png" width="20" height="20" valign="middle" alt="">&nbsp;**[bobine.fit](https://bobine.fit/fr)** | site |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/bobine-collaboration/main/docs/icons/bobine-collaboration.png" width="20" height="20" valign="middle" alt="">&nbsp;**[docs.bobine.fit](https://docs.bobine.fit)** | documentation (en anglais) |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/logo_bobine_icon.png" width="20" height="20" valign="middle" alt="">&nbsp;**[packages.bobine.fit](https://packages.bobine.fit/fr/)** | paquets Linux |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/logo_bobine_icon.png" width="20" height="20" valign="middle" alt="">&nbsp;**[security.bobine.fit](https://security.bobine.fit/fr/)** | contact sécurité |

## Dépôts liés

| Dépôt | Contenu |
| :--- | :--- |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/logo_bobine_icon.png" width="20" height="20" valign="middle" alt="Bobine">&nbsp;**[Bobine](https://github.com/FantasmaGlad/Bobine)** | application |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/logo_bobine_icon.png" width="20" height="20" valign="middle" alt="BobineWeb">&nbsp;**[BobineWeb](https://github.com/FantasmaGlad/BobineWeb)** | site |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/logo_bobine_icon.png" width="20" height="20" valign="middle" alt="bobine-packages">&nbsp;**[bobine-packages](https://github.com/FantasmaGlad/bobine-packages)** | dépôts de paquets Linux |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/logo_bobine_icon.png" width="20" height="20" valign="middle" alt="homebrew-bobine">&nbsp;**[homebrew-bobine](https://github.com/FantasmaGlad/homebrew-bobine)** | tap Homebrew macOS |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/logo_bobine_icon.png" width="20" height="20" valign="middle" alt="bobine-security">&nbsp;**[bobine-security](https://github.com/FantasmaGlad/bobine-security)** | page de contact sécurité |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/bobine-collaboration/main/docs/icons/bobine-collaboration.png" width="20" height="20" valign="middle" alt="bobine-collaboration">&nbsp;**[bobine-collaboration](https://github.com/FantasmaGlad/bobine-collaboration)** | documentation et suivi du travail |
