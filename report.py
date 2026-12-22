"""Run the tests and regenerate docs/coverage.md using Python's line tracer."""

from pathlib import Path
import sys
import tempfile
import trace
import unittest


def run_tests():
    """Include module imports in the measurement by tracing discovery."""
    suite = unittest.defaultTestLoader.discover("tests")
    return unittest.TextTestRunner(verbosity=2).run(suite)


def write_report(counts, test_count):
    """Report every module under fourier/, including any that were never imported."""
    sources = sorted(Path("fourier").rglob("*.py"))
    files = {str(path.resolve()) for path in sources}
    app_counts = {key: value for key, value in counts.items() if key[0] in files}
    for filename in files:
        # A zero-count sentinel outside the source ensures trace lists untested files.
        app_counts[filename, 0] = 0

    rows = [
        "# Fourier package line coverage", "",
        f"Python {sys.version.split()[0]} · {test_count} tests passed · `python3 report.py`",
        "", "Python’s `trace` module counts executed lines. Branches are not measured.",
        "", "| Module | Hit | Executable | Coverage | Missed lines |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    details = [
        "", "## Execution counts", "",
        "Each number before a line is its execution count. A `>>>>>>` marker means "
        "the tests missed an executable line. Blank counts indicate non-executable lines.",
    ]
    total_hits = total_lines = 0
    with tempfile.TemporaryDirectory() as output:
        trace.CoverageResults(counts=app_counts).write_results(coverdir=output)
        for path in sources:
            name = ".".join(path.with_suffix("").parts)
            lines = (Path(output) / f"{name}.cover").read_text().splitlines()
            missing = [str(i) for i, line in enumerate(lines, 1) if line.startswith(">>>>>>")]
            hits = sum(line.partition(":")[0].strip().isdigit() for line in lines)
            size = hits + len(missing)
            if size:
                details.extend(["", f"### {name}", "", "```text"])
                details.extend(line.rstrip() for line in lines)
                details.append("```")
            total_hits += hits
            total_lines += size
            percent = f"{hits / size:.1%}" if size else "—"
            rows.append(f"| [{name}](../{path}) | {hits} | {size} | {percent} | "
                        f"{', '.join(missing) or '—'} |")
    rows.append(f"| **Total** | **{total_hits}** | **{total_lines}** | "
                f"**{total_hits / total_lines:.1%}** | |")
    Path("docs/coverage.md").write_text("\n".join(rows + details) + "\n", encoding="utf-8")
    print(rows[-1])


if __name__ == "__main__":
    tracer = trace.Trace(count=True, trace=False, ignoredirs=[sys.prefix, sys.base_prefix])
    result = tracer.runfunc(run_tests)
    if not result.wasSuccessful():
        raise SystemExit(1)
    write_report(tracer.results().counts, result.testsRun)
