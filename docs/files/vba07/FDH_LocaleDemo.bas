Attribute VB_Name = "FDH_LocaleDemo"
Option Explicit

' Demo for FDH_LocaleConvert. Import both modules and save the workbook as .xlsm.
' Keep locale_fixture.csv, erp_extract_2026-03_us.csv and erp_extract_2026-03_de.csv
' in the same folder as the workbook.
'
' RunLocaleCheck runs every fixture case and writes the sheet Locale_Check.
' RunExtractTieOut reads the two March extracts and writes the sheets Import_US and Import_DE.
' Nothing here changes a regional setting, and nothing leaves the workbook.

Private Const CHECK_SHEET As String = "Locale_Check"
Private Const FIRST_CASE_ROW As Long = 8

Public Sub RunLocaleCheck()
    Dim lines() As String
    Dim ws As Worksheet
    Dim i As Long
    Dim outRow As Long
    Dim total As Long
    Dim passed As Long

    On Error GoTo Failed
    lines = ReadLines("locale_fixture.csv")
    Set ws = FreshSheet(CHECK_SHEET)
    WriteMachineSettings ws
    WriteCheckHeader ws

    outRow = FIRST_CASE_ROW
    For i = 1 To UBound(lines)
        If Len(Trim(lines(i))) > 0 Then
            total = total + 1
            If CheckCase(ws, outRow, lines(i)) Then passed = passed + 1
            outRow = outRow + 1
        End If
    Next i

    ws.Cells(5, 1).Value2 = "Cases: " & total & ", passed: " & passed & ", failed: " & (total - passed)
    ws.Columns("A:I").AutoFit
    Exit Sub
Failed:
    MsgBox "Locale check stopped: " & Err.Description, vbExclamation, "Locale check"
End Sub

Public Sub RunExtractTieOut()
    On Error GoTo Failed
    ImportExtract "erp_extract_2026-03_us.csv", "Import_US", "US"
    ImportExtract "erp_extract_2026-03_de.csv", "Import_DE", "DE"
    MsgBox "Done. See the sheets Import_US and Import_DE.", vbInformation, "Extract tie-out"
    Exit Sub
Failed:
    MsgBox "Extract tie-out stopped: " & Err.Description, vbExclamation, "Extract tie-out"
End Sub

Private Function CheckCase(ByVal ws As Worksheet, ByVal r As Long, ByVal fixtureLine As String) As Boolean
    Dim f() As String
    Dim decimalSep As String
    Dim thousandsSep As String
    Dim dateOrder As String
    Dim dateSep As String
    Dim parsedOk As Boolean
    Dim amount As Currency
    Dim expectedAmount As Currency
    Dim parsedDate As Date
    Dim expectedDate As Date

    f = Split(fixtureLine, ";")
    If UBound(f) <> 4 Then Exit Function

    ws.Cells(r, 1).Value2 = f(0)
    ws.Cells(r, 2).Value2 = f(1)
    ws.Cells(r, 3).Value2 = f(2)
    ws.Cells(r, 4).NumberFormat = "@"
    ws.Cells(r, 4).Value2 = f(3)
    ws.Cells(r, 5).Value2 = ValReading(f(3))
    ws.Cells(r, 6).NumberFormat = "@"
    ws.Cells(r, 6).Value2 = MachineReading(f(1), f(3))
    ws.Cells(r, 8).NumberFormat = "@"
    ws.Cells(r, 8).Value2 = f(4)

    If Not ProfileFor(f(2), decimalSep, thousandsSep, dateOrder, dateSep) Then
        ws.Cells(r, 9).Value2 = "FAIL: unknown profile"
        Exit Function
    End If

    Select Case f(1)
        Case "amount"
            parsedOk = TryParseAmount(f(3), decimalSep, thousandsSep, amount)
            If parsedOk Then
                ws.Cells(r, 7).NumberFormat = "#,##0.00##"
                ws.Cells(r, 7).Value2 = CDbl(amount)
            Else
                ws.Cells(r, 7).Value2 = "rejected"
            End If
            If f(4) = "REJECT" Then
                CheckCase = Not parsedOk
            ElseIf parsedOk Then
                CheckCase = TryParseAmount(f(4), ".", "", expectedAmount) And (amount = expectedAmount)
            End If
        Case "date"
            parsedOk = TryParseDate(f(3), dateOrder, dateSep, parsedDate)
            If parsedOk Then
                ws.Cells(r, 7).NumberFormat = "yyyy-mm-dd"
                ws.Cells(r, 7).Value2 = CDbl(parsedDate)
            Else
                ws.Cells(r, 7).Value2 = "rejected"
            End If
            If f(4) = "REJECT" Then
                CheckCase = Not parsedOk
            ElseIf parsedOk Then
                CheckCase = TryParseDate(f(4), "YMD", "-", expectedDate) And (parsedDate = expectedDate)
            End If
        Case Else
            ws.Cells(r, 9).Value2 = "FAIL: unknown kind"
            Exit Function
    End Select

    If CheckCase Then
        ws.Cells(r, 9).Value2 = "PASS"
    Else
        ws.Cells(r, 9).Value2 = "FAIL"
    End If
