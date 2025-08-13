#!/usr/bin/env python3
import argparse
import io
import os
import re
import sys
from typing import Generator, Iterable, List, Tuple, Optional, Pattern

from pdfminer.converter import TextConverter
from pdfminer.layout import LAParams
from pdfminer.pdfdocument import PDFTextExtractionNotAllowed
from pdfminer.pdfinterp import PDFResourceManager, PDFPageInterpreter
from pdfminer.pdfpage import PDFPage
from pdfminer.pdfparser import PDFParser
from pdfminer.pdfdocument import PDFDocument


def iterate_pdf_lines(pdf_path: str, laparams: Optional[LAParams] = None) -> Generator[Tuple[int, int, str], None, None]:
	"""Yield (page_number, line_number, line_text) for each line of text in the PDF.

	The function streams pages one-by-one to minimize memory usage.
	"""
	with open(pdf_path, "rb") as file_handle:
		parser = PDFParser(file_handle)
		document = PDFDocument(parser)

		if not document.is_extractable:
			raise PDFTextExtractionNotAllowed("Text extraction is not allowed for this PDF")

		resource_manager = PDFResourceManager()
		if laparams is None:
			laparams = LAParams()

		for page_index, page in enumerate(PDFPage.create_pages(document), start=1):
			string_buffer = io.StringIO()
			converter = TextConverter(resource_manager, string_buffer, laparams=laparams)
			interpreter = PDFPageInterpreter(resource_manager, converter)

			interpreter.process_page(page)
			page_text = string_buffer.getvalue()

			converter.close()
			string_buffer.close()

			for line_index, line_text in enumerate(page_text.splitlines(), start=1):
				yield page_index, line_index, line_text


def compile_pattern(pattern: str, ignore_case: bool, fixed_strings: bool) -> Pattern[str]:
	flags = re.IGNORECASE if ignore_case else 0
	if fixed_strings:
		pattern = re.escape(pattern)
	return re.compile(pattern, flags)


def format_match(pdf_path: str, page_number: int, line_number: int, line_text: str) -> str:
	return f"{pdf_path}:{page_number}:{line_number}:{line_text}"


def search_pdf(
	pdf_path: str,
	pattern: str,
	*,
	ignore_case: bool = False,
	fixed_strings: bool = False,
	laparams: Optional[LAParams] = None,
) -> List[str]:
	"""Search for a pattern in a PDF and return formatted matching lines.

	Returned format: "<file>:<page>:<line>:<text>"
	"""
	compiled = compile_pattern(pattern, ignore_case, fixed_strings)
	results: List[str] = []
	for page_number, line_number, line_text in iterate_pdf_lines(pdf_path, laparams):
		if compiled.search(line_text):
			results.append(format_match(pdf_path, page_number, line_number, line_text))
	return results


def main(argv: Iterable[str] | None = None) -> int:
	parser = argparse.ArgumentParser(description="Grep text within a PDF file (page-aware)")
	parser.add_argument("pdf_file", help="Path to the PDF file")
	parser.add_argument("pattern", help="Pattern to search for (regex by default)")
	parser.add_argument(
		"-i",
		"--ignore-case",
		action="store_true",
		help="Ignore case distinctions in the pattern and input",
	)
	parser.add_argument(
		"-F",
		"--fixed-strings",
		action="store_true",
		help="Interpret pattern as a literal string instead of a regular expression",
	)
	args = parser.parse_args(list(argv) if argv is not None else None)

	pdf_path = os.path.abspath(args.pdf_file)
	try:
		matches = search_pdf(
			pdf_path,
			args.pattern,
			ignore_case=args.ignore_case,
			fixed_strings=args.fixed_strings,
		)
		for line in matches:
			# Print as-is for piping/processing
			print(line)
		return 0 if matches else 1
	except FileNotFoundError:
		print(f"pdf_grep_text: file not found: {pdf_path}", file=sys.stderr)
		return 2
	except PDFTextExtractionNotAllowed as exc:
		print(f"pdf_grep_text: text extraction not allowed: {pdf_path}: {exc}", file=sys.stderr)
		return 3
	except Exception as exc:
		print(f"pdf_grep_text: error processing {pdf_path}: {exc}", file=sys.stderr)
		return 4


if __name__ == "__main__":
	sys.exit(main())