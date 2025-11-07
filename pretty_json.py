#!/usr/bin/env python3
"""
Pretty JSON CLI - A comprehensive command-line tool for JSON/JSONL processing.

Features:
- Pretty-print JSON/JSONL files with syntax highlighting
- Compact/minify JSON
- Sort keys alphabetically
- Validate JSON syntax
- Filter/extract data using JSON path
- Read from files or stdin
- Stream processing for large files
"""

import argparse
import json
import sys
import os
from typing import Any, List, Dict, Union, Optional, TextIO, Iterator
from pathlib import Path
import re


class Colors:
    """ANSI color codes for terminal output."""
    RESET = '\033[0m'
    BOLD = '\033[1m'

    # Standard colors
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    GRAY = '\033[90m'

    # JSON syntax colors
    KEY = CYAN
    STRING = GREEN
    NUMBER = YELLOW
    BOOLEAN = MAGENTA
    NULL = RED
    BRACE = WHITE
    BRACKET = WHITE

    @staticmethod
    def is_terminal(file: TextIO) -> bool:
        """Check if output is a terminal (supports colors)."""
        return hasattr(file, 'isatty') and file.isatty()


class JSONProcessor:
    """Process JSON data with various formatting and filtering options."""

    def __init__(
        self,
        indent: int = 2,
        sort_keys: bool = False,
        ensure_ascii: bool = False,
        compact: bool = False,
        color: bool = False
    ):
        self.indent = indent
        self.sort_keys = sort_keys
        self.ensure_ascii = ensure_ascii
        self.compact = compact
        self.color = color

    def format_json(self, data: Any) -> str:
        """Format JSON data according to specified options."""
        if self.compact:
            output = json.dumps(
                data,
                ensure_ascii=self.ensure_ascii,
                sort_keys=self.sort_keys,
                separators=(',', ':')
            )
        else:
            output = json.dumps(
                data,
                ensure_ascii=self.ensure_ascii,
                indent=self.indent,
                sort_keys=self.sort_keys
            )

        if self.color and Colors.is_terminal(sys.stdout):
            output = self._colorize_json(output)

        return output

    def _colorize_json(self, json_str: str) -> str:
        """Add syntax highlighting to JSON string."""
        # Color keys (strings before colons)
        json_str = re.sub(
            r'"([^"]+)"\s*:',
            f'{Colors.KEY}"\\1"{Colors.RESET}:',
            json_str
        )

        # Color string values (strings after colons or in arrays)
        json_str = re.sub(
            r':\s*"([^"]*)"',
            f': {Colors.STRING}"\\1"{Colors.RESET}',
            json_str
        )
        json_str = re.sub(
            r'\[\s*"([^"]*)"',
            f'[ {Colors.STRING}"\\1"{Colors.RESET}',
            json_str
        )
        json_str = re.sub(
            r',\s*"([^"]*)"',
            f', {Colors.STRING}"\\1"{Colors.RESET}',
            json_str
        )

        # Color numbers
        json_str = re.sub(
            r':\s*(-?\d+\.?\d*)',
            f': {Colors.NUMBER}\\1{Colors.RESET}',
            json_str
        )
        json_str = re.sub(
            r'\[\s*(-?\d+\.?\d*)',
            f'[ {Colors.NUMBER}\\1{Colors.RESET}',
            json_str
        )
        json_str = re.sub(
            r',\s*(-?\d+\.?\d*)',
            f', {Colors.NUMBER}\\1{Colors.RESET}',
            json_str
        )

        # Color booleans
        json_str = re.sub(
            r'\b(true|false)\b',
            f'{Colors.BOOLEAN}\\1{Colors.RESET}',
            json_str
        )

        # Color null
        json_str = re.sub(
            r'\bnull\b',
            f'{Colors.NULL}null{Colors.RESET}',
            json_str
        )

        return json_str

    def extract_path(self, data: Any, path: str) -> Any:
        """
        Extract data using a simple JSON path.
        Supports:
        - .key for object access
        - [index] for array access
        - [*] for all array elements
        """
        if not path or path == '.':
            return data

        parts = self._parse_path(path)
        current = data

        for part in parts:
            if part == '*':
                if isinstance(current, list):
                    return current
                else:
                    raise ValueError(f"Cannot use [*] on non-array type")
            elif isinstance(part, int):
                if isinstance(current, list):
                    current = current[part]
                else:
                    raise ValueError(f"Cannot use array index on non-array type")
            else:
                if isinstance(current, dict):
                    current = current.get(part)
                    if current is None:
                        raise ValueError(f"Key '{part}' not found")
                else:
                    raise ValueError(f"Cannot access key '{part}' on non-object type")

        return current

    def _parse_path(self, path: str) -> List[Union[str, int]]:
        """Parse JSON path into components."""
        parts = []
        path = path.lstrip('.')

        # Split by . and []
        tokens = re.split(r'\.|\[|\]', path)

        for token in tokens:
            token = token.strip()
            if not token:
                continue

            if token == '*':
                parts.append('*')
            elif token.isdigit():
                parts.append(int(token))
            else:
                parts.append(token)

        return parts


