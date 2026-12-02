<div align="center">
  <img src="assets/hero.svg" width="100%" alt="Slasher — локальные продукты, Rust-ядро, ноль телеметрии" />
</div>

<div align="center">
  <a href="https://t.me/slasher_dev"><img alt="Devlog в Telegram" src="https://img.shields.io/badge/devlog-@slasher__dev-8c7cff?style=flat-square&logo=telegram&logoColor=white&labelColor=141826" /></a>
  <img alt="13 y.o." src="https://img.shields.io/badge/13_y.o.-Russia-141826?style=flat-square&labelColor=141826&color=1b2032" />
  <img alt="Rust" src="https://img.shields.io/badge/core-Rust-1b2032?style=flat-square&logo=rust&logoColor=white&labelColor=141826" />
  <img alt="Tauri" src="https://img.shields.io/badge/shell-Tauri_v2-1b2032?style=flat-square&logo=tauri&logoColor=white&labelColor=141826" />
  <img alt="Проекты" src="https://img.shields.io/badge/projects-6-1b2032?style=flat-square&labelColor=141826" />
</div>

<div align="center">
  <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=500&size=19&duration=3000&pause=800&color=8C7CFF&center=true&vCenter=true&width=820&height=42&lines=local-first+software;Rust+core+%C2%B7+TypeScript+shell;Windows+%C2%B7+Linux+%C2%B7+Android;no+cloud+%C2%B7+no+accounts+%C2%B7+no+telemetry" alt="local-first software, Rust core, Windows Linux Android, no cloud no accounts no telemetry" />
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

Мне 13, и я пишу софт, которым пользуюсь сам каждый день. Это не демки для галочки: у проектов есть установщики, релизы под три ОС, тесты, CI и раздел с честными ограничениями.

Основной язык — **Rust**, оболочка — **TypeScript**. Люблю нативные окна вместо Electron, SQLite вместо облака и Argon2id вместо фразы «пароли хранятся в зашифрованном виде».

<br />

<table>
  <tr>
    <td width="33%" valign="top">
      <b>Локально</b><br />
      <sub>Нет аккаунта — нет сервера, который однажды отключат. Данные лежат в файле рядом с приложением, и это можно проверить.</sub>
    </td>
    <td width="33%" valign="top">
      <b>Нативно</b><br />
      <sub>Tauri v2 и Rust вместо Chromium-обёртки: установщик меньше, память не утекает в пустоту, окно рисует система.</sub>
    </td>
    <td width="33%" valign="top">
      <b>Честно</b><br />
      <sub>У каждого проекта есть список того, что не работает, кому это не поможет и чем это грозит. Без «военной» защиты и маркетинга.</sub>
    </td>
  </tr>
</table>

<br />

<a id="projects"></a>

## Проекты

### [VoidVault](https://github.com/Dirfiks3/VoidVault) &nbsp;`v0.4.0`

<a href="https://github.com/Dirfiks3/VoidVault/releases/latest"><img src="assets/voidvault.png" width="100%" alt="VoidVault — офлайн-менеджер паролей и 2FA" /></a>

Офлайн-менеджер паролей и 2FA без аккаунтов, облака и телеметрии. Мастер-ключ живёт только в памяти Rust: Argon2id, AES-256-GCM, `mlock`/`VirtualLock`, автоблокировка. В 0.4.0 появились опциональный файл ключа, защита от захвата экрана (`WDA_EXCLUDEFROMCAPTURE` на Windows, `FLAG_SECURE` на Android) и воспроизводимый Nix devShell.

`Rust` · `Tauri v2` · `React 19` · `SQLite` · `Argon2id` · `AES-256-GCM` · `MIT`

<sub><a href="https://github.com/Dirfiks3/VoidVault/releases/latest">Windows · Linux · macOS</a> &nbsp;·&nbsp; 61 юнит-тест + source hygiene &nbsp;·&nbsp; SHA-256 и GitHub Attestations на каждый релиз</sub>

<br />
<br />

### [VoidCode](https://github.com/Dirfiks3/voidcode) &nbsp;`v2.1.4`

<a href="https://github.com/Dirfiks3/voidcode/releases/latest"><img src="assets/voidcode.png" width="100%" alt="VoidCode — локальная среда для работы с кодом и AI" /></a>

Локальная среда для кода и AI: Tauri v2 вместо Electron, встроенный CLI стартует на loopback-порту и умирает вместе с приложением. Liquid Glass, свои обои, редактор тем, Privacy Shield, полные русский и английский интерфейсы. Установщик для Windows — один `.exe`, без Node, Bun и ручного запуска сервера.

`Tauri v2` · `Rust` · `SolidJS` · `TypeScript` · `Bun` · `MIT`

<sub><a href="https://github.com/Dirfiks3/voidcode/releases/latest">Windows x64</a> &nbsp;·&nbsp; собрано на базе OpenCode &nbsp;·&nbsp; ~150 МБ установщик вместо Electron-гиганта</sub>

<br />
<br />

### [VoidTweaker](https://github.com/Dirfiks3/VoidTweaker) &nbsp;`v0.2.0`

