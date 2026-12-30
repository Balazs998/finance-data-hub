Attribute VB_Name = "FDH_LocaleConvert"
Option Explicit

' Convert amounts and dates from text using the file's own punctuation.
' Nothing in this module reads the regional settings of the machine.
' The text is checked character by character, and only digit-only strings
' reach CDec and CLng.
'
' TryParseAmount("1.466.143,86", ",", ".", amount) gives 1466143.86
' TryParseDate("07.09.2026", "DMY", ".", result) gives 2026-09-07
'
' Both functions return False and leave result unchanged when the text does not match.
' Import: Alt+F11, File, Import File, then save the workbook as .xlsm.

Private Const MAX_WHOLE_DIGITS As Long = 14
Private Const MAX_DECIMAL_DIGITS As Long = 4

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

Private Function GroupsAreValid(ByVal wholeText As String, ByVal thousandsSep As String) As Boolean
    Dim groups() As String
    Dim i As Long

    groups = Split(wholeText, thousandsSep)
    If Len(groups(0)) < 1 Or Len(groups(0)) > 3 Then Exit Function
    For i = 1 To UBound(groups)
        If Len(groups(i)) <> 3 Then Exit Function
    Next i
    GroupsAreValid = True
End Function

Private Function IsDigitChar(ByVal ch As String) As Boolean
    Dim code As Long

    If Len(ch) <> 1 Then Exit Function
    code = AscW(ch)
    IsDigitChar = (code >= 48 And code <= 57)
End Function

Private Function IsDigits(ByVal s As String) As Boolean
    Dim i As Long

    If Len(s) = 0 Then Exit Function
    For i = 1 To Len(s)
        If Not IsDigitChar(Mid$(s, i, 1)) Then Exit Function
    Next i
    IsDigits = True
End Function