class FileReader:
    """Read and parse JSON/JSONL files or stdin."""

    @staticmethod
    def read_jsonl(file_obj: TextIO, stream: bool = False) -> Union[List[Dict], Iterator[Dict]]:
        """Read JSONL file and return list of JSON objects or iterator."""
        def parse_lines() -> Iterator[Dict]:
            for line_num, line in enumerate(file_obj, 1):
                line = line.strip()
                if line:
                    try:
                        yield json.loads(line)
                    except json.JSONDecodeError as e:
                        print(
                            f"{Colors.RED}Error parsing JSON on line {line_num}: {e}{Colors.RESET}",
                            file=sys.stderr
                        )
                        sys.exit(1)

        if stream:
            return parse_lines()
        else:
            return list(parse_lines())

    @staticmethod
    def read_json(file_obj: TextIO) -> Any:
        """Read JSON file and return the parsed object."""
        try:
            return json.load(file_obj)
        except json.JSONDecodeError as e:
            print(f"{Colors.RED}Error parsing JSON: {e}{Colors.RESET}", file=sys.stderr)
            sys.exit(1)

    @staticmethod
    def detect_format(file_path: Optional[str], first_line: Optional[str] = None) -> str:
        """Detect if file is JSON or JSONL."""
        if file_path:
            if file_path.endswith('.jsonl') or file_path.endswith('.ndjson'):
                return 'jsonl'

        # Try to detect from content
        if first_line:
            first_line = first_line.strip()
            if first_line.startswith('{') and not first_line.endswith('}'):
                return 'jsonl'

        return 'json'


def validate_json(file_obj: TextIO, is_jsonl: bool) -> bool:
    """Validate JSON syntax without formatting."""
    try:
        if is_jsonl:
            line_num = 0
            for line_num, line in enumerate(file_obj, 1):
                line = line.strip()
                if line:
                    json.loads(line)
            print(f"{Colors.GREEN}✓ Valid JSONL ({line_num} lines){Colors.RESET}")
        else:
            data = json.load(file_obj)
            item_count = len(data) if isinstance(data, (list, dict)) else 1
            type_name = type(data).__name__
            print(f"{Colors.GREEN}✓ Valid JSON ({type_name}, {item_count} items){Colors.RESET}")
        return True
    except json.JSONDecodeError as e:
        print(f"{Colors.RED}✗ Invalid JSON: {e}{Colors.RESET}", file=sys.stderr)
        return False


