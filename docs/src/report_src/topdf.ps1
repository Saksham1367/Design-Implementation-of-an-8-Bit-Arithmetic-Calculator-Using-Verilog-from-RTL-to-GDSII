# Open the report in a hidden Word instance, build the TOC / list-of-figures /
# list-of-tables fields, repaginate, save, and export a PDF.
param(
    [string]$Docx = "C:\Users\saksh\Desktop\Calculator_RTL_to_GDSII\06_Report\Minor_Project_Report.docx",
    [string]$Pdf  = "C:\Users\saksh\Desktop\Calculator_RTL_to_GDSII\06_Report\Minor_Project_Report.pdf"
)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($Docx, $false, $false)

    # Updating the lists changes how many pages they occupy, which shifts every
    # body page number, which the lists then have to be told about again. Two
    # passes left a couple of entries off by one, so iterate until the page
    # count stops moving (and always do at least three).
    $prev = -1
    foreach ($pass in 1..6) {
        foreach ($toc in $doc.TablesOfContents)  { $toc.Update() }
        foreach ($tof in $doc.TablesOfFigures)   { $tof.Update() }
        $doc.Fields.Update() | Out-Null
        $doc.Repaginate()
        $now = $doc.ComputeStatistics(2)
        Write-Output ("  pass {0}: {1} pages" -f $pass, $now)
        if ($pass -ge 3 -and $now -eq $prev) { break }
        $prev = $now
    }

    $pages = $doc.ComputeStatistics(2)   # wdStatisticPages
    $words = $doc.ComputeStatistics(0)   # wdStatisticWords
    Write-Output ("PAGES={0} WORDS={1}" -f $pages, $words)

    $doc.Save()
    $doc.ExportAsFixedFormat($Pdf, 17)   # wdExportFormatPDF
    $doc.Close(0)
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
Write-Output ("PDF: {0}" -f $Pdf)
