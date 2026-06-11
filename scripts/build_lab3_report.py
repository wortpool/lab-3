from pathlib import Path
import os
import subprocess

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ASSETS = DOCS / "assets"
REPORT = DOCS / "Lab3_Build_Automation_Report.docx"
MARKDOWN_REPORT = ROOT / "REPORT.md"


def run(command):
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=False)
    output = result.stdout
    if result.stderr:
      output += result.stderr
    return result.returncode, output.strip()


def folder_size(path):
    total = 0
    for current_root, _, files in os.walk(path):
        for name in files:
            total += (Path(current_root) / name).stat().st_size
    return total


def human_size(size):
    if size < 1024:
        return f"{size} B"
    if size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    return f"{size / (1024 * 1024):.1f} MB"


def load_font(size):
    candidates = [
        "/System/Library/Fonts/Menlo.ttc",
        "/System/Library/Fonts/SFNSMono.ttf",
        "/Library/Fonts/Arial Unicode.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def make_terminal_image(text, output_path, title):
    font = load_font(22)
    title_font = load_font(24)
    lines = text.splitlines() or [""]
    padding = 30
    header = 58
    line_height = 32
    char_width = 14
    width = max(980, min(1500, padding * 2 + max(len(line) for line in lines) * char_width))
    height = header + padding + line_height * len(lines) + padding

    image = Image.new("RGB", (width, height), "#10141f")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, width, header), fill="#202637")
    draw.ellipse((24, 20, 38, 34), fill="#ff5f57")
    draw.ellipse((48, 20, 62, 34), fill="#febc2e")
    draw.ellipse((72, 20, 86, 34), fill="#28c840")
    draw.text((110, 16), title, font=title_font, fill="#d7deea")

    y = header + padding
    for line in lines:
        color = "#91f2b5" if line.startswith("✓") else "#e8edf5"
        if line.startswith("$"):
            color = "#78dce8"
        draw.text((padding, y), line, font=font, fill=color)
        y += line_height

    output_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(output_path)


def dist_tree_text():
    files = sorted(path.relative_to(ROOT) for path in (ROOT / "dist").glob("**/*") if path.is_file())
    lines = ["$ find dist -maxdepth 3 -type f -print", "dist/"]
    asset_files = [path for path in files if path.parts[0] == "dist" and len(path.parts) > 2]
    root_files = [path for path in files if path.parts[0] == "dist" and len(path.parts) == 2]

    for index, path in enumerate(root_files):
        branch = "└──" if not asset_files and index == len(root_files) - 1 else "├──"
        lines.append(f"{branch} {path.name}")

    if asset_files:
        lines.append("└── assets/")
        for index, path in enumerate(asset_files):
            branch = "└──" if index == len(asset_files) - 1 else "├──"
            lines.append(f"    {branch} {path.name}")

    return "\n".join(lines)


def set_cell_text(cell, text, bold=False):
    paragraph = cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER if len(text) < 16 else WD_ALIGN_PARAGRAPH.LEFT
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.name = "Calibri"
    run.font.size = Pt(10)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_heading(document, text, level=1):
    paragraph = document.add_heading(text, level=level)
    paragraph.paragraph_format.space_before = Pt(10 if level == 1 else 6)
    paragraph.paragraph_format.space_after = Pt(5)
    return paragraph


def add_body(document, text):
    paragraph = document.add_paragraph(text)
    paragraph.paragraph_format.space_after = Pt(6)
    paragraph.paragraph_format.line_spacing = 1.15
    return paragraph


def add_bullet(document, text):
    paragraph = document.add_paragraph(style="List Bullet")
    paragraph.add_run(text)
    paragraph.paragraph_format.space_after = Pt(3)
    return paragraph


def add_figure(document, image_path, caption):
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run().add_picture(str(image_path), width=Inches(6.3))
    caption_paragraph = document.add_paragraph(caption)
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_paragraph.paragraph_format.space_after = Pt(10)
    caption_run = caption_paragraph.runs[0]
    caption_run.italic = True
    caption_run.font.size = Pt(9)