<a href="https://github.com/Dirfiks3/VoidTweaker/releases/latest"><img src="assets/voidtweaker.svg" width="100%" alt="VoidTweaker — системный твикер для Windows 10 и 11" /></a>

Твикер Windows 10/11: реестр, службы, сеть, схема питания, NVIDIA/AMD, debloat и очистка. Перед первым изменением пишет `backup.json` — откат возвращает ровно исходное состояние, вплоть до сырых байт значения реестра. AMOLED-интерфейс, нижний док с liquid glass, никакого фонового агента.

`Rust` · `Tauri v2` · `React` · `TypeScript` · `winreg` · `windows-sys`

<sub><a href="https://github.com/Dirfiks3/VoidTweaker/releases/latest">Windows 10/11</a> &nbsp;·&nbsp; проприетарная лицензия &nbsp;·&nbsp; 7 экранов, полный бэкап и откат</sub>

<br />
<br />

### [VoidTrack](https://github.com/Dirfiks3/Voidtrack) &nbsp;`v0.2.0`

<a href="https://github.com/Dirfiks3/Voidtrack/releases/latest"><img src="assets/voidtrack.png" width="100%" alt="VoidTrack — приватный трекер привычек" /></a>

Приватный трекер привычек для Windows, Linux и Android. Данные — только в локальной SQLite, бэкап — собственный текстовый формат `.track`. Серии, heatmap на 13 недель, интерактивная 3D-неделя на three.js, напоминания с шаблонами, тихими часами и кнопкой «Отметил» прямо в уведомлении.

`Tauri v2` · `Rust` · `React 19` · `three.js` · `Zustand` · `Kotlin`

<sub><a href="https://github.com/Dirfiks3/Voidtrack/releases/latest">Windows · Linux · Android</a> &nbsp;·&nbsp; 100% offline &nbsp;·&nbsp; подписанный APK для ARM64</sub>

<br />

### Эксперименты

<table>
  <tr>
    <td width="34%" valign="top">
      <b><a href="https://github.com/Dirfiks3/voidroid">voidroid</a></b> <code>v1.0.0</code><br />
      <sub>Деблоатнутая и захардённая LineageOS 22.1 (Android 15) для Galaxy A51: ASLR и ptrace, TCP BBR, Quad9, watchdog против бутлупа, своя бутанимация и утилита <code>voidfetch</code>.</sub><br /><br />
      <sub><code>Shell</code> · <code>Android</code> · <code>LineageOS</code></sub>
    </td>
    <td width="34%" valign="top">
      <b><a href="https://github.com/Dirfiks3/lfs-gentoo-tui">lfs-gentoo-tui</a></b><br />
      <sub>Симулятор установки Linux From Scratch и Gentoo в браузере: реальные таймеры компиляции, живой лог ядра, выбор KDE/GNOME/XFCE/i3 и рабочий стол с окнами и терминалом.</sub><br /><br />
      <sub><code>Vanilla JS</code> · <code>CSS</code> · <code>без сборки</code></sub>
    </td>
    <td width="32%" valign="top">
      <b>Ещё в работе</b><br />
      <sub>Идеи на стыке локальных данных и нативного UI. Всё, что дойдёт до релиза, появится здесь с установщиком и честным списком ограничений.</sub>
    </td>
  </tr>
</table>

<br />

<a id="stack"></a>

## Стек

**Языки**

<img alt="Rust" src="https://img.shields.io/badge/-Rust-1b2032?style=flat-square&logo=rust&logoColor=white" />
<img alt="TypeScript" src="https://img.shields.io/badge/-TypeScript-1b2032?style=flat-square&logo=typescript&logoColor=white" />
<img alt="JavaScript" src="https://img.shields.io/badge/-JavaScript-1b2032?style=flat-square&logo=javascript&logoColor=white" />
<img alt="Kotlin" src="https://img.shields.io/badge/-Kotlin-1b2032?style=flat-square&logo=kotlin&logoColor=white" />
<img alt="Luau" src="https://img.shields.io/badge/-Luau-1b2032?style=flat-square" />
<img alt="Python" src="https://img.shields.io/badge/-Python-1b2032?style=flat-square&logo=python&logoColor=white" />
<img alt="Bash" src="https://img.shields.io/badge/-Bash-1b2032?style=flat-square&logo=gnubash&logoColor=white" />
<img alt="HTML5" src="https://img.shields.io/badge/-HTML5-1b2032?style=flat-square&logo=html5&logoColor=white" />
<img alt="CSS3" src="https://img.shields.io/badge/-CSS3-1b2032?style=flat-square&logo=css3&logoColor=white" />

**Фронтенд**

<img alt="React" src="https://img.shields.io/badge/-React_19-1b2032?style=flat-square&logo=react&logoColor=white" />
<img alt="SolidJS" src="https://img.shields.io/badge/-SolidJS-1b2032?style=flat-square&logo=solid&logoColor=white" />
<img alt="Vite" src="https://img.shields.io/badge/-Vite-1b2032?style=flat-square&logo=vite&logoColor=white" />
<img alt="Tailwind CSS" src="https://img.shields.io/badge/-Tailwind_v4-1b2032?style=flat-square&logo=tailwindcss&logoColor=white" />
<img alt="Zustand" src="https://img.shields.io/badge/-Zustand-1b2032?style=flat-square" />
<img alt="three.js" src="https://img.shields.io/badge/-three.js-1b2032?style=flat-square&logo=threedotjs&logoColor=white" />
<img alt="Motion" src="https://img.shields.io/badge/-Motion-1b2032?style=flat-square" />

