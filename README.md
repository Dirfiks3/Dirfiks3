<div align="center">
  <img src="assets/hero.svg" width="100%" alt="Slasher - local apps, Rust core, no telemetry" />
</div>

<div align="center">
  <a href="https://t.me/slasher_dev"><img alt="Devlog on Telegram" src="https://img.shields.io/badge/devlog-@slasher__dev-8c7cff?style=flat-square&logo=telegram&logoColor=white&labelColor=141826" /></a>
  <img alt="13 y.o." src="https://img.shields.io/badge/13_y.o.-Russia-141826?style=flat-square&labelColor=141826&color=1b2032" />
  <img alt="Rust" src="https://img.shields.io/badge/core-Rust-1b2032?style=flat-square&logo=rust&logoColor=white&labelColor=141826" />
  <img alt="Tauri" src="https://img.shields.io/badge/shell-Tauri_v2-1b2032?style=flat-square&logo=tauri&logoColor=white&labelColor=141826" />
  <img alt="Projects" src="https://img.shields.io/badge/projects-6-1b2032?style=flat-square&labelColor=141826" />
</div>

<div align="center">
  <sub><code>local-first</code> · <code>Rust core</code> · <code>Windows / Linux / Android</code> · <code>no cloud, no accounts, no telemetry</code></sub>
</div>

<div align="center">
  <a href="#live"><b>live</b></a> &nbsp;·&nbsp;
  <a href="#projects"><b>projects</b></a> &nbsp;·&nbsp;
  <a href="#stack"><b>stack</b></a> &nbsp;·&nbsp;
  <a href="#principles"><b>principles</b></a> &nbsp;·&nbsp;
  <a href="#now"><b>now</b></a> &nbsp;·&nbsp;
  <a href="#contacts"><b>contacts</b></a>
</div>

<br />

<a id="live"></a>

## Live studio

<div align="center">
  <img src="assets/studio.svg" width="100%" alt="Slasher pixel-art night studio with live Zelenodolsk weather and the latest GitHub commits" />
  <br />
  <sub><code>weather: Open-Meteo</code> · <code>commits: GitHub API</code> · <code>refreshed every 6 hours</code></sub>
</div>

<br />

<div align="center">
  <img src="assets/stats.svg" width="100%" alt="Live GitHub stats for Dirfiks3: commits, stars, repositories, streaks and main projects" />
</div>

<br />

<a id="about"></a>

## About

> **ABOUT**
>
> Slasher | #FckCSRC — Devlog: t.me/slasher_dev. Systems & security developer (Rust, C, ASM, TypeScript). Linux & Windows low-level tooling.

I'm 13, from Russia. I build software I actually use myself. Main language is Rust, UI is usually TypeScript. I make local apps: no accounts, no cloud, no telemetry. My projects have installers, releases, tests, and a clear list of limits.

<br />

<a id="projects"></a>

## Projects

### [VoidVault](https://github.com/Dirfiks3/VoidVault) &nbsp;`v0.4.0`

<a href="https://github.com/Dirfiks3/VoidVault/releases/latest"><img src="assets/voidvault.svg" width="100%" alt="VoidVault - offline password and 2FA manager" /></a>

Offline password and 2FA manager with no accounts, no cloud, and no telemetry. The master key stays in Rust memory only: Argon2id, AES-256-GCM, `mlock`/`VirtualLock`, auto-lock. Version 0.4.0 added an optional key file, screenshot protection (`WDA_EXCLUDEFROMCAPTURE` on Windows, `FLAG_SECURE` on Android), and a reproducible Nix devShell.

<sub>`Rust` `Tauri v2` `React 19` `SQLite` `Argon2id` `AES-256-GCM` · <a href="https://github.com/Dirfiks3/VoidVault/releases/latest">Win / Linux / macOS</a> · 61 tests + source hygiene · SHA-256 + attestations</sub>

<br />
<br />

### [VoidCode](https://github.com/Dirfiks3/voidcode) &nbsp;`v2.1.4`

<a href="https://github.com/Dirfiks3/voidcode/releases/latest"><img src="assets/voidcode.svg" width="100%" alt="VoidCode - local desktop app for code and AI" /></a>

Local desktop app for code and AI. It uses Tauri v2 instead of Electron. The bundled CLI starts on a local port and stops when the app closes. It has window blur, custom wallpapers, a theme editor, Privacy Shield, and full English and Russian UI. The Windows build is one `.exe` installer, with no Node, Bun, or manual server setup.

<sub>`Tauri v2` `Rust` `SolidJS` `TypeScript` `Bun` · <a href="https://github.com/Dirfiks3/voidcode/releases/latest">Windows x64</a> · based on OpenCode · ~150 MB installer</sub>

<br />
<br />

### [VoidTweaker](https://github.com/Dirfiks3/VoidTweaker) &nbsp;`v0.2.0`

<a href="https://github.com/Dirfiks3/VoidTweaker/releases/latest"><img src="assets/voidtweaker.svg" width="100%" alt="VoidTweaker - system tweaker for Windows 10 and 11" /></a>

