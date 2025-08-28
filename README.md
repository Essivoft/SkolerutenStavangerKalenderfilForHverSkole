# School Calendar ICS Generator

This Python script converts a CSV file containing school calendar data for Stavanger municipality into individual ICS (iCalendar) files for each school, allowing easy import into calendar applications like Outlook, Google Calendar, or Apple Calendar.

## Features

- **Automatic CSV parsing**: Auto-detects delimiter and encoding
- **Individual school calendars**: Creates separate ICS files for each school
- **Smart filtering**: Includes only relevant school days and special events
- **Weekend detection**: Automatically skips weekend entries
- **ZIP packaging**: Bundles all ICS files into a convenient ZIP archive
- **Calendar client compatibility**: Works with Outlook, Google Calendar, Apple Calendar, etc.

## Requirements

- Python 3.6+
- No external dependencies (uses only standard library modules)

## Input File Format

The script expects a CSV file named `Skoleruten 2025-26.csv` with the following columns:

| Column | Description |
|--------|-------------|
| `dato` | Date in YYYY-MM-DD format |
| `skole` | School name |
| `elevdag` | Student day (ja/nei) |
| `laeredag` | Teacher day (ja/nei) |
| `sfodag` | SFO day (ja/nei) |
| `kommentar` | Comment/event description |

## Usage

1. **Prepare your CSV file**: Ensure `Skoleruten 2025-26.csv` is in the same directory as the script
2. **Run the script**:
   ```bash
   python CSVtoManyISC.py
   ```
3. **Find your files**: 
   - Individual ICS files will be created in the `Skoleruten_per_skole/` directory
   - All files will be packaged in `Skoleruten 2025-26 per skole.zip`

## Output

The script generates:
- **Individual ICS files**: One `.ics` file per school (e.g., `Auglend skolerute 2025-26.ics`)
- **ZIP archive**: `Skoleruten 2025-26 per skole.zip` containing all ICS files

## Event Inclusion Rules

The script includes calendar events based on these rules:

1. **If a comment exists**: The event is always included, using the comment as the event title
2. **If no comment**: The event is included only if `elevdag` is "ja" (student day), with title "Vanlig Skoledag" (Regular School Day)
3. **Weekend entries**: Pure weekend day entries are automatically skipped

## Calendar Features

Each generated ICS file includes:
- **Proper timezone**: Set to Europe/Oslo
- **All-day events**: School days are marked as all-day events
- **Detailed descriptions**: Include school name, student day, teacher day, and SFO day information
- **Unique identifiers**: Each event has a unique UID for proper calendar synchronization
- **Transparent scheduling**: Events won't block time in busy/free searches

## File Structure

```
.
├── CSVtoManyISC.py              # Main script
├── Skoleruten 2025-26.csv       # Input CSV file
├── Skoleruten_per_skole/        # Output directory
│   ├── Auglend skolerute 2025-26.ics
│   ├── Austbø skolerute 2025-26.ics
│   └── ...
└── Skoleruten 2025-26 per skole.zip  # ZIP archive
```

## Configuration

You can modify these constants at the top of the script:

```python
INPUT_FILE  = 'Skoleruten 2025-26.csv'    # Input CSV filename
OUT_DIR     = 'Skoleruten_per_skole'       # Output directory
ZIP_NAME    = 'Skoleruten 2025-26 per skole.zip'  # ZIP filename
```

## Importing into Calendar Applications

### Outlook
1. Open Outlook
2. Go to File → Open & Export → Import/Export
3. Select "Import an iCalendar (.ics) or vCalendar file (.vcs)"
4. Choose the desired school's ICS file

### Google Calendar
1. Open Google Calendar
2. Click the "+" next to "Other calendars"
3. Select "Create new calendar" or "Import"
4. Upload the ICS file

### Apple Calendar
1. Double-click the ICS file, or
2. Open Calendar app → File → Import → Select ICS file

## Error Handling

The script includes robust error handling for:
- Missing or malformed CSV files
- Invalid date formats
- Missing required columns
- File encoding issues
- Invalid characters in filenames

## License

This script is designed for Stavanger municipality's school calendar management. Please ensure proper attribution when reusing or modifying the code.

## Support

For issues or questions regarding this script, please check:
1. CSV file format matches the expected structure
2. All required columns are present
3. Date format is YYYY-MM-DD
4. File encoding is UTF-8 (with or without BOM)
