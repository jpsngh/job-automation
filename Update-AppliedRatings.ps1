$ErrorActionPreference='Stop'
$dir=Join-Path $PSScriptRoot 'results'
$ratings=@{}
Get-ChildItem $dir -Recurse -Filter AI-Job-Hunt.csv | Sort-Object FullName | ForEach-Object {
 $run=$_.Directory.Name
 foreach($r in (Import-Csv $_.FullName -Encoding UTF8)){
 $ratings["$($r.Company)|$($r.'Requisition ID')"]=@{row=$r;run=$run}
 }
}
$notes=@{}
$jobs=@(Import-Csv "$dir\applications.csv" -Encoding UTF8 | Group-Object Employer,ID)
$history="$dir\application-history.csv"
$current=foreach($g in $jobs){
 $final=@($g.Group | Where-Object Status -in 'Confirmed','Submitted','Sent')
 if($final.Count){$final[-1]}else{$g.Group[-1]}
}
if(!$current){return}
if(![IO.File]::Exists($history)){Copy-Item "$dir\applications.csv" $history}
else{
 $seen=@{}
 Import-Csv $history -Encoding UTF8 | ForEach-Object {$seen["$($_.Timestamp)|$($_.Employer)|$($_.ID)|$($_.Status)"]=1}
 $new=@(Import-Csv "$dir\applications.csv" -Encoding UTF8 | Where-Object {!$seen["$($_.Timestamp)|$($_.Employer)|$($_.ID)|$($_.Status)"]})
 if($new.Count){$new | Export-Csv $history -Append -NoTypeInformation -Encoding UTF8}
}
$current | Export-Csv "$dir\applications-current.tmp" -NoTypeInformation -Encoding UTF8
if(@(Import-Csv "$dir\applications-current.tmp").Count -ne $jobs.Count){throw 'Validation failed'}
Move-Item "$dir\applications-current.tmp" "$dir\applications.csv" -Force
$report=foreach($a in $current){

 if($a.Status -notin 'Confirmed','Submitted','Sent'){continue}
 $match=$ratings["$($a.Employer)|$($a.ID)"]
 $r=$match.row
 $parts=@([regex]::Matches([string]$r.'Score breakdown','[0-9]+(?:\.[0-9]+)?') | ForEach-Object {$_.Value})
 $row=[ordered]@{'Application date'=$a.Timestamp.Substring(0,10);Company=$a.Employer;Title=$a.Role;Status=$a.Status;'Score /10'=$r.Score;Salary=$r.Salary;Location=$r.Location;'Employment type'=$r.'Employment type';'Fit summary'=$r.'Fit summary';'Gaps and notes'=$(if($notes.ContainsKey($a.ID)){$notes[$a.ID]}else{$r.Gaps});'Required skills'=$r.'Required skills';'Preferred skills'=$r.'Preferred skills';'Core skills /4'=$parts[0];'Experience /2'=$parts[1];'Seniority /2'=$parts[2];'Practical fit /1'=$parts[3];'Preferred /1'=$parts[4];'Requisition ID'=$a.ID;'Job URL'=$a.URL;'Submission reference'=$a.Reference;'Rating source'=$(if($match){$match.run}elseif($r){'Retrospective estimate'}else{'Rating needed'})}
 foreach($key in @($row.Keys)){if($row[$key] -match '^\s*[=+@-]'){$row[$key]="'"+$row[$key]}}
 [pscustomobject]$row
}
if(!$report){return}
$report | Sort-Object {[double]$_.'Score /10'} -Descending | Export-Csv "$dir\Applied-Jobs-Ratings.csv" -Encoding UTF8 -NoTypeInformation

