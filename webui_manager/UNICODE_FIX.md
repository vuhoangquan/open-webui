# Unicode Encoding Fix for Open WebUI Manager

## Problem
The Open WebUI application was failing with a `UnicodeEncodeError` on Windows:
```
UnicodeEncodeError: 'charmap' codec can't encode characters in position 3-9: character maps to <undefined>
```

This error occurs because:
1. Windows Command Prompt/PowerShell uses a different character encoding (cp1252) by default
2. Open WebUI contains Unicode characters (emojis, special symbols) that can't be encoded in cp1252
3. Python subprocess wasn't configured to handle UTF-8 encoding properly

## Solutions Implemented

### 1. Environment Variables
Added UTF-8 encoding environment variables to the subprocess:
```python
env = os.environ.copy()
env['PYTHONIOENCODING'] = 'utf-8'
env['PYTHONUTF8'] = '1'
```

### 2. Subprocess Encoding Parameters
Added explicit encoding parameters to subprocess.Popen:
```python
encoding='utf-8',
errors='replace',
```

### 3. Windows Batch File Approach
Created `start_webui.bat` that:
- Sets code page to UTF-8 (`chcp 65001`)
- Sets environment variables for UTF-8 encoding
- Activates conda environment
- Runs open-webui serve

### 4. Enhanced Error Handling
Improved output reading with Unicode error handling:
```python
try:
    clean_output = output.strip()
    self.log_message(clean_output, "SERVER")
except UnicodeError as unicode_err:
    # Handle Unicode errors gracefully
    clean_output = output.encode('utf-8', errors='replace').decode('utf-8').strip()
    self.log_message(clean_output, "SERVER")
```

## Files Modified

### `webui_manager.py`
- Added UTF-8 environment variables to subprocess
- Added encoding parameters to subprocess.Popen
- Enhanced Unicode error handling in output reading
- Added batch file fallback for Windows

### `start_webui.bat` (New)
- Windows batch file with proper encoding setup
- Code page setting and environment variables
- Conda activation and Open WebUI execution

### `test_encoding.py` (New)
- Test script to verify Unicode encoding support
- Tests various Unicode characters and emojis
- Displays system encoding information

## Testing

The encoding fix was tested with:
1. Unicode characters (αβγδε)
2. Emojis (🌍🚀⭐🎯✅)
3. Special characters (ñáéíóú)
4. Box drawing characters (┌─┐│ │└─┘)

All tests passed successfully with UTF-8 encoding.

## Usage

After applying these fixes, the Open WebUI Manager should:
1. Start without Unicode encoding errors
2. Display server logs with emojis and special characters correctly
3. Handle any Unicode content from the Open WebUI server properly

The application will automatically use the batch file approach on Windows if available, or fall back to the direct command approach with proper encoding settings.