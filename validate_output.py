import json
import sys
from pathlib import Path

def validate_json_format(json_data):
    """Validate JSON output format"""
    errors = []
    
    # Check required fields
    if "title" not in json_data:
        errors.append("Missing 'title' field")
    
    if "outline" not in json_data:
        errors.append("Missing 'outline' field")
    
    # Validate title
    if "title" in json_data:
        if not isinstance(json_data["title"], str):
            errors.append("'title' must be a string")
    
    # Validate outline
    if "outline" in json_data:
        if not isinstance(json_data["outline"], list):
            errors.append("'outline' must be a list")
        else:
            for i, item in enumerate(json_data["outline"]):
                if not isinstance(item, dict):
                    errors.append(f"outline[{i}] must be a dictionary")
                    continue
                
                # Check required fields for outline items
                required_fields = ["level", "text", "page"]
                for field in required_fields:
                    if field not in item:
                        errors.append(f"outline[{i}] missing '{field}' field")
                
                # Validate field types
                if "level" in item and not isinstance(item["level"], str):
                    errors.append(f"outline[{i}]['level'] must be a string")
                
                if "text" in item and not isinstance(item["text"], str):
                    errors.append(f"outline[{i}]['text'] must be a string")
                
                if "page" in item and not isinstance(item["page"], int):
                    errors.append(f"outline[{i}]['page'] must be an integer")
                
                # Validate level values
                if "level" in item and item["level"] not in ["H1", "H2", "H3"]:
                    errors.append(f"outline[{i}]['level'] must be 'H1', 'H2', or 'H3'")
    
    return errors

def validate_file(json_file_path):
    """Validate a single JSON file"""
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        errors = validate_json_format(data)
        
        if errors:
            print(f"❌ VALIDATION FAILED for {json_file_path}")
            for error in errors:
                print(f"   - {error}")
            return False
        else:
            print(f"✅ VALIDATION PASSED for {json_file_path}")
            print(f"   Title: '{data['title']}'")
            print(f"   Outline items: {len(data['outline'])}")
            return True
            
    except json.JSONDecodeError as e:
        print(f"❌ JSON DECODE ERROR in {json_file_path}: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR reading {json_file_path}: {e}")
        return False

def main():
    if len(sys.argv) < 2:
        print("Usage: python validate_output.py <json_file_or_directory>")
        print("Examples:")
        print("  python validate_output.py output/sample.json")
        print("  python validate_output.py output/")
        return
    
    path = Path(sys.argv[1])
    
    if path.is_file():
        # Validate single file
        validate_file(path)
    elif path.is_dir():
        # Validate all JSON files in directory
        json_files = list(path.glob("*.json"))
        if not json_files:
            print(f"No JSON files found in {path}")
            return
        
        passed = 0
        total = len(json_files)
        
        print(f"Validating {total} JSON files in {path}")
        print("-" * 50)
        
        for json_file in json_files:
            if validate_file(json_file):
                passed += 1
            print()
        
        print(f"SUMMARY: {passed}/{total} files passed validation")
        
        if passed == total:
            print("🎉 All files validated successfully!")
        else:
            print("⚠️  Some files failed validation")
    else:
        print(f"Path {path} does not exist")

if __name__ == "__main__":
    main()