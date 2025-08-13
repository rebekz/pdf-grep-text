import os
import sys
import subprocess
from pathlib import Path

import pytest
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

# Ensure project root is importable so tests can import pdf_grep_text when run from the tests directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
	sys.path.insert(0, str(PROJECT_ROOT))

from pdf_grep_text import search_pdf


def create_sample_pdf(output_path: Path) -> None:
	c = canvas.Canvas(str(output_path), pagesize=letter)

	# Page 1
	textobject = c.beginText()
	textobject.setTextOrigin(50, 750)
	page1_lines = [
		"Regional 1 is here",
		"Another line of text",
	]
	for line in page1_lines:
		textobject.textLine(line)
	c.drawText(textobject)
	c.showPage()

	# Page 2
	textobject = c.beginText()
	textobject.setTextOrigin(50, 750)
	page2_lines = [
		"Something else entirely",
		"regional 1 appears again",
	]
	for line in page2_lines:
		textobject.textLine(line)
	c.drawText(textobject)

	c.save()


def test_search_pdf_case_sensitive(tmp_path: Path):
	pdf_path = tmp_path / "sample.pdf"
	create_sample_pdf(pdf_path)

	results = search_pdf(str(pdf_path), "Regional 1")
	assert len(results) == 1

	# Expect first page, first line contains the match
	first = results[0]
	# Format: <file>:<page>:<line>:<text>
	parts = first.split(":", 3)
	assert parts[0] == str(pdf_path)
	assert parts[1] == "1"  # page 1
	assert parts[2] == "1"  # line 1
	assert parts[3].startswith("Regional 1 is here")


def test_search_pdf_ignore_case(tmp_path: Path):
	pdf_path = tmp_path / "sample.pdf"
	create_sample_pdf(pdf_path)

	results = search_pdf(str(pdf_path), "Regional 1", ignore_case=True)
	# Should match on page 1 (exact case) and page 2 (different case)
	assert len(results) == 2

	pages = [int(line.split(":", 3)[1]) for line in results]
	assert sorted(pages) == [1, 2]


def test_cli_invocation(tmp_path: Path):
	pdf_path = tmp_path / "sample.pdf"
	create_sample_pdf(pdf_path)

	cmd = [sys.executable, str(Path.cwd() / "pdf_grep_text.py"), str(pdf_path), "Regional 1"]
	proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
	assert proc.returncode in (0, 1)
	# Expect at least one match and one line of output
	stdout_lines = [line for line in proc.stdout.splitlines() if line.strip()]
	assert len(stdout_lines) == 1
	assert stdout_lines[0].endswith("Regional 1 is here")