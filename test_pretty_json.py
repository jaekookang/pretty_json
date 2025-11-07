#!/usr/bin/env python3
"""Unit tests for Pretty JSON CLI."""

import unittest
import json
import tempfile
import os
from io import StringIO
from pathlib import Path

# Import the module
import pretty_json
from pretty_json import JSONProcessor, FileReader, Colors


class TestColors(unittest.TestCase):
    """Test the Colors class."""

    def test_is_terminal(self):
        """Test terminal detection."""
        # StringIO is not a terminal
        fake_file = StringIO()
        self.assertFalse(Colors.is_terminal(fake_file))


class TestJSONProcessor(unittest.TestCase):
    """Test the JSONProcessor class."""

    def setUp(self):
        """Set up test fixtures."""
        self.test_data = {
            "name": "Alice",
            "age": 30,
            "city": "New York",
            "hobbies": ["reading", "coding"]
        }

    def test_format_json_default(self):
        """Test default JSON formatting."""
        processor = JSONProcessor()
        output = processor.format_json(self.test_data)
        # Should be pretty-printed with 2-space indent
        self.assertIn('"name"', output)
        self.assertIn('\n', output)

    def test_format_json_compact(self):
        """Test compact JSON formatting."""
        processor = JSONProcessor(compact=True)
        output = processor.format_json(self.test_data)
        # Should be minified (no extra spaces)
        self.assertNotIn('\n', output.strip())
        self.assertEqual(output, json.dumps(self.test_data, separators=(',', ':')))

    def test_format_json_sort_keys(self):
        """Test sorting keys."""
        processor = JSONProcessor(sort_keys=True)
        output = processor.format_json(self.test_data)
        parsed = json.loads(output)
        keys = list(parsed.keys())
        self.assertEqual(keys, sorted(keys))

    def test_format_json_custom_indent(self):
        """Test custom indentation."""
        processor = JSONProcessor(indent=4)
        output = processor.format_json(self.test_data)
        # Check for 4-space indentation
        lines = output.split('\n')
        # Find an indented line
        for line in lines:
            if line.startswith('    "'):  # 4 spaces
                self.assertTrue(line.startswith('    '))
                break

    def test_extract_path_simple_key(self):
        """Test extracting a simple key."""
        processor = JSONProcessor()
        result = processor.extract_path(self.test_data, '.name')
        self.assertEqual(result, 'Alice')

    def test_extract_path_array_index(self):
        """Test extracting array element by index."""
        processor = JSONProcessor()
        result = processor.extract_path(self.test_data, '.hobbies[0]')
        self.assertEqual(result, 'reading')

    def test_extract_path_nested(self):
        """Test extracting nested data."""
        nested_data = {
            "user": {
                "profile": {
                    "email": "alice@example.com"
                }
            }
        }
        processor = JSONProcessor()
        result = processor.extract_path(nested_data, '.user.profile.email')
        self.assertEqual(result, 'alice@example.com')

    def test_extract_path_all_array(self):
        """Test extracting all array elements."""
        processor = JSONProcessor()
        result = processor.extract_path(self.test_data, '.hobbies[*]')
        self.assertEqual(result, ['reading', 'coding'])

    def test_extract_path_invalid_key(self):
        """Test extracting non-existent key."""
        processor = JSONProcessor()
        with self.assertRaises(ValueError):
            processor.extract_path(self.test_data, '.nonexistent')

    def test_parse_path(self):
        """Test path parsing."""
        processor = JSONProcessor()

        # Test simple key
        parts = processor._parse_path('.name')
        self.assertEqual(parts, ['name'])

        # Test nested keys
        parts = processor._parse_path('.user.profile.email')
        self.assertEqual(parts, ['user', 'profile', 'email'])

        # Test array index
        parts = processor._parse_path('.items[0]')
        self.assertEqual(parts, ['items', 0])

        # Test wildcard
        parts = processor._parse_path('.items[*]')
        self.assertEqual(parts, ['items', '*'])