**Нативно и данные**

<img alt="Tauri" src="https://img.shields.io/badge/-Tauri_v2-1b2032?style=flat-square&logo=tauri&logoColor=white" />
<img alt="SQLite" src="https://img.shields.io/badge/-SQLite-1b2032?style=flat-square&logo=sqlite&logoColor=white" />
<img alt="Android" src="https://img.shields.io/badge/-Android-1b2032?style=flat-square&logo=android&logoColor=white" />
<img alt="Argon2id" src="https://img.shields.io/badge/-Argon2id-1b2032?style=flat-square" />
<img alt="AES-256-GCM" src="https://img.shields.io/badge/-AES--256--GCM-1b2032?style=flat-square" />
<img alt="windows-sys" src="https://img.shields.io/badge/-windows--sys-1b2032?style=flat-square&logo=windows&logoColor=white" />
<img alt="WebView2" src="https://img.shields.io/badge/-WebView2-1b2032?style=flat-square&logo=microsoftedge&logoColor=white" />

**Инструменты**

<img alt="Cargo" src="https://img.shields.io/badge/-Cargo-1b2032?style=flat-square&logo=rust&logoColor=white" />
<img alt="pnpm" src="https://img.shields.io/badge/-pnpm-1b2032?style=flat-square&logo=pnpm&logoColor=white" />
<img alt="Bun" src="https://img.shields.io/badge/-Bun-1b2032?style=flat-square&logo=bun&logoColor=white" />
<img alt="Nix" src="https://img.shields.io/badge/-Nix-1b2032?style=flat-square&logo=nixos&logoColor=white" />
<img alt="Git" src="https://img.shields.io/badge/-Git-1b2032?style=flat-square&logo=git&logoColor=white" />
<img alt="GitHub Actions" src="https://img.shields.io/badge/-GitHub_Actions-1b2032?style=flat-square&logo=githubactions&logoColor=white" />
<img alt="Clippy" src="https://img.shields.io/badge/-Clippy-1b2032?style=flat-square" />
<img alt="cargo-audit" src="https://img.shields.io/badge/-cargo--audit-1b2032?style=flat-square" />

<br />

<div align="center">
  <img src="assets/stats.svg" width="100%" alt="6 проектов, 20 релизов, 4 платформы, 0 телеметрии" />
  <br />
  <sub>снимок на декабрь 2026</sub>
</div>

<br />

<a id="principles"></a>

## Принципы

1. **Локально по умолчанию.** Аккаунт и сервер — это точка отказа, которую нельзя починить. Данные живут в файле, который видно в проводнике.
2. **Нативные окна, не Electron.** Tauri v2 и Rust: меньше установщик, меньше памяти, меньше слоёв между кодом и системой.
3. **Ограничения написаны, а не спрятаны.** Если твик ломает достижения Xbox или защита не спасает от камеры — это будет в README, а не в мелком шрифте.
4. **Безопасность без театра.** Никаких anti-debug, anti-VM и обфускации. Только Argon2id, сравнение в constant-time, фиксация памяти и внятная модель угроз.
5. **Сборка проверяема.** CI на трёх ОС, `SHA256SUMS-*.txt` и GitHub Attestations: бинарник можно сверить с коммитом, а не верить на слово.

<br />

<a id="now"></a>

## Сейчас

- **VoidVault 0.4.0** — вышел 2 декабря 2026: Screen Shield, файл ключа, Nix devShell, 61 тест.
- **VoidCode 2.1.4** — локальная AI-среда с встроенным CLI, стабильный установщик для Windows.
- **VoidTweaker 0.2.0** — пет-проект, дальше проверка сборок на чистых Windows 10 и 11.
- **Учусь** — писать меньше кода, который потом придётся объяснять.

<br />

<a id="contacts"></a>

## Контакты

<div align="center">
  <a href="https://t.me/slasher_dev"><img alt="Telegram" src="https://img.shields.io/badge/Telegram-@slasher__dev-8c7cff?style=for-the-badge&logo=telegram&logoColor=white&labelColor=141826" /></a>
  <a href="https://github.com/Dirfiks3?tab=repositories"><img alt="GitHub" src="https://img.shields.io/badge/GitHub-Dirfiks3-1b2032?style=for-the-badge&logo=github&logoColor=white&labelColor=141826" /></a>
</div>

<br />

<div align="center">
  <sub>Пишу девлог в Telegram — там сборки, скриншоты и разборы того, что сломалось. Фидбек по любому проекту лучше всего в issue: так он не потеряется.</sub>
</div>

<br />

<div align="center">
  <img src="assets/footer.svg" width="100%" alt="No cloud, no telemetry, no accounts" />
</div>
