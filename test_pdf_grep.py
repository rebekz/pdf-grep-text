#!/usr/bin/env python3
"""
Unit tests for PDF Grep Tool
"""

import unittest
import tempfile
import os
import sys
from pathlib import Path
from unittest.mock import patch
from io import StringIO

# Add the current directory to Python path so we can import our module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pdf_grep_text import PDFGrep, main
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter


class TestPDFGrep(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        """Create test PDF files for testing."""
        cls.test_dir = tempfile.mkdtemp()
        
        # Create a test PDF with known content
        cls.test_pdf_path = os.path.join(cls.test_dir, 'test_document.pdf')
        cls.create_test_pdf(cls.test_pdf_path)
        
        # Create an empty PDF
        cls.empty_pdf_path = os.path.join(cls.test_dir, 'empty_document.pdf')
        cls.create_empty_pdf(cls.empty_pdf_path)
    
    @classmethod
    def create_test_pdf(cls, pdf_path):
        """Create a test PDF with known content."""
        c = canvas.Canvas(pdf_path, pagesize=letter)
        width, height = letter
        
        # Page 1
        c.drawString(100, height - 100, 'Sample Document for Testing')
        c.drawString(100, height - 140, 'This document contains Regional 1 headquarters information.')
        c.drawString(100, height - 180, 'The Regional 1 office is located in New York.')
        c.drawString(100, height - 220, 'Regional 2 office is in California.')
        c.drawString(100, height - 260, 'Some other text that should not match.')
        c.drawString(100, height - 300, 'Error: Connection failed to database.')
        c.drawString(100, height - 340, 'Important notice about security.')
        c.drawString(100, height - 380, 'CASE sensitive text here.')
        
        # Page 2
        c.showPage()
        c.drawString(100, height - 100, 'Page 2 Content')
        c.drawString(100, height - 140, 'More Regional 1 information here.')
        c.drawString(100, height - 180, 'This is another important line.')
        c.drawString(100, height - 220, 'Regional office coordinates.')
        c.drawString(100, height - 260, 'Some regional data (lowercase).')
        
        c.save()
    
    @classmethod
    def create_empty_pdf(cls, pdf_path):
        """Create an empty PDF."""
        c = canvas.Canvas(pdf_path, pagesize=letter)
        c.showPage()
        c.save()
    
    @classmethod
    def tearDownClass(cls):
        """Clean up test files."""
        import shutil
        shutil.rmtree(cls.test_dir)
    
    def setUp(self):
        """Set up test fixtures."""
        self.pdf_grep = PDFGrep()
    
    def test_basic_search(self):
        """Test basic text search functionality."""
        matches = self.pdf_grep.grep_pdf(self.test_pdf_path, "Regional 1")
        
        # Should find 3 matches: 2 on page 1, 1 on page 2
        self.assertEqual(len(matches), 3)
        
        # Check that all matches contain the search term
        for match in matches:
            self.assertIn("Regional 1", match)
        
        # Check page numbers are included
        self.assertTrue(any("Page 1" in match for match in matches))
        self.assertTrue(any("Page 2" in match for match in matches))
    
    def test_case_sensitive_search(self):
        """Test case-sensitive search functionality."""
        # Case sensitive (default)
        pdf_grep_sensitive = PDFGrep(case_sensitive=True)
        matches_sensitive = pdf_grep_sensitive.grep_pdf(self.test_pdf_path, "regional")
        
        # Should only find lowercase "regional" (1 match)
        self.assertEqual(len(matches_sensitive), 1)
        self.assertIn("regional data", matches_sensitive[0])
    
    def test_case_insensitive_search(self):
        """Test case-insensitive search functionality."""
        pdf_grep_insensitive = PDFGrep(case_sensitive=False)
        matches_insensitive = pdf_grep_insensitive.grep_pdf(self.test_pdf_path, "regional")
        
        # Should find both "Regional" and "regional" (5 matches)
        self.assertGreaterEqual(len(matches_insensitive), 4)
    
    def test_whole_word_search(self):
        """Test whole word search functionality."""
        pdf_grep_word = PDFGrep(whole_word=True)
        
        # Should find "Error" but not if it's part of another word
        matches = pdf_grep_word.grep_pdf(self.test_pdf_path, "Error")
        self.assertEqual(len(matches), 1)
        self.assertIn("Error: Connection failed", matches[0])
        
        # Should not find partial matches
        matches_partial = pdf_grep_word.grep_pdf(self.test_pdf_path, "egion")
        self.assertEqual(len(matches_partial), 0)
    
    def test_line_numbers(self):
        """Test line number functionality."""
        pdf_grep_lines = PDFGrep(line_numbers=True)
        matches = pdf_grep_lines.grep_pdf(self.test_pdf_path, "Regional 1")
        
        # Check that line numbers are included
        for match in matches:
            self.assertIn("Line", match)
            # Line numbers should be numeric
            line_part = [part for part in match.split(":") if "Line" in part][0]
            line_num = line_part.split()[-1]
            self.assertTrue(line_num.isdigit())
    
    def test_context_lines(self):
        """Test context lines functionality."""
        pdf_grep_context = PDFGrep(context_lines=1)
        matches = pdf_grep_context.grep_pdf(self.test_pdf_path, "Regional 1")
        
        # With context, we should get more lines (original matches + context)
        self.assertGreater(len(matches), 3)
        
        # Context lines should be marked with "-" instead of ":"
        context_lines = [match for match in matches if "-" in match.split(":")[-1]]
        self.assertGreater(len(context_lines), 0)
    
    def test_nonexistent_file(self):
        """Test behavior with non-existent file."""
        with self.assertRaises(FileNotFoundError):
            self.pdf_grep.grep_pdf("nonexistent.pdf", "test")
    
    def test_empty_pdf(self):
        """Test behavior with empty PDF."""
        matches = self.pdf_grep.grep_pdf(self.empty_pdf_path, "test")
        self.assertEqual(len(matches), 0)
    
    def test_no_matches(self):
        """Test behavior when no matches are found."""
        matches = self.pdf_grep.grep_pdf(self.test_pdf_path, "ThisTextDoesNotExist")
        self.assertEqual(len(matches), 0)
    
    def test_special_characters_in_pattern(self):
        """Test search with special regex characters."""
        # Test that special characters are escaped properly
        matches = self.pdf_grep.grep_pdf(self.test_pdf_path, "Error:")
        self.assertEqual(len(matches), 1)
        self.assertIn("Error: Connection failed", matches[0])
    
    def test_pattern_preparation(self):
        """Test pattern preparation functionality."""
        # Test normal pattern
        pattern = self.pdf_grep.prepare_pattern("test")
        self.assertEqual(pattern.pattern, "test")
        
        # Test whole word pattern
        pdf_grep_word = PDFGrep(whole_word=True)
        pattern_word = pdf_grep_word.prepare_pattern("test")
        self.assertEqual(pattern_word.pattern, r'\btest\b')
        
        # Test case insensitive pattern
        pdf_grep_insensitive = PDFGrep(case_sensitive=False)
        pattern_insensitive = pdf_grep_insensitive.prepare_pattern("test")
        self.assertTrue(pattern_insensitive.flags & 2)  # re.IGNORECASE flag


class TestCommandLineInterface(unittest.TestCase):
    """Test the command line interface."""
    
    @classmethod
    def setUpClass(cls):
        """Create test PDF file for CLI testing."""
        cls.test_dir = tempfile.mkdtemp()
        cls.test_pdf_path = os.path.join(cls.test_dir, 'cli_test.pdf')
        
        # Create a simple test PDF
        c = canvas.Canvas(cls.test_pdf_path, pagesize=letter)
        width, height = letter
        c.drawString(100, height - 100, 'Line with target text')
        c.drawString(100, height - 140, 'Another line with target')
        c.drawString(100, height - 180, 'Some other content')
        c.save()
    
    @classmethod
    def tearDownClass(cls):
        """Clean up test files."""
        import shutil
        shutil.rmtree(cls.test_dir)
    
    def test_basic_cli_search(self):
        """Test basic command line search."""
        with patch('sys.argv', ['pdf_grep_text.py', self.test_pdf_path, 'target']):
            with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
                with self.assertRaises(SystemExit) as cm:
                    main()
                
                # Should exit with 0 (success) when matches found
                self.assertEqual(cm.exception.code, 0)
                
                output = mock_stdout.getvalue()
                self.assertIn('target text', output)
                self.assertIn('target', output)
    
    def test_cli_count_option(self):
        """Test count option in CLI."""
        with patch('sys.argv', ['pdf_grep_text.py', self.test_pdf_path, 'target', '-c']):
            with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
                with self.assertRaises(SystemExit) as cm:
                    main()
                
                self.assertEqual(cm.exception.code, 0)
                output = mock_stdout.getvalue().strip()
                self.assertEqual(output, '2')  # Should find 2 matches
    
    def test_cli_no_matches(self):
        """Test CLI behavior when no matches found."""
        with patch('sys.argv', ['pdf_grep_text.py', self.test_pdf_path, 'nonexistent']):
            with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
                with self.assertRaises(SystemExit) as cm:
                    main()
                
                # Should exit with 1 when no matches found
                self.assertEqual(cm.exception.code, 1)
                
                output = mock_stdout.getvalue()
                self.assertEqual(output, '')  # No output for no matches
    
    def test_cli_file_not_found(self):
        """Test CLI behavior with non-existent file."""
        with patch('sys.argv', ['pdf_grep_text.py', 'nonexistent.pdf', 'test']):
            with patch('sys.stderr', new_callable=StringIO) as mock_stderr:
                with self.assertRaises(SystemExit) as cm:
                    main()
                
                # Should exit with 2 for errors
                self.assertEqual(cm.exception.code, 2)
                
                error_output = mock_stderr.getvalue()
                self.assertIn('Error:', error_output)
                self.assertIn('not found', error_output)
    
    def test_cli_line_numbers(self):
        """Test line numbers option in CLI."""
        with patch('sys.argv', ['pdf_grep_text.py', self.test_pdf_path, 'target', '-n']):
            with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
                with self.assertRaises(SystemExit) as cm:
                    main()
                
                self.assertEqual(cm.exception.code, 0)
                output = mock_stdout.getvalue()
                self.assertIn('Line', output)
    
    def test_cli_ignore_case(self):
        """Test ignore case option in CLI."""
        with patch('sys.argv', ['pdf_grep_text.py', self.test_pdf_path, 'TARGET', '-i']):
            with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
                with self.assertRaises(SystemExit) as cm:
                    main()
                
                self.assertEqual(cm.exception.code, 0)
                output = mock_stdout.getvalue()
                self.assertIn('target', output)


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)