End Function

Private Sub ImportExtract(ByVal fileName As String, ByVal sheetName As String, ByVal profileName As String)
    Dim lines() As String
    Dim f() As String
    Dim ws As Worksheet
    Dim decimalSep As String
    Dim thousandsSep As String
    Dim dateOrder As String
    Dim dateSep As String
    Dim i As Long
    Dim r As Long
    Dim rowCount As Long
    Dim rejected As Long
    Dim amount As Currency
    Dim lineTotal As Currency
    Dim trailerTotal As Currency
    Dim trailerRows As String
    Dim postingDate As Date
    Dim haveTrailer As Boolean
    Dim dateOk As Boolean
    Dim amountOk As Boolean

    If Not ProfileFor(profileName, decimalSep, thousandsSep, dateOrder, dateSep) Then
        Err.Raise vbObjectError + 514, , "Unknown profile " & profileName
    End If
    lines = ReadLines(fileName)
    Set ws = FreshSheet(sheetName)

    ws.Cells(1, 1).Value2 = "doc_id"
    ws.Cells(1, 2).Value2 = "line_no"
    ws.Cells(1, 3).Value2 = "posting_date"
    ws.Cells(1, 4).Value2 = "amount"
    ws.Cells(1, 5).Value2 = "rejected text"

    r = 1
    For i = 1 To UBound(lines)
        If Len(Trim(lines(i))) > 0 Then
            f = Split(lines(i), ";")
            If UBound(f) = 3 Then
                If f(0) = "TRAILER" Then
                    trailerRows = f(1)
                    haveTrailer = TryParseAmount(f(3), decimalSep, thousandsSep, trailerTotal)
                Else
                    r = r + 1
                    rowCount = rowCount + 1
                    dateOk = TryParseDate(f(2), dateOrder, dateSep, postingDate)
                    amountOk = TryParseAmount(f(3), decimalSep, thousandsSep, amount)
                    ws.Cells(r, 1).Value2 = f(0)
                    ws.Cells(r, 2).Value2 = f(1)
                    If dateOk Then ws.Cells(r, 3).Value2 = CDbl(postingDate)
                    If amountOk Then
                        ws.Cells(r, 4).Value2 = CDbl(amount)
                        lineTotal = lineTotal + amount
                    End If
                    If Not (dateOk And amountOk) Then
                        rejected = rejected + 1
                        ws.Cells(r, 5).NumberFormat = "@"
                        ws.Cells(r, 5).Value2 = f(2) & " | " & f(3)
                    End If
                End If
            Else
                r = r + 1
                rowCount = rowCount + 1
                rejected = rejected + 1
                ws.Cells(r, 5).NumberFormat = "@"
                ws.Cells(r, 5).Value2 = lines(i)
            End If
        End If
    Next i

    ws.Range("C2:C" & r).NumberFormat = "yyyy-mm-dd"
    ws.Range("D2:D" & r).NumberFormat = "#,##0.00"

    ws.Cells(1, 7).Value2 = "Check"
    ws.Cells(2, 7).Value2 = "Lines read"
    ws.Cells(2, 8).Value2 = rowCount
    ws.Cells(3, 7).Value2 = "Lines rejected"
    ws.Cells(3, 8).Value2 = rejected
    ws.Cells(4, 7).Value2 = "Sum of amounts"
    ws.Cells(4, 8).NumberFormat = "#,##0.00"
    ws.Cells(4, 8).Value2 = CDbl(lineTotal)
    ws.Cells(5, 7).Value2 = "Trailer lines"
    ws.Cells(5, 8).Value2 = trailerRows
    ws.Cells(6, 7).Value2 = "Trailer total"
    ws.Cells(6, 8).NumberFormat = "#,##0.00"
    ws.Cells(6, 8).Value2 = CDbl(trailerTotal)
    ws.Cells(7, 7).Value2 = "Difference"
    ws.Cells(7, 8).NumberFormat = "#,##0.00"
    ws.Cells(7, 8).Value2 = CDbl(lineTotal - trailerTotal)
    ws.Cells(8, 7).Value2 = "Result"
    If haveTrailer And rejected = 0 And trailerRows = CStr(rowCount) And lineTotal = trailerTotal Then
        ws.Cells(8, 8).Value2 = "TIES"
    Else
        ws.Cells(8, 8).Value2 = "DOES NOT TIE"
    End If
    ws.Columns("A:H").AutoFit