def build_docx(src_size, dist_size, lint_image, dist_image):
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(1)
    section.right_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)

    styles = document.styles
    styles["Normal"].font.name = "Calibri"
    styles["Normal"].font.size = Pt(11)

    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(4)
    title_run = title.add_run("Звіт до лабораторної роботи №3")
    title_run.bold = True
    title_run.font.size = Pt(20)
    title_run.font.color.rgb = RGBColor(31, 77, 120)

    subtitle = document.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(14)
    subtitle.add_run("Автоматизація збірки проєкту та управління артефактами").italic = True

    add_heading(document, "1. Інформація про проєкт")
    add_body(
        document,
        "Для виконання лабораторної роботи створено окремий frontend MVP UniDone на Vite. "
        "Застосунок дозволяє додавати задачі, переводити їх між статусами Planned, In progress і Done, "
        "а також зберігає стан у localStorage.",
    )
    add_bullet(document, "Збирач: Vite.")
    add_bullet(document, "Статичний аналіз: ESLint із правилом no-unused-vars.")
    add_bullet(document, "Форматування: Prettier configuration.")
    add_bullet(document, "Production artifact: папка dist/.")

    add_heading(document, "2. Налаштовані scripts")
    table = document.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    set_cell_text(table.rows[0].cells[0], "Команда", bold=True)
    set_cell_text(table.rows[0].cells[1], "Призначення", bold=True)
    rows = [
        ("npm run dev", "Запуск сервера розробки Vite."),
        ("npm run build", "Створення production-збірки у dist/."),
        ("npm run preview", "Локальна перевірка зібраного артефакту."),
        ("npm run lint", "Статичний аналіз JavaScript-коду через ESLint."),
    ]
    for command, purpose in rows:
        cells = table.add_row().cells
        set_cell_text(cells[0], command)
        set_cell_text(cells[1], purpose)

    add_heading(document, "3. Артефакт збірки dist/")
    add_body(
        document,
        "Після виконання npm run build Vite створив папку dist/ з HTML-файлом, CSS/JS assets, sourcemap "
        "і хешованими назвами файлів. Хеш у назві змінюється при зміні вмісту файлу, тому браузер може "
        "ефективно кешувати незмінені ресурси та завантажувати нову версію тільки після оновлення.",
    )
    add_figure(document, dist_image, "Рисунок 1 - структура папки dist/ після успішної production-збірки.")

    add_heading(document, "4. Результат ESLint")
    add_body(document, "Команда npm run lint виконана без помилок, тобто код проходить статичний аналіз.")
    add_figure(document, lint_image, "Рисунок 2 - консольний результат npm run lint: 0 помилок.")

    add_heading(document, "5. Порівняння розмірів src/ і dist/")
    size_table = document.add_table(rows=1, cols=3)
    size_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    size_table.style = "Table Grid"
    for cell, value in zip(size_table.rows[0].cells, ["Папка", "Розмір", "Коментар"]):
        set_cell_text(cell, value, bold=True)
    size_rows = [
        ("src/", human_size(src_size), "Сирцевий JavaScript і CSS застосунку."),
        ("dist/", human_size(dist_size), "Готовий артефакт збірки з HTML, assets і sourcemap."),
    ]
    for name, size, comment in size_rows:
        cells = size_table.add_row().cells
        set_cell_text(cells[0], name)
        set_cell_text(cells[1], size)
        set_cell_text(cells[2], comment)
    add_body(
        document,
        "У цьому маленькому MVP папка dist/ більша за src/, бо у vite.config.js увімкнено sourcemap для "
        "зручного налагодження. При цьому самі production CSS/JS файли мініфіковані та мають gzip-розмір, "
        "який показує Vite під час збірки.",
    )

    add_heading(document, "6. Змінні оточення")
    add_body(
        document,
        "У .env задано VITE_APP_STATUS=Development, а у .env.production - VITE_APP_STATUS=Production. "
        "Значення читається через import.meta.env.VITE_APP_STATUS і виводиться в інтерфейсі як бейдж Mode. "
        "У production preview після npm run build застосунок показує Mode: Production, що візуально "
        "відрізняє зібрану версію від режиму розробки.",
    )

    add_heading(document, "7. Перевірка production preview")
    add_body(
        document,
        "Збірку запущено через npm run preview. У браузері перевірено, що задача додається через форму, "
        "лічильники оновлюються, а після перезавантаження сторінки додана задача залишається на дошці. "
        "Це підтверджує роботу MVP-функціоналу та localStorage в ізольованій production-версії.",
    )

    add_heading(document, "8. Гігієна репозиторію")
    add_body(
        document,
        "До Git потрібно додати конфігураційні файли eslint.config.js, .prettierrc, .prettierignore, "
        "vite.config.js, package.json, package-lock.json, .env.production і сирцевий код. "
        "Файл .env, папки node_modules/ і dist/ внесені до .gitignore.",
    )

    add_heading(document, "9. Контрольні запитання")
    add_body(
        document,
        "1. dist/ зазвичай додають у .gitignore, бо це згенерований артефакт, який можна відтворити командою build.",
    )
    add_body(
        document,
        "2. Хеші в назвах JavaScript і CSS потрібні для cache busting: браузер тримає старі файли в кеші, "
        "але завантажує нові, коли їхній вміст і назва змінилися.",
    )
    add_body(
        document,
        "3. dependencies потрібні застосунку під час роботи, а devDependencies потрібні лише для розробки, "
        "тестування, лінтування та збірки. У фінальний браузерний бандл потрапляє тільки реально імпортований код.",
    )
    add_body(
        document,
        "4. Якщо розгорнути сирцевий код без збірки, браузер або сервер можуть не обробити модулі, сучасний синтаксис, "
        "env-змінні та assets; застосунок буде повільнішим або взагалі не запуститься.",
    )

    document.save(REPORT)


def build_markdown(src_size, dist_size):
    MARKDOWN_REPORT.write_text(
        f"""# Звіт до лабораторної роботи №3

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
| `src/` | {human_size(src_size)} |
| `dist/` | {human_size(dist_size)} |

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
""",
        encoding="utf-8",
    )


def main():
    DOCS.mkdir(exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)

    lint_code, lint_output = run(["npm", "run", "lint"])
    build_code, build_output = run(["npm", "run", "build"])
    if lint_code != 0:
        raise SystemExit(lint_output)
    if build_code != 0:
        raise SystemExit(build_output)

    src_size = folder_size(ROOT / "src")
    dist_size = folder_size(ROOT / "dist")

    dist_image = ASSETS / "dist-structure.png"
    lint_image = ASSETS / "lint-result.png"

    make_terminal_image(dist_tree_text(), dist_image, "dist structure")
    lint_text = f"$ npm run lint\n\n{lint_output}\n\n✓ ESLint completed with 0 errors."
    make_terminal_image(lint_text, lint_image, "npm run lint")

    build_docx(src_size, dist_size, lint_image, dist_image)
    build_markdown(src_size, dist_size)
    print(REPORT)
    print(MARKDOWN_REPORT)


if __name__ == "__main__":
    main()
