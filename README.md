<div align="center">
  <img src="assets/hero.svg" width="100%" alt="Slasher - локальные продукты, Rust-ядро, ноль телеметрии" />
</div>

<div align="center">
  <a href="https://t.me/slasher_dev"><img alt="Devlog в Telegram" src="https://img.shields.io/badge/devlog-@slasher__dev-8c7cff?style=flat-square&logo=telegram&logoColor=white&labelColor=141826" /></a>
  <img alt="13 y.o." src="https://img.shields.io/badge/13_y.o.-Russia-141826?style=flat-square&labelColor=141826&color=1b2032" />
  <img alt="Rust" src="https://img.shields.io/badge/core-Rust-1b2032?style=flat-square&logo=rust&logoColor=white&labelColor=141826" />
  <img alt="Tauri" src="https://img.shields.io/badge/shell-Tauri_v2-1b2032?style=flat-square&logo=tauri&logoColor=white&labelColor=141826" />
  <img alt="Проекты" src="https://img.shields.io/badge/projects-6-1b2032?style=flat-square&labelColor=141826" />
</div>

<div align="center">
  <sub><code>local-first</code> · <code>Rust core</code> · <code>Windows / Linux / Android</code> · <code>no cloud, no accounts, no telemetry</code></sub>
</div>

<div align="center">
  <a href="#projects"><b>проекты</b></a> &nbsp;·&nbsp;
  <a href="#stack"><b>стек</b></a> &nbsp;·&nbsp;
  <a href="#principles"><b>принципы</b></a> &nbsp;·&nbsp;
  <a href="#now"><b>сейчас</b></a> &nbsp;·&nbsp;
  <a href="#contacts"><b>контакты</b></a>
</div>

<br />

## Кто это

Мне 13 (неа), пишу софт, которым пользуюсь сам, мейн язык - Rust, оболочка - TypeScript. делаю локальные ПО: без аккаунтов, без облака, без телеметрии, без дерьма вообщем. У проектов есть установщики, релизы, тесты и честный список ограничений.

<br />

<a id="projects"></a>

## Проекты

### [VoidVault](https://github.com/Dirfiks3/VoidVault) &nbsp;`v0.4.0`

<a href="https://github.com/Dirfiks3/VoidVault/releases/latest"><img src="assets/voidvault.svg" width="100%" alt="VoidVault - офлайн-менеджер паролей и 2FA" /></a>

Офлайн-менеджер паролей и 2FA без аккаунтов, облака и телеметрии. Мастер-ключ живёт только в памяти Rust: Argon2id, AES-256-GCM, `mlock`/`VirtualLock`, автоблокировка. В 0.4.0 появились опциональный файл ключа, защита от захвата экрана (`WDA_EXCLUDEFROMCAPTURE` на Windows, `FLAG_SECURE` на Android) и воспроизводимый Nix devShell.

<sub>`Rust` `Tauri v2` `React 19` `SQLite` `Argon2id` `AES-256-GCM` · <a href="https://github.com/Dirfiks3/VoidVault/releases/latest">Win / Linux / macOS</a> · 61 тест + source hygiene · SHA-256 + attestations</sub>

<br />
<br />

### [VoidCode](https://github.com/Dirfiks3/voidcode) &nbsp;`v2.1.4`

<a href="https://github.com/Dirfiks3/voidcode/releases/latest"><img src="assets/voidcode.svg" width="100%" alt="VoidCode - локальная среда для работы с кодом и AI" /></a>

Локальная среда для кода и AI: Tauri v2 вместо Electron, встроенный CLI стартует на loopback-порту и умирает вместе с приложением. Liquid Glass, свои обои, редактор тем, Privacy Shield, полные русский и английский интерфейсы. Установщик для Windows - один `.exe`, без Node, Bun и ручного запуска сервера.

<sub>`Tauri v2` `Rust` `SolidJS` `TypeScript` `Bun` · <a href="https://github.com/Dirfiks3/voidcode/releases/latest">Windows x64</a> · на базе OpenCode · ~150 МБ установщик</sub>

<br />
<br />

### [VoidTweaker](https://github.com/Dirfiks3/VoidTweaker) &nbsp;`v0.2.0`

<a href="https://github.com/Dirfiks3/VoidTweaker/releases/latest"><img src="assets/voidtweaker.svg" width="100%" alt="VoidTweaker - системный твикер для Windows 10 и 11" /></a>

Твикер Windows 10/11: реестр, службы, сеть, схема питания, NVIDIA/AMD, debloat и очистка. Перед первым изменением пишет `backup.json` - откат возвращает ровно исходное состояние, вплоть до сырых байт значения реестра. AMOLED-интерфейс, нижний док с liquid glass, никакого фонового агента.

<sub>`Rust` `Tauri v2` `React` `TypeScript` `winreg` · <a href="https://github.com/Dirfiks3/VoidTweaker/releases/latest">Windows 10/11</a> · проприетарная лицензия · бэкап и откат</sub>

<br />
<br />