Tweaker for Windows 10/11: registry, services, network, power plan, NVIDIA/AMD, debloat, and cleanup. Before the first change it writes `backup.json`. Rollback restores the original state, including raw registry value bytes. AMOLED UI, bottom dock, no background agent.

<sub>`Rust` `Tauri v2` `React` `TypeScript` `winreg` · <a href="https://github.com/Dirfiks3/VoidTweaker/releases/latest">Windows 10/11</a> · proprietary license · backup and rollback</sub>

<br />
<br />

### [VoidTrack](https://github.com/Dirfiks3/Voidtrack) &nbsp;`v0.2.0`

<a href="https://github.com/Dirfiks3/Voidtrack/releases/latest"><img src="assets/voidtrack.svg" width="100%" alt="VoidTrack - private habit tracker" /></a>

Private habit tracker for Windows, Linux, and Android. Data stays in local SQLite. Backups use a custom `.track` text format. It has streaks, a 13-week heatmap, an interactive 3D week view (three.js), reminders with templates, quiet hours, and a "Done" button in the notification.

<sub>`Tauri v2` `Rust` `React 19` `three.js` `Zustand` · <a href="https://github.com/Dirfiks3/Voidtrack/releases/latest">Win / Linux / Android</a> · 100% offline · signed APK</sub>

<br />

### Experiments

<table>
  <tr>
    <td width="50%" valign="top">
      <b><a href="https://github.com/Dirfiks3/voidroid">voidroid</a></b> <code>v1.0.0</code><br />
      <sub>Debloated and hardened LineageOS 22.1 (Android 15) for Galaxy A51: ASLR and ptrace hardening, TCP BBR, Quad9, bootloop watchdog, custom boot animation, and a <code>voidfetch</code> utility.</sub><br /><br />
      <sub><code>Shell</code> · <code>Android</code> · <code>LineageOS</code></sub>
    </td>
    <td width="50%" valign="top">
      <b><a href="https://github.com/Dirfiks3/lfs-gentoo-tui">lfs-gentoo-tui</a></b><br />
      <sub>Browser simulator of Linux From Scratch and Gentoo install: real compile timers, live kernel log, KDE/GNOME/XFCE/i3 choice, and a desktop with windows and a terminal.</sub><br /><br />
      <sub><code>Vanilla JS</code> · <code>CSS</code> · <code>no build step</code></sub>
    </td>
  </tr>
</table>

<br />

<a id="stack"></a>

## Stack

**Languages:** Rust, TypeScript, JavaScript, Kotlin, Luau, Python, Bash, HTML, CSS  
**Frontend:** React, SolidJS, Vite, Tailwind v4, Zustand, three.js, Motion  
**Native and data:** Tauri v2, SQLite, Android, Argon2id, AES-256-GCM, windows-sys, WebView2  
**Tools:** Cargo, pnpm, Bun, Nix, Git, GitHub Actions, Clippy, cargo-audit

<br />

<a id="principles"></a>

## Principles

1. **Local by default.** Accounts and servers can fail. Your data should be in a file you can see.
2. **Native windows, not Electron.** Tauri v2 and Rust mean a smaller installer, less memory use, and fewer layers between the app and the system.
3. **Limits are written down.** If a tweak breaks Xbox achievements or a protection does not stop a camera, that should be in the README, not hidden.
4. **Security without theater.** No fake anti-debug, anti-VM, or obfuscation. Use Argon2id, constant-time checks, memory locking, and a clear threat model.
5. **Builds you can verify.** CI on three OSes, `SHA256SUMS-*.txt`, and GitHub Attestations. You can check a binary against the commit.

<br />

<a id="now"></a>

## Now

- **VoidVault 0.4.0** was released on December 2, 2026: Screen Shield, key file, Nix devShell, 61 tests.
- **VoidCode 2.1.4** is a local AI app with a bundled CLI and a stable Windows installer.
- **VoidTweaker 0.2.0** is a pet project. Next step is testing builds on clean Windows 10 and 11 installs.
- **Learning** to write less code I'll have to explain later.

<br />

<a id="contacts"></a>

## Contacts

<div align="center">
  <a href="https://t.me/slasher_dev"><img alt="Telegram" src="https://img.shields.io/badge/Telegram-@slasher__dev-8c7cff?style=for-the-badge&logo=telegram&logoColor=white&labelColor=141826" /></a>
  <a href="https://github.com/Dirfiks3?tab=repositories"><img alt="GitHub" src="https://img.shields.io/badge/GitHub-Dirfiks3-1b2032?style=for-the-badge&logo=github&logoColor=white&labelColor=141826" /></a>
</div>

<br />

<div align="center">
  <sub>I post devlog updates on Telegram: builds, screenshots, and what broke. For feedback on a project, open an issue so it doesn't get lost.</sub>
</div>

<br />

<div align="center">
  <img src="assets/footer.svg" width="100%" alt="No cloud, no telemetry, no accounts" />
</div>
