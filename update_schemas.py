#!/usr/bin/env python3
"""
Script to update marshmallow schema files from v3.x to v4.0+ syntax.
Changes:
- Replaces 'missing=' with 'load_default='
- Replaces 'default=' with 'dump_default='
- Updates docstrings to reflect the changes
"""

import os
import re
from pathlib import Path

def update_schema_file(file_path):
    """Update a single schema file with the correct field parameters."""
    with open(file_path, 'r+') as f:
        content = f.read()
        
        # Replace missing= with load_default=
        updated_content = re.sub(
            r'\b(missing\s*=\s*["\'][^"\']*["\'])',
            lambda m: m.group(0).replace('missing=', 'load_default='),
            content
        )
        
        # Only update default= to dump_default= if it's a field definition
        # and not already part of a method call or other context
        updated_content = re.sub(
            r'(fields\.[A-Za-z]+\([^)]*\b)default\s*=',
            r'\1dump_default=',
            updated_content
        )
        
        # Update the file if changes were made
        if updated_content != content:
            f.seek(0)
            f.write(updated_content)
            f.truncate()
            return True
    return False

def main():
    # Get all Python files in the schemas directory
    schemas_dir = Path('app/schemas')
    updated_files = []
    
    for py_file in schemas_dir.glob('*.py'):
        if update_schema_file(py_file):
            updated_files.append(str(py_file))
    
    if updated_files:
        print("Updated the following files to use marshmallow 4.0+ syntax:")
        for f in updated_files:
            print(f"- {f}")
    else:
        print("No schema files needed updating.")

if __name__ == '__main__':
    main()