End Sub

' A profile names the punctuation one file uses. Add your own here.
Private Function ProfileFor(ByVal profileName As String, ByRef decimalSep As String, ByRef thousandsSep As String, ByRef dateOrder As String, ByRef dateSep As String) As Boolean
    Select Case profileName
        Case "US"
            decimalSep = "."
            thousandsSep = ","
            dateOrder = "MDY"
            dateSep = "/"
        Case "UK"
            decimalSep = "."
            thousandsSep = ","
            dateOrder = "DMY"
            dateSep = "/"
        Case "DE"
            decimalSep = ","
            thousandsSep = "."
            dateOrder = "DMY"
            dateSep = "."
        Case "ISO"
            decimalSep = "."
            thousandsSep = ""
            dateOrder = "YMD"
            dateSep = "-"
        Case Else
            Exit Function
    End Select
    ProfileFor = True
End Function

' What Val makes of the text. Shown only to compare with the helper.
Private Function ValReading(ByVal source As String) As Variant
    On Error GoTo Failed
    ValReading = Val(source)
    Exit Function
Failed:
    ValReading = "error " & Err.Number
End Function

' What CDbl or CDate makes of the text on this machine. The answer depends on your regional settings.
Private Function MachineReading(ByVal kind As String, ByVal source As String) As String
    On Error GoTo Failed
    If kind = "date" Then
        MachineReading = CStr(CDate(source))
    Else
        MachineReading = CStr(CDbl(source))
    End If
    Exit Function
Failed:
    MachineReading = "error " & Err.Number
End Function

Private Sub WriteMachineSettings(ByVal ws As Worksheet)
    Dim orderCode As Long

    ws.Cells(1, 1).Value2 = "Regional settings Excel reports on this machine"
    ws.Cells(2, 1).Value2 = "Decimal separator"
    ws.Cells(3, 1).Value2 = "Thousands separator"
    ws.Cells(4, 1).Value2 = "Date order"
    ws.Range("B2:B4").NumberFormat = "@"
    ws.Cells(2, 2).Value2 = Application.International(xlDecimalSeparator)
    ws.Cells(3, 2).Value2 = Application.International(xlThousandsSeparator)
    orderCode = Application.International(xlDateOrder)
    Select Case orderCode
        Case 0
            ws.Cells(4, 2).Value2 = "MDY"
        Case 1
            ws.Cells(4, 2).Value2 = "DMY"
        Case 2
            ws.Cells(4, 2).Value2 = "YMD"
    End Select
End Sub

Private Sub WriteCheckHeader(ByVal ws As Worksheet)
    Dim headers As Variant
    Dim i As Long

    headers = Array("case_id", "kind", "profile", "text", "Val reads", "CDbl or CDate here", "helper reads", "expected", "status")
    For i = 0 To UBound(headers)
        ws.Cells(FIRST_CASE_ROW - 1, i + 1).Value2 = headers(i)
    Next i
End Sub

Private Function FreshSheet(ByVal sheetName As String) As Worksheet
    Dim ws As Worksheet

    For Each ws In ThisWorkbook.Worksheets
        If StrComp(ws.Name, sheetName, vbTextCompare) = 0 Then
            ws.Cells.Clear
            Set FreshSheet = ws
            Exit Function
        End If
    Next ws
    Set ws = ThisWorkbook.Worksheets.Add(After:=ThisWorkbook.Worksheets(ThisWorkbook.Worksheets.Count))
    ws.Name = sheetName
    Set FreshSheet = ws
End Function

' Reads a plain text file that sits next to the workbook, one array item per line.
Private Function ReadLines(ByVal fileName As String) As String()
    Dim filePath As String
    Dim fileNo As Integer
    Dim content As String

    If Len(ThisWorkbook.Path) = 0 Then
        Err.Raise vbObjectError + 513, , "Save the workbook first, so the CSV files can be found next to it."
    End If
    filePath = ThisWorkbook.Path & Application.PathSeparator & fileName
    fileNo = FreeFile
    Open filePath For Binary Access Read As #fileNo
    content = Space$(LOF(fileNo))
    Get #fileNo, , content
    Close #fileNo
    content = Replace(content, vbCrLf, vbLf)
    ReadLines = Split(content, vbLf)
End Function
