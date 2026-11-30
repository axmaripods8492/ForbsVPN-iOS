<div align="center">

# Forbs VPN · iOS

**Современный VPN-клиент для iPhone на базе sing-box**

[![iOS Build](https://github.com/axmaripods8492/ForbsVPN-iOS/actions/workflows/forbs-ios.yml/badge.svg)](https://github.com/axmaripods8492/ForbsVPN-iOS/actions/workflows/forbs-ios.yml)
![Platform](https://img.shields.io/badge/platform-iOS-111111?logo=apple)
![Architecture](https://img.shields.io/badge/architecture-ARM64-555555)
![Status](https://img.shields.io/badge/status-development-orange)
![Signing](https://img.shields.io/badge/build-unsigned-lightgrey)

[Сборки](https://github.com/axmaripods8492/ForbsVPN-iOS/actions) · [Сообщить об ошибке](https://github.com/axmaripods8492/ForbsVPN-iOS/issues/new) · [English](docs/README.en.md) · [Deutsch](docs/README.de.md) · [Español](docs/README.es.md) · [Français](docs/README.fr.md) · [中文](docs/README.zh.md) · [Türkçe](docs/README.tr.md) · [Português](docs/README.pt.md)

</div>

---

## О проекте

Forbs VPN для iOS — проект адаптации VPN-клиента под устройства Apple с использованием нативного ядра sing-box (Libbox) и Apple Network Extension.

Репозиторий содержит конфигурацию облачной сборки. Исходный код приложения и VPN-ядра загружается из проектов SagerNet во время выполнения GitHub Actions.

> **Статус:** экспериментальная сборка. На текущем этапе изменяется отображаемое название приложения; интерфейс остаётся от sing-box. Совместимость с подписками Forbs VPN и работоспособность на реальном iPhone ещё требуют проверки.

## Возможности и цели

| Возможность | Статус |
| --- | --- |
| Нативная сборка iOS ARM64 | Настроена в CI |
| VPN-ядро Libbox | Предусмотрена компиляция из исходников |
| Packet Tunnel Provider | Проверяется при упаковке |
| VLESS / REALITY, VMess, Trojan | Возможности базового ядра; тестирование интеграции предстоит |
| Импорт профилей и подписок Forbs VPN | Требует проверки |
| Собственный интерфейс Forbs VPN | Запланирован |
| Подписанная версия для установки | Запланирована |

## Скачать сборку

[Releases](https://github.com/axmaripods8492/ForbsVPN-iOS/releases) — опубликованные версии. После успешной CI-сборки отдельный workflow готовит черновик предварительного релиза с IPA, APP, контрольными суммами и снимками исходников. Перед публикацией требуется проверка лицензий и сборки. Если автоматический запуск не состоялся, используйте Publish unsigned iOS prerelease с ID успешного запуска.


1. Откройте [GitHub Actions](https://github.com/axmaripods8492/ForbsVPN-iOS/actions).
2. Выберите последний **успешный** запуск Forbs VPN iOS (unsigned).
3. В разделе **Artifacts** скачайте архив `ForbsVPN-iOS-unsigned`.

| Файл | Назначение |
| --- | --- |
| `ForbsVPN-unsigned.ipa` | Неподписанный пакет iOS |
| `ForbsVPN.app.zip` | Архив с нативным приложением |
| `BUILD-NOTES.txt` | Версии исходного кода и сведения о сборке |
| `LICENSE-*.txt` | Лицензии исходных проектов |

Файлы появятся только после успешного завершения сборки. Для скачивания артефактов может потребоваться вход в GitHub.

## Исправление вылета при запуске

Сборка [46254651222](https://github.com/axmaripods8492/ForbsVPN-iOS/actions/runs/46254651222) успешно скомпилирована и содержит проверку App Groups перед инициализацией VPN-ядра. При отсутствии общего контейнера приложение показывает диагностику вместо запуска VPN. Скачивайте новый артефакт из Actions; предыдущий релиз `ios-build-46189131691` не содержит этой проверки. Исправление пока не подтверждено на физическом iPhone.

При переподписи нужны действительные разрешения App Groups и Network Extension, одинаковая авторизованная группа для приложения и VPN-расширения и согласованные идентификаторы в Info.plist. Если iOS закрывает приложение до появления экрана, откройте Настройки → Конфиденциальность и безопасность → Аналитика и улучшения → Данные аналитики и найдите свежий отчёт о сбое ForbsVPN или sing-box (не публикуйте личные данные). Укажите используемый способ подписи и версию iOS.

## Установка

Неподписанный IPA или .app нельзя установить на обычный iPhone напрямую. Необходимы действительная подпись, provisioning profiles и разрешения Network Extension для приложения и его VPN-расширения. Простая переподпись без требуемых entitlements не гарантирует работу VPN.

Целевое устройство для первоначального тестирования — iPhone 13 (ARM64). Минимальная версия iOS определяется исходным проектом и SDK; совместимость пока не подтверждена.

## Сборка без Mac

Вкладка **Actions → Forbs VPN iOS (unsigned) → Run workflow** позволяет запустить сборку на облачном macOS runner.

Конвейер выполняет следующие операции:

- Получает исходный код Apple-клиента и sing-box.
- Устанавливает Go-инструменты и компилирует Libbox.xcframework.
- Собирает схему SFI через Xcode для физических устройств iOS.
- Проверяет наличие ARM64-бинарника и Packet Tunnel Extension.
- Упаковывает IPA и .app, публикует артефакты.

[Конфигурация CI](.github/workflows/forbs-ios.yml)

## Безопасность и обратная связь

Не публикуйте в Issues, логах сборки или коммитах VPN-ключи, приватные ссылки подписок, API-токены, сертификаты и пароли. При сообщении об ошибке укажите модель устройства, версию iOS, номер сборки и обезличенный журнал ошибки.

Проект находится в разработке; независимый аудит безопасности и проверка сетевых утечек пока не проведены.

## Исходные проекты и лицензия

Forbs VPN iOS использует следующие открытые проекты:

- [SagerNet/sing-box-for-apple](https://github.com/SagerNet/sing-box-for-apple) — нативный Apple-клиент.
- [SagerNet/sing-box](https://github.com/SagerNet/sing-box) — сетевое ядро.

Авторские права на базовые компоненты принадлежат их авторам. Apple-клиент распространяется на условиях GPL-3.0-or-later; условия ядра указаны в его [LICENSE](https://github.com/SagerNet/sing-box/blob/testing/LICENSE). При распространении бинарных сборок необходимо соблюдать применимые лицензии, включая предоставление соответствующего исходного кода и сохранение уведомлений об авторских правах. Точные коммиты базовых проектов фиксируются в BUILD-NOTES.txt.

Forbs VPN не является официальным продуктом SagerNet или Apple.

---

## English

**Forbs VPN for iOS** is an experimental ARM64 build based on sing-box and its native Apple client. This repository provides a GitHub Actions build pipeline that compiles Libbox and packages an unsigned IPA and .app archive.

The current build changes the display name only. A custom UI, on-device testing, subscription compatibility and signed distribution are still pending. Successful build artifacts are available in [Actions](https://github.com/axmaripods8492/ForbsVPN-iOS/actions). Valid signing and Network Extension entitlements are required for installation and VPN operation.

---

<div align="center">

**Forbs VPN** · iOS Development

</div>
