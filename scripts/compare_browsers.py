"""Run the Selenium suite on Chrome, Firefox, and Edge and generate a comparison report."""

from __future__ import annotations

import argparse
import html
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = ROOT_DIR / "reports"
DEFAULT_BROWSERS = ["chrome", "firefox", "edge"]


@dataclass
class CaseResult:
    name: str
    status: str
    duration_sec: float
    message: str = ""


@dataclass
class BrowserSummary:
    browser: str
    return_code: int
    total: int
    passed: int
    failed: int
    errors: int
    skipped: int
    duration_sec: float
    cases: list[CaseResult]


def _normalize_case_name(raw_name: str) -> str:
    return re.sub(r"\[[^\]]+\]$", "", raw_name)


def run_browser_suite(browser: str, headed: bool) -> int:
    xml_path = REPORTS_DIR / f"{browser}.xml"
    html_path = REPORTS_DIR / f"{browser}.html"
    cmd = [
        sys.executable,
        "-m",
        "pytest",
        f"--browsers={browser}",
        f"--junitxml={xml_path}",
        f"--html={html_path}",
        "--self-contained-html",
    ]
    if headed:
        cmd.append("--headed")

    print(f"\n=== Running suite on {browser.upper()} ===")
    proc = subprocess.run(cmd, cwd=ROOT_DIR)
    return proc.returncode


def parse_junit_xml(browser: str, return_code: int, xml_path: Path) -> BrowserSummary:
    if not xml_path.exists():
        return BrowserSummary(
            browser=browser,
            return_code=return_code,
            total=0,
            passed=0,
            failed=0,
            errors=1,
            skipped=0,
            duration_sec=0.0,
            cases=[],
        )

    tree = ET.parse(xml_path)
    root = tree.getroot()
    suite = root if root.tag == "testsuite" else root.find("testsuite")
    if suite is None:
        return BrowserSummary(browser, return_code, 0, 0, 0, 1, 0, 0.0, [])

    cases: list[CaseResult] = []
    passed = failed = errors = skipped = 0
    for tc in suite.findall("testcase"):
        name = _normalize_case_name(tc.attrib.get("name", "unknown"))
        dur = float(tc.attrib.get("time", "0") or 0)
        failure = tc.find("failure")
        error = tc.find("error")
        skip = tc.find("skipped")

        if failure is not None:
            status = "FAIL"
            failed += 1
            msg = (failure.attrib.get("message") or failure.text or "").splitlines()[0][:140]
        elif error is not None:
            status = "ERROR"
            errors += 1
            msg = (error.attrib.get("message") or error.text or "").splitlines()[0][:140]
        elif skip is not None:
            status = "SKIP"
            skipped += 1
            msg = (skip.attrib.get("message") or "").splitlines()[0][:140]
        else:
            status = "PASS"
            passed += 1
            msg = ""

        cases.append(CaseResult(name=name, status=status, duration_sec=dur, message=msg))

    total = len(cases)
    duration_sec = float(suite.attrib.get("time", "0") or sum(c.duration_sec for c in cases))
    return BrowserSummary(
        browser=browser,
        return_code=return_code,
        total=total,
        passed=passed,
        failed=failed,
        errors=errors,
        skipped=skipped,
        duration_sec=duration_sec,
        cases=cases,
    )


