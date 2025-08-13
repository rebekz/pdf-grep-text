#!/usr/bin/env python3
"""
PDF Grep Tool - Search for text patterns in PDF files
Usage: python pdf_grep_text.py <pdf_file> <pattern> [options]
"""

import argparse
import re
import sys
from pathlib import Path
from typing import List, Tuple, Iterator
import pdfplumber


class PDFGrep:
    def __init__(self, case_sensitive: bool = True, whole_word: bool = False, 
                 line_numbers: bool = False, context_lines: int = 0):
        self.case_sensitive = case_sensitive
        self.whole_word = whole_word
        self.line_numbers = line_numbers
        self.context_lines = context_lines
    
    def extract_text_by_pages(self, pdf_path: str) -> Iterator[Tuple[int, str]]:
        """Extract text from PDF, yielding (page_number, text) tuples."""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    text = page.extract_text()
                    if text:
                        yield page_num, text
        except Exception as e:
            raise RuntimeError(f"Error reading PDF file '{pdf_path}': {e}")
    
    def prepare_pattern(self, pattern: str) -> re.Pattern:
        """Prepare regex pattern based on options."""
        flags = 0 if self.case_sensitive else re.IGNORECASE
        
        if self.whole_word:
            pattern = r'\b' + re.escape(pattern) + r'\b'
        else:
            pattern = re.escape(pattern)
        
        return re.compile(pattern, flags)
    
    def search_in_text(self, text: str, pattern: re.Pattern, page_num: int) -> List[str]:
        """Search for pattern in text and return formatted matches."""
        lines = text.split('\n')
        matches = []
        
        for line_num, line in enumerate(lines, 1):
            if pattern.search(line):
                # Format the output line
                output_parts = []
                
                # Add filename prefix (like grep)
                output_parts.append(f"Page {page_num}")
                
                # Add line number if requested
                if self.line_numbers:
                    output_parts.append(f"Line {line_num}")
                
                # Add the actual line content
                formatted_line = ":".join(output_parts) + ":" + line.strip()
                matches.append(formatted_line)
                
                # Add context lines if requested
                if self.context_lines > 0:
                    # Add before context
                    start_ctx = max(0, line_num - 1 - self.context_lines)
                    for ctx_line_num in range(start_ctx, line_num - 1):
                        if 0 <= ctx_line_num < len(lines):
                            ctx_parts = output_parts[:-1] + [f"Line {ctx_line_num + 1}"]
                            ctx_formatted = ":".join(ctx_parts) + "-" + lines[ctx_line_num].strip()
                            matches.insert(-1, ctx_formatted)
                    
                    # Add after context
                    end_ctx = min(len(lines), line_num + self.context_lines)
                    for ctx_line_num in range(line_num, end_ctx):
                        if 0 <= ctx_line_num < len(lines):
                            ctx_parts = output_parts[:-1] + [f"Line {ctx_line_num + 1}"]
                            ctx_formatted = ":".join(ctx_parts) + "-" + lines[ctx_line_num].strip()
                            matches.append(ctx_formatted)
        
        return matches
    
    def grep_pdf(self, pdf_path: str, pattern_str: str) -> List[str]:
        """Main grep function that searches for pattern in PDF."""
        if not Path(pdf_path).exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        pattern = self.prepare_pattern(pattern_str)
        all_matches = []
        
        for page_num, page_text in self.extract_text_by_pages(pdf_path):
            matches = self.search_in_text(page_text, pattern, page_num)
            all_matches.extend(matches)
        
        return all_matches


def main():
    parser = argparse.ArgumentParser(
        description="Search for text patterns in PDF files (like grep for PDFs)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s document.pdf "Regional 1"
  %(prog)s document.pdf "error" -i -n
  %(prog)s document.pdf "important" -w -C 2
        """
    )
    
    parser.add_argument('pdf_file', help='PDF file to search in')
    parser.add_argument('pattern', help='Text pattern to search for')
    parser.add_argument('-i', '--ignore-case', action='store_true',
                       help='Ignore case distinctions')
    parser.add_argument('-w', '--word-regexp', action='store_true',
                       help='Match whole words only')
    parser.add_argument('-n', '--line-number', action='store_true',
                       help='Print line numbers')
    parser.add_argument('-C', '--context', type=int, default=0, metavar='NUM',
                       help='Print NUM lines of context around matches')
    parser.add_argument('-c', '--count', action='store_true',
                       help='Print only a count of matching lines')
    parser.add_argument('-q', '--quiet', action='store_true',
                       help='Suppress normal output; exit status indicates success')
    
    args = parser.parse_args()
    
    try:
        # Create PDF grep instance
        pdf_grep = PDFGrep(
            case_sensitive=not args.ignore_case,
            whole_word=args.word_regexp,
            line_numbers=args.line_number,
            context_lines=args.context
        )
        
        # Search for pattern
        matches = pdf_grep.grep_pdf(args.pdf_file, args.pattern)
        
        if args.count:
            print(len(matches))
        elif args.quiet:
            # Just set exit status
            sys.exit(0 if matches else 1)
        else:
            # Print matches
            for match in matches:
                print(match)
        
        # Set exit status
        sys.exit(0 if matches else 1)
        
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(2)
    except RuntimeError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(2)
    except KeyboardInterrupt:
        sys.exit(130)


if __name__ == "__main__":
    main()