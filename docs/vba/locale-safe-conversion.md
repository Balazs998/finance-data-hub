---
date: 2026-12-14
title: "Locale-safe amounts and dates in Excel VBA, without Val"
description: "Convert 1.466.143,86 and 07.09.2026 in VBA with the file's own separators, not your regional settings. Helper module, US and German fixtures, and a tie-out."
social_image: locale-safe-conversion.png
---

# Read amounts and dates by the file's locale, not yours: a VBA converter without Val

<p class="post-meta">VBA · Excel · Intermediate · ~25 min</p>

<aside class="docs-note" role="note">
  <p class="docs-note__title">Checked against the official docs · not yet run on a live system</p>
  <p>The macros were checked statically and against the demo data. They have not yet been run live in Windows Excel under US and German regional settings. The VBA follows the Microsoft Learn pages linked in each step. Every check number was recomputed from the sample CSVs by a script that applies the same parsing rules as the code, so treat the expected results below as what your run should show, not as a recorded run. Where the docs don't say what a function returns for a given text, the post says "expected".</p>
</aside>

The March actuals total is written 1,466,143.86 in a US export and 1.466.143,86 in a German one. A macro that turns the second into a number with `Val` doesn't have to fail: the docs say `Val` "stops reading the string at the first character that it can't recognize as part of a number", so by that rule the German total is read as 1.466. Microsoft's own advice is to use `CDbl` instead, but `CDbl` and `CDate` read text the way your machine's regional settings say, and the file may have been written under other settings. This post builds one small module that is told the file's punctuation, converts amounts and dates from digits only, and rejects anything that doesn't fit.

## What you'll build

- A module, `FDH_LocaleConvert`, with two functions: `TryParseAmount` returns a `Currency` and `TryParseDate` returns a `Date`, both from the separators you pass in
- A fixture of 36 cases in US, UK, German and ISO punctuation: 22 that must convert and 14 that must be rejected
- A second module, `FDH_LocaleDemo`, with two macros: one writes a before-and-after sheet for the fixture, the other ties two renderings of the March extract to their trailer
- A check that both renderings give 284 lines and 1,466,143.86, with a difference of 0.00

<p class="diagram-swipe">Swipe to see the full diagram →</p>
<div class="diagram-frame">
<figure class="diagram-scroll" style="--diagram-min-width: 700px" tabindex="0" aria-label="Text and the file's profile go in, a Currency or a Date comes out, or the text is rejected">
  <a href="../locale-safe-conversion-flow.svg"><img src="../locale-safe-conversion-flow.svg" alt="Flow diagram. Text from a file, for example 1.466.143,86, enters together with the file's profile: decimal comma, thousands period, date order DMY. A shape check accepts only digits, one decimal separator and groups of three digits. Digits then go to CDec and CCur and come out as the Currency 1,466,143.86. Text that fails the shape check is rejected and stays as text. A note beside the flow says the machine's regional settings are not read." width="840" height="420"></a>
</figure>
<span class="diagram-chevron" aria-hidden="true">›</span>
</div>

## Before you start