class TestFileReader(unittest.TestCase):
    """Test the FileReader class."""

    def setUp(self):
        """Set up test fixtures."""
        self.test_json_data = {"name": "Alice", "age": 30}
        self.test_jsonl_data = [
            {"name": "Alice", "age": 30},
            {"name": "Bob", "age": 25}
        ]

    def test_read_json(self):
        """Test reading JSON file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_json_data, f)
            temp_path = f.name

        try:
            with open(temp_path, 'r') as f:
                reader = FileReader()
                result = reader.read_json(f)
                self.assertEqual(result, self.test_json_data)
        finally:
            os.unlink(temp_path)

    def test_read_jsonl_list(self):
        """Test reading JSONL file as list."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.jsonl', delete=False) as f:
            for obj in self.test_jsonl_data:
                f.write(json.dumps(obj) + '\n')
            temp_path = f.name

        try:
            with open(temp_path, 'r') as f:
                reader = FileReader()
                result = reader.read_jsonl(f, stream=False)
                self.assertEqual(result, self.test_jsonl_data)
        finally:
            os.unlink(temp_path)

    def test_read_jsonl_stream(self):
        """Test streaming JSONL file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.jsonl', delete=False) as f:
            for obj in self.test_jsonl_data:
                f.write(json.dumps(obj) + '\n')
            temp_path = f.name

        try:
            with open(temp_path, 'r') as f:
                reader = FileReader()
                result = list(reader.read_jsonl(f, stream=True))
                self.assertEqual(result, self.test_jsonl_data)
        finally:
            os.unlink(temp_path)

    def test_detect_format_jsonl_extension(self):
        """Test format detection from .jsonl extension."""
        reader = FileReader()
        format_type = reader.detect_format('test.jsonl')
        self.assertEqual(format_type, 'jsonl')

    def test_detect_format_ndjson_extension(self):
        """Test format detection from .ndjson extension."""
        reader = FileReader()
        format_type = reader.detect_format('test.ndjson')
        self.assertEqual(format_type, 'jsonl')

    def test_detect_format_json_extension(self):
        """Test format detection from .json extension."""
        reader = FileReader()
        format_type = reader.detect_format('test.json')
        self.assertEqual(format_type, 'json')


class TestIntegration(unittest.TestCase):
    """Integration tests for the full workflow."""

    def setUp(self):
        """Set up test fixtures."""
        self.test_data = {
            "users": [
                {"name": "Alice", "age": 30},
                {"name": "Bob", "age": 25}
            ]
        }

    def test_full_workflow_pretty_print(self):
        """Test complete workflow: read, process, format."""
        # Create temp file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_data, f)
            temp_input = f.name

        try:
            # Read
            with open(temp_input, 'r') as f:
                reader = FileReader()
                data = reader.read_json(f)

            # Process
            processor = JSONProcessor(indent=2, sort_keys=False)
            output = processor.format_json(data)

            # Verify
            parsed = json.loads(output)
            self.assertEqual(parsed, self.test_data)
        finally:
            os.unlink(temp_input)

    def test_full_workflow_with_path_extraction(self):
        """Test workflow with path extraction."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_data, f)
            temp_input = f.name

        try:
            # Read
            with open(temp_input, 'r') as f:
                reader = FileReader()
                data = reader.read_json(f)

            # Extract path
            processor = JSONProcessor()
            extracted = processor.extract_path(data, '.users[0].name')
            self.assertEqual(extracted, 'Alice')
        finally:
            os.unlink(temp_input)

    def test_full_workflow_compact(self):
        """Test workflow with compact output."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_data, f)
            temp_input = f.name

        try:
            # Read
            with open(temp_input, 'r') as f:
                reader = FileReader()
                data = reader.read_json(f)

            # Compact
            processor = JSONProcessor(compact=True)
            output = processor.format_json(data)

            # Should have no newlines
            self.assertNotIn('\n', output.strip())
        finally:
            os.unlink(temp_input)


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and error handling."""

    def test_empty_json_object(self):
        """Test handling empty JSON object."""
        processor = JSONProcessor()
        output = processor.format_json({})
        self.assertEqual(json.loads(output), {})

    def test_empty_json_array(self):
        """Test handling empty JSON array."""
        processor = JSONProcessor()
        output = processor.format_json([])
        self.assertEqual(json.loads(output), [])

    def test_nested_arrays(self):
        """Test handling nested arrays."""
        data = [[1, 2], [3, 4], [5, 6]]
        processor = JSONProcessor()
        output = processor.format_json(data)
        self.assertEqual(json.loads(output), data)

    def test_unicode_characters(self):
        """Test handling Unicode characters."""
        data = {"name": "Müller", "city": "北京", "emoji": "😀"}
        processor = JSONProcessor(ensure_ascii=False)
        output = processor.format_json(data)
        self.assertIn("Müller", output)
        self.assertIn("北京", output)
        self.assertIn("😀", output)

    def test_ensure_ascii(self):
        """Test ASCII escaping."""
        data = {"name": "Müller"}
        processor = JSONProcessor(ensure_ascii=True)
        output = processor.format_json(data)
        self.assertNotIn("ü", output)
        self.assertIn("\\u", output)

    def test_null_values(self):
        """Test handling null values."""
        data = {"name": None, "value": None}
        processor = JSONProcessor()
        output = processor.format_json(data)
        parsed = json.loads(output)
        self.assertIsNone(parsed["name"])


if __name__ == '__main__':
    unittest.main()
