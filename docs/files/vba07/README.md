# Locale-safe amounts and dates in VBA: sample pack

Everything here is fictional. FDH Motors is not a real company, and the files hold made-up journal lines only.

## What this pack does

It converts text amounts and dates in VBA using the punctuation the file was written in, not the regional settings of the machine that runs the macro. The helper never calls Val, CDbl or CDate on the text. It checks the shape of the text, builds the number from digits, and returns a Currency or a Date, or False for text that doesn't fit.

## Files

| File | What it is |
|---|---|
| FDH_LocaleConvert.bas | The helper module: TryParseAmount and TryParseDate. Import it into any workbook. |
| FDH_LocaleDemo.bas | Two demo macros: RunLocaleCheck and RunExtractTieOut. Needs the helper module and the three CSV files. |
| locale_fixture.csv | 36 test cases: case_id, kind (amount or date), profile, text, expected (a plain value such as 1466143.86 or 2026-09-07, or REJECT). |
| erp_extract_2026-03_us.csv | The March extract with US punctuation: 284 journal lines and a trailer row. |
| erp_extract_2026-03_de.csv | The same extract with German punctuation. |

The two extracts are the March ERP extract from the sample pack with only the punctuation of the amounts and dates changed. The fixture reuses amounts and dates from the sample data. All three CSV files use semicolons between fields and plain ASCII text. Don't open and save them in a spreadsheet, which can rewrite delimiters, dates and decimal marks.

## How to use it

1. Save a new workbook as .xlsm in a folder of your own.
2. Put the three CSV files in the same folder.
3. In the VBA editor (Alt+F11), choose File, then Import File, and import both .bas files.
4. Run RunLocaleCheck (Alt+F8). It writes the sheet Locale_Check.
5. Run RunExtractTieOut. It writes the sheets Import_US and Import_DE.

If the workbook already has a sheet with one of these names, the macro clears it.

The macros only write to those three sheets, change no regional setting, and send nothing anywhere. The helper has no ActiveX controls and needs no references.

## Profiles

| Profile | Decimal | Thousands | Date order | Date separator |
|---|---|---|---|---|
| US | . | , | MDY | / |
| UK | . | , | DMY | / |
| DE | , | . | DMY | . |
| ISO | . | none | YMD | - |

Add your own profile in the function ProfileFor in FDH_LocaleDemo.bas, or call the helper directly with the separators of your file:

    TryParseAmount("1.466.143,86", ",", ".", amount)
    TryParseDate("07.09.2026", "DMY", ".", result)

## Expected results

- Locale_Check: Cases: 36, passed: 36, failed: 0. 22 cases convert and 14 are rejected on purpose.
- Import_US and Import_DE: 284 lines read, 0 rejected, sum of amounts 1,466,143.86, trailer 284 lines and 1,466,143.86, difference 0.00, result TIES.

## Limits on purpose

- Amounts: an optional leading minus, up to 14 digits before the decimal separator, up to 4 after it, and correct groups of three if the thousands separator is used. A trailing minus, brackets, currency symbols and text are rejected.
- Dates: a four-digit year, a month from 1 to 12, and a day that exists in that month. A two-digit year is rejected.
- One profile per file. The helper never guesses a profile from a single value.