def get_input_stream(input_file: Optional[str]) -> tuple[TextIO, Optional[str]]:
    """Get input stream from file or stdin."""
    if input_file and input_file != '-':
        if not os.path.exists(input_file):
            print(f"{Colors.RED}Error: File '{input_file}' not found{Colors.RESET}", file=sys.stderr)
            sys.exit(1)
        return open(input_file, 'r', encoding='utf-8'), input_file
    else:
        return sys.stdin, None


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description='Pretty JSON CLI - Format, validate, and process JSON/JSONL files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s input.jsonl                    # Pretty-print JSONL to stdout
  %(prog)s input.json -o output.json      # Save formatted JSON to file
  %(prog)s -c input.json                  # Minify JSON
  %(prog)s -s input.json                  # Sort keys alphabetically
  %(prog)s --color input.json             # Syntax highlighting
  %(prog)s --validate input.json          # Validate JSON syntax
  %(prog)s -p .users[0].name input.json   # Extract specific field
  cat data.json | %(prog)s                # Read from stdin
  %(prog)s -i 4 input.json                # Use 4-space indentation
  %(prog)s --stream large.jsonl           # Stream large files
        """
    )

    parser.add_argument(
        'input_file',
        nargs='?',
        help='Input JSON or JSONL file (use "-" or omit for stdin)'
    )
    parser.add_argument(
        '--output', '-o',
        help='Output file (default: stdout)'
    )
    parser.add_argument(
        '--compact', '-c',
        action='store_true',
        help='Compact output (minify)'
    )
    parser.add_argument(
        '--sort-keys', '-s',
        action='store_true',
        help='Sort object keys alphabetically'
    )
    parser.add_argument(
        '--indent', '-i',
        type=int,
        default=2,
        help='Indentation spaces (default: 2)'
    )
    parser.add_argument(
        '--color',
        action='store_true',
        help='Colorize output (auto-detected for terminals)'
    )
    parser.add_argument(
        '--no-color',
        action='store_true',
        help='Disable colored output'
    )
    parser.add_argument(
        '--validate', '-v',
        action='store_true',
        help='Validate JSON syntax only (no formatting)'
    )
    parser.add_argument(
        '--path', '-p',
        help='Extract data using JSON path (e.g., ".users[0].name")'
    )
    parser.add_argument(
        '--stream',
        action='store_true',
        help='Stream processing for large JSONL files'
    )
    parser.add_argument(
        '--ensure-ascii',
        action='store_true',
        help='Escape non-ASCII characters'
    )

    args = parser.parse_args()

    # Auto-enable color for terminals unless explicitly disabled
    use_color = args.color or (Colors.is_terminal(sys.stdout) and not args.no_color)

    # Get input stream
    input_stream, file_path = get_input_stream(args.input_file)

    try:
        # Detect format
        if file_path:
            is_jsonl = file_path.endswith('.jsonl') or file_path.endswith('.ndjson')
        else:
            # For stdin, default to JSON format
            is_jsonl = False

        # Validate mode
        if args.validate:
            success = validate_json(input_stream, is_jsonl)
            sys.exit(0 if success else 1)

        # Read data
        reader = FileReader()
        if args.stream and is_jsonl:
            # Stream processing
            processor = JSONProcessor(
                indent=args.indent,
                sort_keys=args.sort_keys,
                ensure_ascii=args.ensure_ascii,
                compact=args.compact,
                color=use_color
            )

            output_file = open(args.output, 'w', encoding='utf-8') if args.output else sys.stdout

            try:
                first = True
                output_file.write('[\n' if not args.compact else '[')

                for obj in reader.read_jsonl(input_stream, stream=True):
                    if not first:
                        output_file.write(',\n' if not args.compact else ',')
                    first = False

                    # Apply path filter if specified
                    if args.path:
                        obj = processor.extract_path(obj, args.path)

                    output = processor.format_json(obj)
                    # Add indentation for array items
                    if not args.compact:
                        output = '  ' + output.replace('\n', '\n  ')
                    output_file.write(output)

                output_file.write('\n]\n' if not args.compact else ']')

                if args.output:
                    print(f"{Colors.GREEN}✓ Output written to {args.output}{Colors.RESET}")
            finally:
                if args.output:
                    output_file.close()
        else:
            # Normal processing
            if is_jsonl:
                data = reader.read_jsonl(input_stream, stream=False)
            else:
                data = reader.read_json(input_stream)

            # Create processor
            processor = JSONProcessor(
                indent=args.indent,
                sort_keys=args.sort_keys,
                ensure_ascii=args.ensure_ascii,
                compact=args.compact,
                color=use_color
            )

            # Apply path filter if specified
            if args.path:
                try:
                    data = processor.extract_path(data, args.path)
                except (ValueError, KeyError, IndexError) as e:
                    print(f"{Colors.RED}Error extracting path '{args.path}': {e}{Colors.RESET}", file=sys.stderr)
                    sys.exit(1)

            # Format the data
            pretty_output = processor.format_json(data)

            # Output to file or stdout
            if args.output:
                try:
                    with open(args.output, 'w', encoding='utf-8') as f:
                        f.write(pretty_output)
                        f.write('\n')
                    print(f"{Colors.GREEN}✓ Output written to {args.output}{Colors.RESET}")
                except IOError as e:
                    print(f"{Colors.RED}Error writing to file '{args.output}': {e}{Colors.RESET}", file=sys.stderr)
                    sys.exit(1)
            else:
                print(pretty_output)

    finally:
        if input_stream != sys.stdin:
            input_stream.close()


if __name__ == '__main__':
    main()
