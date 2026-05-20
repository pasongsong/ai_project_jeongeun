from __future__ import annotations

import csv
from dataclasses import dataclass
from html import escape
from pathlib import Path


CANONICAL_HEADERS = ["name", "age", "blood_pressure"]
HEADER_ALIASES = {
    "name": "name",
    "age": "age",
    "bp": "blood_pressure",
    "blood_pressure": "blood_pressure",
}
FIELD_LABELS = {
    "name": "이름",
    "age": "나이",
    "blood_pressure": "혈압",
}


@dataclass
class ExcludedRow:
    line_number: int
    raw: dict[str, str]
    reasons: list[str]


def resolve_input_path() -> Path:
    project_dir = Path(__file__).resolve().parent
    candidates = [
        project_dir.parent / "hello.txt",
        project_dir / "hello.txt",
    ]

    for candidate in candidates:
        if candidate.exists():
            return candidate

    searched_paths = ", ".join(str(path) for path in candidates)
    raise FileNotFoundError(f"hello.txt file was not found. Checked: {searched_paths}")


def normalize_headers(headers: list[str]) -> list[str]:
    normalized_headers: list[str] = []

    for header in headers:
        key = header.strip().lower()
        normalized_header = HEADER_ALIASES.get(key)
        if normalized_header is None:
            raise ValueError(f"Unsupported CSV header: {header}")
        normalized_headers.append(normalized_header)

    if normalized_headers != CANONICAL_HEADERS:
        raise ValueError(
            f"Unexpected CSV headers. Expected {CANONICAL_HEADERS}, got {headers}"
        )

    return normalized_headers


def check_required_text(field_name: str, raw_value: str | None) -> tuple[str, list[str]]:
    if raw_value is None:
        return "", [f"{field_name} 값이 비어 있습니다."]

    stripped_value = raw_value.strip()
    if stripped_value:
        return stripped_value, []

    if raw_value == "":
        return "", [f"{field_name} 값이 비어 있습니다. (쉼표는 있지만 값이 없음)"]

    return "", [f"{field_name} 값이 비어 있습니다. (공백만 있는 값)"]


def parse_number(value: str) -> int | None:
    try:
        return int(value)
    except ValueError:
        return None


def validate_row(line_number: int, raw_row: list[str]) -> tuple[dict[str, int | str] | None, ExcludedRow | None]:
    padded_row = (raw_row + [""] * len(CANONICAL_HEADERS))[: len(CANONICAL_HEADERS)]
    record = dict(zip(CANONICAL_HEADERS, padded_row))
    reasons: list[str] = []

    name, name_reasons = check_required_text(FIELD_LABELS["name"], record.get("name"))
    age_text, age_reasons = check_required_text(FIELD_LABELS["age"], record.get("age"))
    blood_pressure_text, blood_pressure_reasons = check_required_text(
        FIELD_LABELS["blood_pressure"],
        record.get("blood_pressure"),
    )

    reasons.extend(name_reasons)
    reasons.extend(age_reasons)
    reasons.extend(blood_pressure_reasons)

    age_value = None
    blood_pressure_value = None

    if age_text:
        age_value = parse_number(age_text)
        if age_value is None:
            reasons.append("나이 컬럼에 숫자가 아닌 값이 들어 있습니다.")

    if blood_pressure_text:
        blood_pressure_value = parse_number(blood_pressure_text)
        if blood_pressure_value is None:
            reasons.append("혈압 컬럼에 숫자가 아닌 값이 들어 있습니다.")

    if len(raw_row) > len(CANONICAL_HEADERS):
        reasons.append("예상한 컬럼 수보다 많은 값이 들어 있습니다.")

    if reasons:
        return None, ExcludedRow(
            line_number=line_number,
            raw={
                "name": raw_row[0] if len(raw_row) > 0 else "",
                "age": raw_row[1] if len(raw_row) > 1 else "",
                "blood_pressure": raw_row[2] if len(raw_row) > 2 else "",
            },
            reasons=reasons,
        )

    return {
        "name": name,
        "age": age_value,
        "blood_pressure": blood_pressure_value,
    }, None


def preprocess_csv(file_path: Path) -> tuple[list[dict[str, int | str]], list[ExcludedRow]]:
    valid_rows: list[dict[str, int | str]] = []
    excluded_rows: list[ExcludedRow] = []

    with file_path.open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.reader(csv_file)
        headers = next(reader, [])
        normalize_headers(headers)

        for line_number, raw_row in enumerate(reader, start=2):
            valid_row, excluded_row = validate_row(line_number, raw_row)
            if valid_row is not None:
                valid_rows.append(valid_row)
            elif excluded_row is not None:
                excluded_rows.append(excluded_row)

    return valid_rows, excluded_rows


