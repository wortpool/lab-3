# Звіт до лабораторної роботи №3

## Проєкт

Створено окремий frontend MVP **UniDone** на Vite. Застосунок підтримує додавання задач, зміну статусу задач і збереження стану в `localStorage`.

## Обов'язкові команди

- `npm run dev` - запуск dev-сервера.
- `npm run build` - створення production-збірки.
- `npm run preview` - локальний запуск папки `dist/`.
- `npm run lint` - запуск ESLint.

## Докази

![Структура dist](docs/assets/dist-structure.png)

![Результат lint](docs/assets/lint-result.png)

## Порівняння розмірів

| Папка | Розмір |
|---|---:|
| `src/` | 7.7 KB |
| `dist/` | 15.1 KB |

## Змінні оточення

У `.env` задано `VITE_APP_STATUS=Development`, а в `.env.production` - `VITE_APP_STATUS=Production`.
Значення виводиться в інтерфейсі через `import.meta.env.VITE_APP_STATUS` як бейдж `Mode`.
Після `npm run build` і `npm run preview` застосунок показує `Mode: Production`.
У dev-режимі через `npm run dev` застосунок показує `Mode: Development`.

## Перевірка production preview

Після `npm run preview` у браузері перевірено, що нова задача додається через форму, лічильники оновлюються, а після перезавантаження сторінки додана задача залишається на дошці. Це підтверджує роботу MVP і `localStorage` у production-збірці.

## Гігієна репозиторію

Файл `.env`, папки `node_modules/` і `dist/` додано до `.gitignore`. Файл `.env.production` можна додати до Git, бо він містить лише несекретне значення режиму.

## Контрольні запитання

1. `dist/` додають у `.gitignore`, бо це згенерований артефакт, який відтворюється командою `npm run build`.
2. Хеші в назвах JS/CSS потрібні для cache busting і коректного кешування браузером.
3. `dependencies` потрібні для роботи застосунку, а `devDependencies` - для розробки, лінтингу, тестів і збірки.
4. Без етапу збірки сервер може віддати сирцеві модулі, env-змінні та assets у форматі, який не готовий для production.
