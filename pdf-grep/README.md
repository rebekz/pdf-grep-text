# PDF Grep Tool

A command-line tool that provides `grep`-like functionality for searching text in PDF files. This tool allows you to search for text patterns in PDF documents and display results in a format similar to the Unix `grep` command.

## Features

- **Text Search**: Search for text patterns in PDF files
- **Case Sensitivity**: Control case-sensitive or case-insensitive searches
- **Whole Word Matching**: Search for complete words only
- **Line Numbers**: Display line numbers for matches
- **Context Lines**: Show surrounding lines around matches
- **Count Matches**: Count the number of matching lines
- **Page Information**: Display which page contains each match
- **Grep-like Output**: Familiar output format for Unix users

## Installation

### Prerequisites

- Python 3.7+
- `uv` (recommended) or `pip` for dependency management

### Using uv (Recommended)

```bash
# Clone or download the project
cd pdf-grep

# Install dependencies
uv add pdfplumber

# Run the tool
uv run pdf_grep_text.py document.pdf "search pattern"
```

### Using pip

```bash
# Install dependencies
pip install pdfplumber

# Run the tool
python pdf_grep_text.py document.pdf "search pattern"
```

## Usage

### Basic Syntax

```bash
uv run pdf_grep_text.py <pdf_file> <pattern> [options]
```

### Examples

1. **Basic search**:
   ```bash
   uv run pdf_grep_text.py permenkes.pdf "Regional 1"
   ```

2. **Case-insensitive search**:
   ```bash
   uv run pdf_grep_text.py document.pdf "error" -i
   ```

3. **Show line numbers**:
   ```bash
   uv run pdf_grep_text.py document.pdf "important" -n
   ```

4. **Whole word search**:
   ```bash
   uv run pdf_grep_text.py document.pdf "test" -w
   ```

5. **Show context lines**:
   ```bash
   uv run pdf_grep_text.py document.pdf "error" -C 2
   ```

6. **Count matches only**:
   ```bash
   uv run pdf_grep_text.py document.pdf "regional" -c
   ```

7. **Quiet mode (exit status only)**:
   ```bash
   uv run pdf_grep_text.py document.pdf "pattern" -q
   ```

### Command Line Options

| Option | Short | Description |
|--------|-------|-------------|
| `--ignore-case` | `-i` | Ignore case distinctions in patterns and input |
| `--word-regexp` | `-w` | Match whole words only |
| `--line-number` | `-n` | Print line numbers with output lines |
| `--context NUM` | `-C NUM` | Print NUM lines of context around matches |
| `--count` | `-c` | Print only a count of matching lines |
| `--quiet` | `-q` | Suppress normal output; exit status indicates success |

### Output Format

The output format follows grep conventions:

- **Basic format**: `Page N:matched line content`
- **With line numbers**: `Page N:Line M:matched line content`
- **Context lines**: `Page N:Line M-context line content` (note the `-` instead of `:`)

### Exit Status

- `0`: Matches found (success)
- `1`: No matches found
- `2`: Error (file not found, invalid PDF, etc.)
- `130`: Interrupted by user (Ctrl+C)

## Examples of Output

### Basic Search
```bash
$ uv run pdf_grep_text.py document.pdf "Regional 1"
Page 1:This document contains Regional 1 headquarters information.
Page 1:The Regional 1 office is located in New York.
Page 2:More Regional 1 information here.
```

### With Line Numbers
```bash
$ uv run pdf_grep_text.py document.pdf "Regional 1" -n
Page 1:Line 2:This document contains Regional 1 headquarters information.
Page 1:Line 3:The Regional 1 office is located in New York.
Page 2:Line 2:More Regional 1 information here.
```

### With Context
```bash
$ uv run pdf_grep_text.py document.pdf "Error" -C 1
Page 1:Line 5-Some other text that should not match.
Page 1:Line 6:Error: Connection failed to database.
Page 1:Line 7-Important notice about security.
```

### Count Only
```bash
$ uv run pdf_grep_text.py document.pdf "Regional" -c
5
```

## Use Cases

This tool is particularly useful for:

- **Document Analysis**: Searching through large PDF documents for specific terms
- **Legal Documents**: Finding references to specific clauses, names, or terms
- **Research Papers**: Locating mentions of specific concepts or citations
- **Technical Documentation**: Finding specific technical terms or procedures
- **Log Analysis**: Searching through PDF reports for error messages or events
- **Compliance**: Checking documents for required language or terms

## Testing

The project includes comprehensive unit tests:

```bash
# Run all tests
uv run python test_pdf_grep.py

# Run with verbose output
uv run python test_pdf_grep.py -v
```

## Technical Details

### PDF Text Extraction

The tool uses `pdfplumber` for PDF text extraction, which provides:

- Accurate text extraction from various PDF formats
- Handling of different PDF encodings
- Support for complex layouts (though some formatting may be lost)

### Pattern Matching

- Uses Python's `re` module for pattern matching
- Special regex characters are automatically escaped for literal searches
- Supports case-sensitive and case-insensitive matching
- Whole word matching uses word boundary anchors (`\b`)

### Performance Considerations

- **Memory Usage**: The tool processes PDFs page by page to manage memory efficiently
- **Large Files**: Suitable for large PDF files as it doesn't load the entire document into memory at once
- **Text-only**: Only extracts text content; images and complex layouts are not processed

### Limitations

- **Text-based PDFs Only**: Cannot search in image-based PDFs (scanned documents)
- **Layout Preservation**: Complex layouts may not be preserved exactly as in the original PDF
- **Embedded Objects**: Cannot search within embedded images or objects
- **OCR**: Does not perform optical character recognition on image content

## Contributing

To contribute to this project:

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## Dependencies

- `pdfplumber>=0.9.0`: For PDF text extraction
- `reportlab>=4.0.0`: For creating test PDFs (development only)

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or feature requests, please create an issue in the project repository.