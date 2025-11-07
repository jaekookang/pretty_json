![](./thumbnail.png)

# Pretty JSON CLI 2.0

A powerful, modern command-line tool for JSON/JSONL processing with syntax highlighting, validation, filtering, and streaming capabilities.

## Features

### Core Features
- **Pretty-print JSON/JSONL files** with customizable indentation
- **Syntax highlighting** with automatic terminal detection
- **Compact/minify mode** for reducing file size
- **Sort keys alphabetically** for consistent formatting
- **JSON validation** without formatting
- **JSON path extraction** for filtering specific data
- **Stream processing** for handling large files efficiently
- **Stdin/stdout support** for piping data
- **Type hints** for better code quality
- **Comprehensive unit tests** included

### Advanced Features
- Custom indent size (2, 4, or any number of spaces)
- Unicode support with optional ASCII escaping
- Multiple output formats (pretty, compact)
- Error reporting with line numbers
- Auto-detection of JSON vs JSONL formats

## Requirements

- Python 3.8+
- No external dependencies (uses Python standard library only)

## Installation

### Method 1: Install with pip (Recommended)

```bash
git clone https://github.com/jaekookang/pretty_json.git
cd pretty_json
pip install -e .
```

After installation, you can use the tool anywhere:
```bash
pretty-json input.jsonl
# or the short alias:
pj input.jsonl
```

### Method 2: Direct Usage

```bash
git clone https://github.com/jaekookang/pretty_json.git
cd pretty_json
chmod +x pretty_json.py
python pretty_json.py input.jsonl
```

### Method 3: System-wide Script

```bash
git clone https://github.com/jaekookang/pretty_json.git
cd pretty_json
chmod +x pretty_json.py

# Create symlink in your PATH
export PATH="$HOME/bin:$PATH"
ln -s $(pwd)/pretty_json.py ~/bin/pretty-json
```

## Usage

### Basic Usage

```bash
# Pretty-print to terminal
pretty-json input.jsonl

# Save to file
pretty-json input.jsonl -o output.json

# Read from stdin
cat data.json | pretty-json

# Or with echo
echo '{"name":"Alice","age":30}' | pretty-json
```

### Advanced Usage

#### Syntax Highlighting
```bash
# Auto-detected for terminals
pretty-json input.json

# Force color output
pretty-json --color input.json

# Disable colors
pretty-json --no-color input.json
```

#### Compact/Minify JSON
```bash
# Minify JSON (remove whitespace)
pretty-json -c input.json

# Combine with output file
pretty-json -c input.json -o minified.json
```

#### Sort Keys
```bash
# Sort object keys alphabetically
pretty-json -s input.json

# Combine with compact mode
pretty-json -s -c input.json
```

#### Custom Indentation
```bash
# Use 4-space indentation
pretty-json -i 4 input.json

# Use tab-like 8-space indentation
pretty-json -i 8 input.json
```

#### Validate JSON
```bash
# Validate syntax without formatting
pretty-json --validate input.json
pretty-json -v input.jsonl

# Returns exit code 0 for valid, 1 for invalid
```

#### JSON Path Extraction
```bash
# Extract specific field
pretty-json -p .users[0].name data.json

# Extract nested data
pretty-json -p .response.data.items data.json

# Extract array element
pretty-json -p .items[2] data.json

# Extract all array elements
pretty-json -p .users[*] data.json
```

#### Stream Processing
```bash
# Process large JSONL files efficiently
pretty-json --stream large_file.jsonl

# Combine with path extraction
pretty-json --stream -p .data large_file.jsonl -o output.json
```

#### Combining Options
```bash
# Sort keys, custom indent, and save
pretty-json -s -i 4 input.json -o output.json

# Compact, sorted, with path extraction
pretty-json -c -s -p .users input.json

# Stream large file with color output
pretty-json --stream --color large.jsonl
```

## Examples

### Example 1: Basic Pretty-Printing

**Input (input.jsonl):**
```json
{"name": "Alice", "age": 30}
{"name": "Bob", "age": 25}
```

**Command:**
```bash
pretty-json input.jsonl
```

**Output:**
```json
[
  {
    "name": "Alice",
    "age": 30
  },
  {
    "name": "Bob",
    "age": 25
  }
]
```

### Example 2: Minify JSON

**Input:**
```json
{
  "name": "Alice",
  "age": 30,
  "city": "New York"
}
```

**Command:**
```bash
pretty-json -c input.json
```

**Output:**
```json
{"name":"Alice","age":30,"city":"New York"}
```

### Example 3: Extract Data with JSON Path

**Input (data.json):**
```json
{
  "users": [
    {"name": "Alice", "email": "alice@example.com"},
    {"name": "Bob", "email": "bob@example.com"}
  ]
}
```

**Command:**
```bash
pretty-json -p .users[0].email data.json
```

**Output:**
```json
"alice@example.com"
```

### Example 4: Validate JSON

**Command:**
```bash
pretty-json --validate input.json
```

**Output (for valid JSON):**
```
✓ Valid JSON (dict, 3 items)
```

