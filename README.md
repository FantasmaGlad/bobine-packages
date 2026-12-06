<p align="center">
  <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/logo_bobine_icon.png" width="96" height="96" alt="Bobine">
</p>

<h1 align="center">bobine-packages</h1>

<p align="center">
  Signed APT, DNF and pacman repositories for <a href="https://github.com/FantasmaGlad/Bobine">Bobine</a>.
</p>

<p align="center">
  <a href="https://packages.bobine.fit">packages.bobine.fit</a>,
  <a href="https://packages.bobine.fit/bobine.gpg">Signing key</a>,
  <a href="docs/fr/README.md">Français</a>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/gitlab.svg" width="16" height="16" valign="middle" alt="GitLab">&nbsp;Backup copy: <a href="https://gitlab.com/FantasmaGlad/bobine-packages">GitLab</a>
</p>

<p align="center">
  <a href="https://github.com/FantasmaGlad/bobine-packages/actions/workflows/verify-repo.yml"><img src="https://github.com/FantasmaGlad/bobine-packages/actions/workflows/verify-repo.yml/badge.svg?branch=main" alt="Verify"></a>
</p>

## Key and channels

Signing key at [packages.bobine.fit/bobine.gpg](https://packages.bobine.fit/bobine.gpg). Channels: `stable`, `beta`, `canary` (replace `stable` below).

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

Fedora 39 and 40 (DNF 4): `sudo dnf config-manager --add-repo "$repo"`.

## <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Icons/distros/arch.svg" width="20" height="20" valign="middle" alt="Arch Linux"> Arch Linux (pacman)

```bash
curl -fsSL https://packages.bobine.fit/bobine.gpg | sudo pacman-key --add -
sudo pacman-key --lsign-key B77D96D72F84F36ACAA3F8729CBF497D829EE15A
```

Add to `/etc/pacman.conf`, then run `sudo pacman -Syu bobine`:

```ini
[bobine]
SigLevel = Required DatabaseOptional
Server = https://packages.bobine.fit/arch/stable/$arch
```

## License

View-only, all rights reserved: [LICENSE](LICENSE).

Report a vulnerability as described in [SECURITY.md](docs/SECURITY.md). Contributions: [CONTRIBUTING.md](docs/CONTRIBUTING.md).

## Related websites

| Website | Content |
| :--- | :--- |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/logo_bobine_icon.png" width="20" height="20" valign="middle" alt="">&nbsp;**[bobine.fit](https://bobine.fit)** | website |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/bobine-collaboration/main/docs/icons/bobine-collaboration.png" width="20" height="20" valign="middle" alt="">&nbsp;**[docs.bobine.fit](https://docs.bobine.fit)** | documentation |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/logo_bobine_icon.png" width="20" height="20" valign="middle" alt="">&nbsp;**[packages.bobine.fit](https://packages.bobine.fit)** | Linux packages |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/logo_bobine_icon.png" width="20" height="20" valign="middle" alt="">&nbsp;**[security.bobine.fit](https://security.bobine.fit)** | security contact |

## Related repositories

| Repository | Content |
| :--- | :--- |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/logo_bobine_icon.png" width="20" height="20" valign="middle" alt="Bobine">&nbsp;**[Bobine](https://github.com/FantasmaGlad/Bobine)** | application |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/logo_bobine_icon.png" width="20" height="20" valign="middle" alt="BobineWeb">&nbsp;**[BobineWeb](https://github.com/FantasmaGlad/BobineWeb)** | website |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/logo_bobine_icon.png" width="20" height="20" valign="middle" alt="bobine-packages">&nbsp;**[bobine-packages](https://github.com/FantasmaGlad/bobine-packages)** | Linux package repositories |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/logo_bobine_icon.png" width="20" height="20" valign="middle" alt="homebrew-bobine">&nbsp;**[homebrew-bobine](https://github.com/FantasmaGlad/homebrew-bobine)** | macOS Homebrew tap |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/Bobine/main/Assets/Images/logo_bobine_icon.png" width="20" height="20" valign="middle" alt="bobine-security">&nbsp;**[bobine-security](https://github.com/FantasmaGlad/bobine-security)** | security contact page |
| <img src="https://raw.githubusercontent.com/FantasmaGlad/bobine-collaboration/main/docs/icons/bobine-collaboration.png" width="20" height="20" valign="middle" alt="bobine-collaboration">&nbsp;**[bobine-collaboration](https://github.com/FantasmaGlad/bobine-collaboration)** | documentation and work tracking |
