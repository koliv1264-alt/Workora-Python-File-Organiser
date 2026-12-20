# File Organiser Automation

A Python command-line application that automatically organises files into category-based folders using file extensions.

**Internship:** Workora Python Development  
**Task:** Task 5 of 7 - File Organiser Automation Script

## Features
- Organises files into Documents, Images, Code, Archives, Audio, Videos and Other.
- Detects extensions without case sensitivity.
- Ignores hidden files and existing subfolders.
- Prevents overwriting existing files.
- Automatically renames duplicate filenames.
- Supports dry-run mode.
- Records file movements and errors in a log file.
- Includes safety checks to protect important folders.

## Requirements
- Python 3.10 or later
- No external Python packages required.

## How to Run

### 1. Create the practice folder
```bash
python make_practice_copy.py
```

### 2. Preview file movements
```bash
python organise.py practice/messy_folder --dry-run
```

### 3. Organise files
```bash
python organise.py practice/messy_folder
```

### 4. Run automated checks
```bash
python check.py
```

## Example Output
```text
Moved 26 of 26 files with 0 errors.
Every move is in organiser-log.txt
Left alone: .settings (hidden)
```

## Logging
Every actual organisation run records its start, successful file movements, errors and completion summary in organiser-log.txt.

## Safety
- Always preview changes using --dry-run.
- The script refuses unsafe target folders.
- Existing files are never overwritten.
- Hidden files and subfolders are left untouched.

## Testing
All 14 automated checks passed successfully. Manual testing confirmed dry-run operation, successful organisation of 26 files, duplicate filename handling, log creation and correct second-run behaviour.

## Author
Workora Python Development Internship - Task 5 of 7.