!!! info "You'll need"
    - Role / access: desktop Excel for Windows with macros enabled, and the workbook saved as `.xlsm`. The pack reads three CSV files that sit next to the workbook and writes only to its own sheets: `Locale_Check`, `Import_US` and `Import_DE`. If the workbook already has a sheet with one of these names, the macro clears it. It makes no connection to Snowflake or Jedox and uses no add-ins and no ActiveX controls.
    - Product version: any current desktop Excel with VBA. Written and checked for Excel on Windows; not tested on Excel for Mac, which can ask for permission before a macro opens a file.
    - Related post: [ERP to Snowflake to Jedox control totals](../snowflake/automaker-erp-control-totals.md) explains the trailer row (line count and control total) that the tie-out here checks against.
    - Sample data: the three CSV files and the two modules in [Downloads](#downloads).

## The sample scenario

FDH Motors is a made-up vehicle maker. An FP&A analyst receives its March ERP extract as text: 284 journal lines and a trailer row that says what the ERP claims it sent, 284 lines and 1,466,143.86. Two entities export it, one from a machine with US settings and one from a machine with German settings, so the same extract arrives in two renderings. Here is the first line and the trailer in each:

| | US rendering | German rendering |
|---|---|---|
| First line, amount | `6,373.72` | `6.373,72` |
| First line, posting date | `03/02/2026` | `02.03.2026` |
| Trailer, control total | `1,466,143.86` | `1.466.143,86` |

Both are the same 284 lines, and only the punctuation differs. They use semicolons between fields, so a comma inside an amount needs no quoting. Splitting a file is a topic of its own and stays out of this post.

| File | What's in it |
|---|---|
| `locale_fixture.csv` | 36 test cases: text, the profile it was written in, and the value it must give (or REJECT) |
| `erp_extract_2026-03_us.csv` | The March extract with US punctuation: 284 lines and a trailer |
| `erp_extract_2026-03_de.csv` | The same extract with German punctuation |

The fixture reuses numbers and dates from the sample data and nothing else:

| Check | Number |
|---|---|
| March actuals, 284 lines, equal to the trailer | 1,466,143.86 |
| March budget, 58 rows | 1,430,954.37 |
| One journal line, `FDH1-202603-CC4000-600000`, line 1 | 6,035.36 |
| Dates from the cash sample data: the opening balance date and a tax payment date | 2026-09-07 and 2026-10-28 |

## 1. Why Val is the wrong tool

The [Val function page](https://learn.microsoft.com/en-us/office/vba/language/reference/user-interface-help/val-function) says what it reads and where it stops:

> "The Val function stops reading the string at the first character that it can't recognize as part of a number. Symbols and characters that are often considered parts of numeric values, such as dollar signs and commas, are not recognized."

And it names the one decimal mark it knows: "The Val function recognizes only the period ( . ) as a valid decimal separator. When different decimal separators are used, as in international applications, use CDbl instead to convert a string to a number."

Apply that rule to the March texts. The docs don't list these results, so read them as expected, not as recorded:

| Text | Written by | `Val` reads (expected) | What was meant |
|---|---|---|---|
| `1,466,143.86` | US machine | 1 | 1,466,143.86 |
| `1.466.143,86` | German machine | 1.466 | 1,466,143.86 |
| `6.035,36` | German machine | 6.035 | 6,035.36 |
| `07.09.2026` | German machine | 7.09 | 7 September 2026 |

By that rule, none of these raises an error. Each is a plausible number, and a total built from them is wrong by a lot with no message to tell you.

## 2. Why CDbl and CDate are not enough either

Microsoft's advice is on the [type conversion functions page](https://learn.microsoft.com/en-us/office/vba/language/concepts/getting-started/type-conversion-functions):

> "You should use the data-type conversion functions instead of Val to provide internationally aware conversions from one data type to another. For example, when you use CCur, different decimal separators, different thousand separators, and various currency options are properly recognized depending on the locale setting of your computer."

Read the last words again: *the locale setting of your computer*. That is right when the file was written in your locale. It says nothing about a file that was written in another one. Dates have the same limit: "CDate recognizes date formats according to the locale setting of your system. The correct order of day, month, and year may not be determined if it is provided in a format other than one of the recognized date settings."

So the same `CDbl` or `CDate` call can give different answers on two machines, or fail on one. The docs don't say which result you get for a given text, so the demo sheet below has a column that shows what `CDbl` or `CDate` returns on your machine. You can also see the settings Excel reports with [Application.International](https://learn.microsoft.com/en-us/office/vba/api/excel.application.international), for example `Application.International(xlDecimalSeparator)`. That tells you about your machine, not about the file.

Two other routes exist, and this post doesn't take them:

- Excel lets you override its separators with [Application.DecimalSeparator](https://learn.microsoft.com/en-us/office/vba/api/excel.application.decimalseparator) and [Application.UseSystemSeparators](https://learn.microsoft.com/en-us/office/vba/api/excel.application.usesystemseparators). That changes a setting of the application, so the macro would have to put it back. A converter that works on the text has nothing to set and nothing to restore.
- When you open a text file with [Workbooks.OpenText](https://learn.microsoft.com/en-us/office/vba/api/excel.workbooks.opentext), it has `DecimalSeparator`, `ThousandsSeparator` and `Local` arguments, and for the separators "The default setting is the system setting." Getting a file into Excel with text columns kept as text is its own step. It is not covered here.

## 3. Give every file a profile

The fix is to say what the file's punctuation is, once per file, and never ask the machine. A profile is four values:

| Profile | Decimal | Thousands | Date order | Date separator | Example |
|---|---|---|---|---|---|
| `US` | `.` | `,` | MDY | `/` | `1,466,143.86`, `09/07/2026` |
| `UK` | `.` | `,` | DMY | `/` | `1,466,143.86`, `09/07/2026` |
| `DE` | `,` | `.` | DMY | `.` | `1.466.143,86`, `07.09.2026` |
| `ISO` | `.` | none | YMD | `-` | `6035.36`, `2026-09-07` |

The profile has to come from where the file came from, not from the text. Look at `6,035`. Under the US profile it is six thousand and thirty-five. Under the German profile it is six and 35 thousandths. And `09/07/2026` is 7 September under the US profile and 9 July under the UK one. A single value can't tell you which it is, so the helper never guesses.

## 4. Convert an amount from digits only

`TryParseAmount` takes the text, the decimal separator and the thousands separator (or an empty string when the file has none). It returns True and a `Currency`, or False and leaves the result alone. It never calls `Val`, `CDbl` or `CDate` on the text.

```vb title="FDH_LocaleConvert.bas"
' decimalSep is one character. thousandsSep is one character, or "" when the file has none.
' result is a Currency: exact to four decimals, so sums do not drift.
Public Function TryParseAmount(ByVal source As String, ByVal decimalSep As String, ByVal thousandsSep As String, ByRef result As Currency) As Boolean
    Dim s As String
    Dim isNegative As Boolean
    Dim decimalPos As Long
    Dim wholeText As String
    Dim fractionText As String
    Dim digits As String
    Dim parsed As Variant

    If Len(decimalSep) <> 1 Or Len(thousandsSep) > 1 Then Exit Function
    If decimalSep = thousandsSep Or decimalSep = "-" Or thousandsSep = "-" Then Exit Function
    If IsDigitChar(decimalSep) Or IsDigitChar(thousandsSep) Then Exit Function

    s = Trim(source)
    If Left$(s, 1) = "-" Then
        isNegative = True
        s = Mid$(s, 2)
    End If
    If Len(s) = 0 Then Exit Function

    decimalPos = InStr(1, s, decimalSep, vbBinaryCompare)
    If decimalPos = 0 Then
        wholeText = s
    Else
        wholeText = Left$(s, decimalPos - 1)
        fractionText = Mid$(s, decimalPos + 1)
        If Not IsDigits(fractionText) Then Exit Function
        If Len(fractionText) > MAX_DECIMAL_DIGITS Then Exit Function
    End If

    If Len(thousandsSep) = 1 And InStr(1, wholeText, thousandsSep, vbBinaryCompare) > 0 Then
        If Not GroupsAreValid(wholeText, thousandsSep) Then Exit Function
        digits = Replace(wholeText, thousandsSep, "")
    Else
        digits = wholeText
    End If
    If Not IsDigits(digits) Then Exit Function
    If Len(digits) > MAX_WHOLE_DIGITS Then Exit Function

    parsed = CDec(digits)
    If Len(fractionText) > 0 Then
        parsed = parsed + CDec(fractionText) / CDec("1" & String(Len(fractionText), "0"))
    End If
    If isNegative Then parsed = -parsed
    result = CCur(parsed)
    TryParseAmount = True
End Function
```

What the function accepts, in order:

- An optional leading minus sign, then digits.
- At most one decimal separator, followed by one to four digits. Anything else after it, including a second decimal separator or the other profile's thousands separator, is a reject. This is why `6.035,36` fails under the US profile: the part after the period is `035,36`, and the comma isn't a digit.
- If the whole part contains the thousands separator, the first group has one to three digits and every later group has exactly three. `1,46,143.86` fails.
- Up to 14 digits in the whole part. The [Currency page](https://learn.microsoft.com/en-us/office/vba/language/reference/user-interface-help/currency-data-type) gives the range as -922,337,203,685,477.5808 to 922,337,203,685,477.5807, and 14 digits always fit.

Only a string of digits reaches `CDec`, and a digits-only string has no separator for a locale to disagree about. The fraction is divided by a power of ten, and the [division operator page](https://learn.microsoft.com/en-us/office/vba/language/reference/user-interface-help/forwardslash-operator) lists the exception: when "Division involves a Decimal and any other data type", the result is "A Decimal data type", so the fraction stays exact. `parsed` is declared as a `Variant` because, per the type conversion page, "The CDec function does not return a discrete data type; instead, it always returns a Variant whose value has been converted to a Decimal subtype."

### Why Currency

The result is a `Currency`. The [Currency page](https://learn.microsoft.com/en-us/office/vba/language/reference/user-interface-help/currency-data-type) describes it as "a fixed-point number with 15 digits to the left of the decimal point and 4 digits to the right" and says it "is useful for calculations involving money and for fixed-point calculations in which accuracy is particularly important". That is why the helper rejects a fifth decimal digit instead of rounding it. A `Double` is a binary floating-point number. Adding the 284 March amounts as doubles in Python, which uses the same IEEE double type, gives 1466143.8599999992, so a test with `=` against the trailer's 1,466,143.86 would fail. We expect a VBA `Double` sum to do the same. `Debug.Print` rounds to 15 significant digits and shows `1466143.86`, so test it with the comparison instead: `dblSum = 1466143.86` is False. The `Currency` sum is exactly 1,466,143.86.

## 5. Convert a date from digits only

`DateSerial` is the right tool for the last step, with two traps that the [DateSerial page](https://learn.microsoft.com/en-us/office/vba/language/reference/user-interface-help/dateserial-function) documents. Out-of-range numbers don't fail: "When any argument exceeds the accepted range for that argument, it increments to the next larger unit as appropriate. For example, if you specify 35 days, it is evaluated as one month and some number of days, depending on where in the year it is applied." So `DateSerial(2026, 4, 31)` is expected to give 1 May, not an error. And two-digit years depend on machine settings: "two digit years for the year argument are interpreted based on user-defined machine settings", and the page advises "use a four-digit year".

`TryParseDate` therefore asks for a four-digit year, checks the month and the day range, builds the date with `DateSerial`, and then reads the year, month and day back. If they differ from what the text said, the date doesn't exist and the text is rejected.

```vb title="FDH_LocaleConvert.bas"
' dateOrder is "YMD", "MDY" or "DMY". dateSep is one character.
' The year needs four digits and the date must exist: 31.04.2026 is rejected.
Public Function TryParseDate(ByVal source As String, ByVal dateOrder As String, ByVal dateSep As String, ByRef result As Date) As Boolean
    Dim parts() As String
    Dim yearText As String
    Dim monthText As String
    Dim dayText As String
    Dim y As Long
    Dim m As Long
    Dim d As Long
    Dim parsed As Date

    If Len(dateSep) <> 1 Then Exit Function
    If IsDigitChar(dateSep) Then Exit Function

    parts = Split(Trim(source), dateSep)
    If UBound(parts) <> 2 Then Exit Function

    Select Case dateOrder
        Case "YMD"
            yearText = parts(0)
            monthText = parts(1)
            dayText = parts(2)
        Case "MDY"
            monthText = parts(0)
            dayText = parts(1)
            yearText = parts(2)
        Case "DMY"
            dayText = parts(0)
            monthText = parts(1)
            yearText = parts(2)
        Case Else
            Exit Function
    End Select

    If Len(yearText) <> 4 Or Not IsDigits(yearText) Then Exit Function
    If Len(monthText) > 2 Or Not IsDigits(monthText) Then Exit Function
    If Len(dayText) > 2 Or Not IsDigits(dayText) Then Exit Function

    y = CLng(yearText)
    m = CLng(monthText)
    d = CLng(dayText)
    If y < 100 Or m < 1 Or m > 12 Or d < 1 Or d > 31 Then Exit Function

    parsed = DateSerial(y, m, d)
    If Year(parsed) <> y Or Month(parsed) <> m Or Day(parsed) <> d Then Exit Function

    result = parsed
    TryParseDate = True
End Function
```

The order (`YMD`, `MDY` or `DMY`) and the separator come from the profile. The module also has three small private helpers that test for digits one character at a time with `AscW`, so that nothing about a digit depends on a sort order. The [Like operator page](https://learn.microsoft.com/en-us/office/vba/language/reference/user-interface-help/like-operator) says the meaning of a range such as `[0-9]` "depends on the character ordering valid at run time", which is why the code compares character codes instead.

## 6. Run the fixture and compare

1. Open a new workbook and save it as `.xlsm` in a folder of your own.
2. Put `locale_fixture.csv`, `erp_extract_2026-03_us.csv` and `erp_extract_2026-03_de.csv` in the same folder.
3. Press Alt+F11, choose File, then Import File, and import `FDH_LocaleConvert.bas` and `FDH_LocaleDemo.bas`. Import the files rather than pasting them. If you do paste, delete the first line (`Attribute VB_Name = ...`), which only the importer understands.
4. Press Alt+F8, pick `RunLocaleCheck` and run it.

The macro reads the whole fixture file at once: it opens it in `Binary` mode, fills a string as long as the file with the `Get` statement and closes the file straight away. Nothing is split at commas on the way in, so a comma inside an amount survives. For each case it writes a row to the sheet `Locale_Check`: the text, what `Val` reads, what `CDbl` or `CDate` reads on your machine, what the helper reads, and PASS or FAIL. It sets the text column to the Text format before writing, so the cells keep the characters of the file. The helper's numbers go in with `Value2`. The [Value2 page](https://learn.microsoft.com/en-us/office/vba/api/excel.range.value2) says "The only difference between this property and the Value property is that the Value2 property doesn't use the Currency and Date data types", so the macro converts the `Currency` or the `Date` to a `Double` with `CDbl` before it writes, and sets the `yyyy-mm-dd` number format on date cells itself.

Here is the part of the sheet that matters. The helper column is what the module returns. The `Val` column is expected from the rule in step 1. The `CDbl` or `CDate` column is the one only your machine can fill in:

| Case | Profile | Text in the file | `Val` reads (expected) | `CDbl` or `CDate` | Helper reads |
|---|---|---|---|---|---|
| A01 | US | `1,466,143.86` | 1 | your machine decides | 1,466,143.86 |
| A02 | DE | `1.466.143,86` | 1.466 | your machine decides | 1,466,143.86 |
| A06 | DE | `6.035,36` | 6.035 | your machine decides | 6,035.36 |
| A14 | US | `6,035` | 6 | your machine decides | 6,035 |
| A15 | DE | `6,035` | 6 | your machine decides | 6.035 |
| D02 | US | `09/07/2026` | 9 | your machine decides | 2026-09-07 |
| D07 | UK | `09/07/2026` | 9 | your machine decides | 2026-07-09 |
| D03 | DE | `07.09.2026` | 7.09 | your machine decides | 2026-09-07 |
| R01 | US | `6.035,36` | 6.035 | your machine decides | rejected |
| R12 | DE | `31.04.2026` | 31.04 | your machine decides | rejected |

The top of the sheet lists the decimal separator, the thousands separator and the date order Excel reports for your machine, so you can see which settings the middle column is following. The numbers in the last column are shown here with US punctuation. Excel shows them in yours.

## 7. Tie out the March extract

The fixture proves single values. The extracts prove a whole file. Run `RunExtractTieOut`: it reads each file, converts every date and amount with the file's profile, adds the amounts as `Currency` values and compares the sum and the line count with the trailer, which is converted by the same function.

It writes the sheets `Import_US` and `Import_DE`. Each has the converted lines in columns A to D, a column E for the original text of any line it had to reject, and a summary in columns G and H. A line is rejected if either its date or its amount fails, and a rejected line is never added to the sum. The result says TIES only if no line was rejected, the line count equals the trailer's and the sum equals the trailer's total.

## Check the result

!!! success "Expected: 36 of 36 cases pass, and both extracts tie at 284 lines and 1,466,143.86"
    `Locale_Check` shows `Cases: 36, passed: 36, failed: 0`. Of the 36, 22 convert and 14 are rejected, and every rejection is a PASS because the case expected it.

    | | `Import_US` | `Import_DE` |
    |---|---|---|
    | Lines read | 284 | 284 |
    | Lines rejected | 0 | 0 |
    | Sum of amounts | 1,466,143.86 | 1,466,143.86 |
    | Trailer lines | 284 | 284 |
    | Trailer total | 1,466,143.86 | 1,466,143.86 |
    | Difference | 0.00 | 0.00 |
    | Result | TIES | TIES |

    Run both macros a second time: each one clears its sheet and rewrites it, so the numbers must not change. If you can, run them once under US regional settings and once under German ones. We expect the helper column, `Import_US` and `Import_DE` to be identical both times, and only the machine settings at the top and the `CDbl` or `CDate` column to change.

## If it doesn't match

- **"Save the workbook first" or a file-not-found message:** the CSV files must sit next to a saved workbook. The macros build the path from the workbook's folder.
- **Many cases FAIL, or the extracts reject lines:** the CSV was opened and saved by a spreadsheet, which can rewrite delimiters, dates and decimal marks. Download the files again and don't open them in Excel.
- **Dates show as five-digit numbers:** the date column lost its number format. Set the format of the column to `yyyy-mm-dd`.
- **Your real file puts the minus sign at the end, or negatives in brackets:** the helper rejects both on purpose. Convert the shape first. `Workbooks.OpenText` has a `TrailingMinusNumbers` argument for the trailing minus.
- **Your real file groups digits with a space:** pass a space as the thousands separator. If that still rejects the text, the character may be a non-breaking space, which looks like a space and has another character code. Check it with `AscW`.
- **Amounts with five or more decimals are rejected:** by design, `Currency` keeps four. Use a different type for rates and prices, and keep the helper for amounts.

## Wrap-up

- Give every file a profile and pass it in. Don't ask the machine what a file meant.
- Convert from digits, reject what doesn't fit, and keep the original text of every reject.
- Tie the converted lines to the trailer, in count and in money, and add them as `Currency`.

**Next:** [Month-close checks](month-close-checks.md) flags a blank reporting period, empty driver cells and formula errors before the pack goes out.

## Downloads

All files use fictional sample data and placeholder names. FDH Motors is not a real company.

[[download:vba07/FDH_LocaleConvert.bas|Download FDH_LocaleConvert.bas]]
[[download:vba07/FDH_LocaleDemo.bas|Download FDH_LocaleDemo.bas]]
[[download:vba07/locale_fixture.csv|Download locale_fixture.csv]]
[[download:vba07/erp_extract_2026-03_us.csv|Download erp_extract_2026-03_us.csv]]
[[download:vba07/erp_extract_2026-03_de.csv|Download erp_extract_2026-03_de.csv]]
[[download:vba07/README.md|Download README.md]]