def build_result_html(total_count: int, excluded_count: int, valid_rows: list[dict[str, int | str]]) -> str:
    table_rows = "\n".join(
        [
            "          <tr>"
            f"<td>{escape(str(row['name']))}</td>"
            f"<td>{row['age']}</td>"
            f"<td>{row['blood_pressure']}</td>"
            "</tr>"
            for row in valid_rows
        ]
    )

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>환자 혈압 데이터 테이블</title>
  <style>
    :root {{
      color-scheme: light;
      --bg: #f4efe6;
      --panel: #fffdf8;
      --text: #1f2933;
      --muted: #52606d;
      --line: #d9cbb8;
      --accent: #b85c38;
      --accent-soft: #f5dfd3;
    }}

    * {{
      box-sizing: border-box;
    }}

    body {{
      margin: 0;
      font-family: "Segoe UI", sans-serif;
      background:
        radial-gradient(circle at top right, rgba(184, 92, 56, 0.14), transparent 30%),
        linear-gradient(180deg, #f7f1e8 0%, #f1e7da 100%);
      color: var(--text);
    }}

    .page {{
      max-width: 960px;
      margin: 0 auto;
      padding: 48px 20px 64px;
    }}

    .hero {{
      background: var(--panel);
      border: 1px solid rgba(184, 92, 56, 0.18);
      border-radius: 24px;
      padding: 32px;
      box-shadow: 0 20px 50px rgba(31, 41, 51, 0.08);
    }}

    h1 {{
      margin: 0 0 12px;
      font-size: clamp(2rem, 4vw, 3rem);
    }}

    .description {{
      margin: 0;
      color: var(--muted);
      font-size: 1.05rem;
    }}

    .stats {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 16px;
      margin: 24px 0 32px;
    }}

    .stat-card {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 20px;
      padding: 20px;
    }}

    .stat-label {{
      display: block;
      color: var(--muted);
      font-size: 0.95rem;
      margin-bottom: 8px;
    }}

    .stat-value {{
      font-size: 2rem;
      font-weight: 700;
      color: var(--accent);
    }}

    .table-panel {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 24px;
      overflow: hidden;
      box-shadow: 0 18px 40px rgba(31, 41, 51, 0.08);
    }}

    .table-wrap {{
      overflow-x: auto;
    }}

    table {{
      width: 100%;
      border-collapse: collapse;
      min-width: 480px;
    }}

    thead {{
      background: var(--accent);
      color: #ffffff;
    }}

    th,
    td {{
      padding: 16px 18px;
      text-align: left;
      border-bottom: 1px solid #eadfce;
    }}

    tbody tr:nth-child(even) {{
      background: var(--accent-soft);
    }}

    tbody tr:hover {{
      background: #fbeadf;
    }}

    .empty {{
      padding: 24px;
      color: var(--muted);
    }}
  </style>
</head>
<body>
  <main class="page">
    <section class="hero">
      <h1>환자 혈압 데이터 테이블</h1>
      <p class="description">결측치가 없는 정상 데이터만 표시합니다.</p>
    </section>

    <section class="stats" aria-label="데이터 요약">
      <article class="stat-card">
        <span class="stat-label">전체 데이터 수</span>
        <strong class="stat-value">{total_count}</strong>
      </article>
      <article class="stat-card">
        <span class="stat-label">제외된 데이터 수</span>
        <strong class="stat-value">{excluded_count}</strong>
      </article>
      <article class="stat-card">
        <span class="stat-label">정상 데이터 수</span>
        <strong class="stat-value">{len(valid_rows)}</strong>
      </article>
    </section>

    <section class="table-panel" aria-label="정상 데이터 테이블">
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th scope="col">이름</th>
              <th scope="col">나이</th>
              <th scope="col">혈압</th>
            </tr>
          </thead>
          <tbody>
{table_rows if table_rows else '            <tr><td class="empty" colspan="3">표시할 정상 데이터가 없습니다.</td></tr>'}
          </tbody>
        </table>
      </div>
    </section>
  </main>
</body>
</html>
"""


def write_result_html(output_path: Path, html: str) -> None:
    output_path.write_text(html, encoding="utf-8")


def main() -> None:
    input_path = resolve_input_path()
    output_path = Path(__file__).resolve().parent / "result.html"

    valid_rows, excluded_rows = preprocess_csv(input_path)
    total_count = len(valid_rows) + len(excluded_rows)

    html = build_result_html(
        total_count=total_count,
        excluded_count=len(excluded_rows),
        valid_rows=valid_rows,
    )
    write_result_html(output_path, html)

    print(f"Generated file: {output_path}")
    print(f"Total rows: {total_count}")
    print(f"Excluded rows: {len(excluded_rows)}")
    print(f"Valid rows: {len(valid_rows)}")
    if excluded_rows:
        print("Excluded row reasons:")
        for row in excluded_rows:
            print(f"line {row.line_number}: {', '.join(row.reasons)}")


if __name__ == "__main__":
    main()