### [VoidTrack](https://github.com/Dirfiks3/Voidtrack) &nbsp;`v0.2.0`

<a href="https://github.com/Dirfiks3/Voidtrack/releases/latest"><img src="assets/voidtrack.svg" width="100%" alt="VoidTrack - приватный трекер привычек" /></a>

Приватный трекер привычек для Windows, Linux и Android. Данные - только в локальной SQLite, бэкап - собственный текстовый формат `.track`. Серии, heatmap на 13 недель, интерактивная 3D-неделя на three.js, напоминания с шаблонами, тихими часами и кнопкой «Отметил» прямо в уведомлении.

<sub>`Tauri v2` `Rust` `React 19` `three.js` `Zustand` · <a href="https://github.com/Dirfiks3/Voidtrack/releases/latest">Win / Linux / Android</a> · 100% offline · подписанный APK</sub>

<br />

### Эксперименты

<table>
  <tr>
    <td width="50%" valign="top">
      <b><a href="https://github.com/Dirfiks3/voidroid">voidroid</a></b> <code>v1.0.0</code><br />
      <sub>Деблоатнутая и захардённая LineageOS 22.1 (Android 15) для Galaxy A51: ASLR и ptrace, TCP BBR, Quad9, watchdog против бутлупа, своя бутанимация и утилита <code>voidfetch</code>.</sub><br /><br />
      <sub><code>Shell</code> · <code>Android</code> · <code>LineageOS</code></sub>
    </td>
    <td width="50%" valign="top">
      <b><a href="https://github.com/Dirfiks3/lfs-gentoo-tui">lfs-gentoo-tui</a></b><br />
      <sub>Симулятор установки Linux From Scratch и Gentoo в браузере: реальные таймеры компиляции, живой лог ядра, выбор KDE/GNOME/XFCE/i3 и рабочий стол с окнами и терминалом.</sub><br /><br />
      <sub><code>Vanilla JS</code> · <code>CSS</code> · <code>без сборки</code></sub>
    </td>
  </tr>
</table>

<br />

<a id="stack"></a>

## Стек

**Языки:** Rust, TypeScript, JavaScript, Kotlin, Luau, Python, Bash, HTML, CSS  
**Фронтенд:** React, SolidJS, Vite, Tailwind v4, Zustand, three.js, Motion  
**Нативно и данные:** Tauri v2, SQLite, Android, Argon2id, AES-256-GCM, windows-sys, WebView2  
**Инструменты:** Cargo, pnpm, Bun, Nix, Git, GitHub Actions, Clippy, cargo-audit

<br />

<div align="center">
  <img src="assets/stats.svg" width="100%" alt="6 проектов, 20 релизов, 4 платформы, 0 телеметрии" />
  <br />
  <sub>снимок на декабрь 2026</sub>
</div>

<br />

<a id="principles"></a>

## Принципы

1. **Локально по умолчанию.** Аккаунт и сервер - это точка отказа, которую нельзя починить. Данные живут в файле, который видно в проводнике.
2. **Нативные окна, не Electron.** Tauri v2 и Rust: меньше установщик, меньше памяти, меньше слоёв между кодом и системой.
3. **Ограничения написаны, а не спрятаны.** Если твик ломает достижения Xbox или защита не спасает от камеры - это будет в README, а не в мелком шрифте.
4. **Безопасность без театра.** Никаких anti-debug, anti-VM и обфускации. Только Argon2id, сравнение в constant-time, фиксация памяти и внятная модель угроз.
5. **Сборка проверяема.** CI на трёх ОС, `SHA256SUMS-*.txt` и GitHub Attestations: бинарник можно сверить с коммитом, а не верить на слово.

<br />

<a id="now"></a>

## Сейчас

- **VoidVault 0.4.0** - вышел 2 декабря 2026: Screen Shield, файл ключа, Nix devShell, 61 тест.
- **VoidCode 2.1.4** - локальная AI-среда с встроенным CLI, стабильный установщик для Windows.
- **VoidTweaker 0.2.0** - пет-проект, дальше проверка сборок на чистых Windows 10 и 11.
- **Учусь** - писать меньше кода, который потом придётся объяснять.

<br />

<a id="contacts"></a>

## Контакты

<div align="center">
  <a href="https://t.me/slasher_dev"><img alt="Telegram" src="https://img.shields.io/badge/Telegram-@slasher__dev-8c7cff?style=for-the-badge&logo=telegram&logoColor=white&labelColor=141826" /></a>
  <a href="https://github.com/Dirfiks3?tab=repositories"><img alt="GitHub" src="https://img.shields.io/badge/GitHub-Dirfiks3-1b2032?style=for-the-badge&logo=github&logoColor=white&labelColor=141826" /></a>
</div>

<br />

<div align="center">
  <sub>Пишу девлог в Telegram - там сборки, скриншоты и разборы того, что сломалось. Фидбек по любому проекту лучше всего в issue: так он не потеряется.</sub>
</div>

<br />

<div align="center">
  <img src="assets/footer.svg" width="100%" alt="No cloud, no telemetry, no accounts" />
</div>