### Example 5: Sort Keys

**Input:**
```json
{"zebra": 1, "apple": 2, "mango": 3}
```

**Command:**
```bash
pretty-json -s input.json
```

**Output:**
```json
{
  "apple": 2,
  "mango": 3,
  "zebra": 1
}
```

### Example 6: Piping with Other Tools

```bash
# Fetch JSON from API and pretty-print
curl -s https://api.example.com/data | pretty-json

# Format and extract data
cat response.json | pretty-json -p .data.users | head

# Chain multiple operations
echo '{"b":2,"a":1}' | pretty-json -s -c
```

## Command-Line Options

```
positional arguments:
  input_file            Input JSON or JSONL file (use "-" or omit for stdin)

optional arguments:
  -h, --help            Show help message and exit
  -o, --output FILE     Output file (default: stdout)
  -c, --compact         Compact output (minify)
  -s, --sort-keys       Sort object keys alphabetically
  -i N, --indent N      Indentation spaces (default: 2)
  --color               Colorize output (auto-detected for terminals)
  --no-color            Disable colored output
  -v, --validate        Validate JSON syntax only (no formatting)
  -p PATH, --path PATH  Extract data using JSON path (e.g., ".users[0].name")
  --stream              Stream processing for large JSONL files
  --ensure-ascii        Escape non-ASCII characters
```

## JSON Path Syntax

The `--path` option supports a simple but powerful JSON path syntax:

- `.key` - Access object property
- `[index]` - Access array element
- `[*]` - Access all array elements
- Chaining: `.users[0].name`

**Examples:**
- `.name` - Get the "name" field
- `.users[0]` - Get first user
- `.users[*]` - Get all users
- `.data.items[2].title` - Get nested data

## Development

### Running Tests

```bash
# Run unit tests
python -m unittest test_pretty_json.py

# Run with verbose output
python -m unittest test_pretty_json.py -v

# Run specific test class
python -m unittest test_pretty_json.TestJSONProcessor

# Run specific test
python -m unittest test_pretty_json.TestJSONProcessor.test_format_json_compact
```

### Manual Testing

```bash
# Test with provided sample files
python pretty_json.py test/test_input.jsonl
python pretty_json.py test/test_input.jsonl -o test_output.json

# Test various options
python pretty_json.py test/test_input.jsonl -s -c
python pretty_json.py test/test_output.json -p .[0].email
python pretty_json.py --validate test/test_output.json
```

## Project Structure

```
pretty_json/
├── pretty_json.py          # Main executable with full implementation
├── setup.py                # Setup script for pip installation
├── pyproject.toml          # Modern Python project configuration
├── test_pretty_json.py     # Comprehensive unit tests
├── test/
│   ├── test_input.jsonl    # Sample JSONL input
│   └── test_output.json    # Sample JSON output
├── README.md               # This file
├── LICENSE                 # MIT License
└── requirements.txt        # Dependencies (none required)
```

## Performance

- **Streaming mode** (`--stream`) processes JSONL files line-by-line, using minimal memory even for multi-GB files
- **Color detection** is automatic and adds minimal overhead
- **Type hints** enable better IDE support and code optimization
- **No external dependencies** means faster installation and smaller footprint

## Error Handling

The tool provides clear, helpful error messages:

- **Invalid JSON syntax**: Reports line numbers in JSONL files
- **Missing files**: Clear "file not found" messages
- **Path errors**: Descriptive messages for invalid JSON paths
- **Write errors**: Helpful messages for permission issues

## Comparison with Original Version

| Feature | v1.0 | v2.0 |
|---------|------|------|
| Pretty-print JSON/JSONL | ✓ | ✓ |
| Output to file | ✓ | ✓ |
| Basic error handling | ✓ | ✓ |
| Type hints | ✗ | ✓ |
| Syntax highlighting | ✗ | ✓ |
| Compact/minify mode | ✗ | ✓ |
| Sort keys | ✗ | ✓ |
| Validation mode | ✗ | ✓ |
| JSON path extraction | ✗ | ✓ |
| Stdin support | ✗ | ✓ |
| Streaming for large files | ✗ | ✓ |
| Custom indentation | ✗ | ✓ |
| Package installation | ✗ | ✓ |
| Unit tests | ✗ | ✓ |
| Class-based architecture | ✗ | ✓ |

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

MIT License - feel free to use and modify as needed.

## Author

Jaekoo Kang

## Changelog

### Version 2.0.0 (2025)
- Complete rewrite with modern Python practices
- Added syntax highlighting with color support
- Added compact/minify mode
- Added sort keys option
- Added validation-only mode
- Added JSON path extraction
- Added stdin/stdout support
- Added streaming for large files
- Added custom indentation
- Added comprehensive unit tests
- Added proper package structure (setup.py, pyproject.toml)
- Added type hints throughout
- Improved error handling and messages
- Class-based architecture for better maintainability

### Version 1.0.0 (2023)
- Initial release
- Basic pretty-printing for JSON/JSONL
- File output support
- Basic error handling