def write_markdown_report(summaries: list[BrowserSummary], output_path: Path) -> str:
    all_test_names: list[str] = []
    for s in summaries:
        for c in s.cases:
            if c.name not in all_test_names:
                all_test_names.append(c.name)

    lines = [
        "# Cross-Browser Selenium Comparison Report",
        "",
        "## Browser Summary",
        "",
        "| Browser | Total | Passed | Failed | Errors | Skipped | Total Time (s) |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for s in summaries:
        lines.append(
            f"| {s.browser.capitalize()} | {s.total} | {s.passed} | {s.failed} | {s.errors} | {s.skipped} | {s.duration_sec:.2f} |"
        )

    lines.extend(["", "## Test Case Matrix", ""])
    header = "| Test Case | " + " | ".join(s.browser.capitalize() for s in summaries) + " |"
    sep = "| :--- | " + " | ".join(":---" for _ in summaries) + " |"
    lines.extend([header, sep])

    lookup = {s.browser: {c.name: c for c in s.cases} for s in summaries}
    for test_name in all_test_names:
        row_cells = [f"`{test_name}`"]
        for s in summaries:
            c = lookup[s.browser].get(test_name)
            if c is None:
                row_cells.append("N/A")
            elif c.message:
                row_cells.append(f"{c.status} ({c.duration_sec:.2f}s) - {c.message}")
            else:
                row_cells.append(f"{c.status} ({c.duration_sec:.2f}s)")
        lines.append("| " + " | ".join(row_cells) + " |")

    content = "\n".join(lines) + "\n"
    output_path.write_text(content, encoding="utf-8")
    return content


def write_html_report(summaries: list[BrowserSummary], output_path: Path) -> None:
    all_test_names: list[str] = []
    for s in summaries:
        for c in s.cases:
            if c.name not in all_test_names:
                all_test_names.append(c.name)

    lookup = {s.browser: {c.name: c for c in s.cases} for s in summaries}

    summary_rows = "\n".join(
        f"<tr><td><strong>{html.escape(s.browser.capitalize())}</strong></td>"
        f"<td>{s.total}</td><td>{s.passed}</td><td>{s.failed}</td>"
        f"<td>{s.errors}</td><td>{s.skipped}</td><td>{s.duration_sec:.2f}s</td></tr>"
        for s in summaries
    )

    matrix_headers = "".join(f"<th>{html.escape(s.browser.capitalize())}</th>" for s in summaries)
    matrix_rows = []
    for test_name in all_test_names:
        cells = [f"<td><code>{html.escape(test_name)}</code></td>"]
        for s in summaries:
            c = lookup[s.browser].get(test_name)
            if c is None:
                cells.append("<td>N/A</td>")
            else:
                badge_class = "pass" if c.status == "PASS" else "fail"
                note = f"<div class='msg'>{html.escape(c.message)}</div>" if c.message else ""
                cells.append(
                    f"<td><span class='badge {badge_class}'>{c.status}</span> "
                    f"({c.duration_sec:.2f}s){note}</td>"
                )
        matrix_rows.append("<tr>" + "".join(cells) + "</tr>")

    doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Cross-Browser Selenium Comparison</title>
  <style>
    body {{ font-family: system-ui, -apple-system, sans-serif; margin: 2rem; color: #1f2937; }}
    h1, h2 {{ margin-bottom: 0.75rem; }}
    table {{ border-collapse: collapse; width: 100%; margin-bottom: 2rem; }}
    th, td {{ border: 1px solid #d1d5db; padding: 0.6rem 0.75rem; text-align: left; vertical-align: top; }}
    th {{ background: #f3f4f6; }}
    .badge {{ display: inline-block; padding: 0.15rem 0.45rem; border-radius: 4px; font-weight: 600; font-size: 0.8rem; }}
    .pass {{ background: #dcfce7; color: #166534; }}
    .fail {{ background: #fee2e2; color: #991b1b; }}
    .msg {{ margin-top: 0.25rem; font-size: 0.8rem; color: #7f1d1d; }}
  </style>
</head>
<body>
  <h1>Cross-Browser Selenium Comparison Report</h1>
  <h2>Browser Summary</h2>
  <table>
    <thead>
      <tr><th>Browser</th><th>Total</th><th>Passed</th><th>Failed</th><th>Errors</th><th>Skipped</th><th>Total Time</th></tr>
    </thead>
    <tbody>
      {summary_rows}
    </tbody>
  </table>
  <h2>Test Case Matrix</h2>
  <table>
    <thead>
      <tr><th>Test Case</th>{matrix_headers}</tr>
    </thead>
    <tbody>
      {"".join(matrix_rows)}
    </tbody>
  </table>
</body>
</html>
"""
    output_path.write_text(doc, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run and compare Selenium tests across browsers.")
    parser.add_argument(
        "--browsers",
        default=",".join(DEFAULT_BROWSERS),
        help="Comma-separated browsers (default: chrome,firefox,edge)",
    )
    parser.add_argument(
        "--headed",
        action="store_true",
        help="Run browsers visibly instead of headless mode.",
    )
    parser.add_argument(
        "--parse-only",
        action="store_true",
        help="Skip test execution and regenerate comparison from existing XML reports.",
    )
    args = parser.parse_args()

    browsers = [b.strip().lower() for b in args.browsers.split(",") if b.strip()]
    invalid = [b for b in browsers if b not in DEFAULT_BROWSERS]
    if not browsers or invalid:
        parser.error(
            f"Unsupported or empty browser list: {browsers}. Choose from {DEFAULT_BROWSERS}."
        )

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    summaries: list[BrowserSummary] = []
    overall_rc = 0
    for browser in browsers:
        rc = 0 if args.parse_only else run_browser_suite(browser, headed=args.headed)
        if rc != 0:
            overall_rc = rc
        summaries.append(parse_junit_xml(browser, rc, REPORTS_DIR / f"{browser}.xml"))

    md_text = write_markdown_report(summaries, REPORTS_DIR / "comparison.md")
    write_html_report(summaries, REPORTS_DIR / "comparison.html")
    print("\n" + md_text)
    print(f"Saved reports to: {REPORTS_DIR / 'comparison.md'} and {REPORTS_DIR / 'comparison.html'}")
    return overall_rc


if __name__ == "__main__":
    raise SystemExit(main())
