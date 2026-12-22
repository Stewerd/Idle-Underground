$ErrorActionPreference="Stop"
Set-Location $PSScriptRoot
if (!(Test-Path status.json)) { Copy-Item report.json status.json }
$l=[Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,8766)
$l.Start()
$names=@("main|mine|save|run","world","career|wallet","feedback")
try {
while($true){
 $client=$l.AcceptTcpClient()
 try {
 $s=$client.GetStream()
 $s.ReadTimeout=1500
 $r=[IO.StreamReader]::new($s)
 $req=$r.ReadLine().Split(" ")[1].Split("?")[0]
 while($r.ReadLine()){}
 $mime="text/html; charset=utf-8"
 if($req -eq "/state"){
  $mime="application/json"
  $a=Get-Content status.json -Raw | ConvertFrom-Json
  $f=@(Get-ChildItem ../.. -Recurse -File -Filter "*.gd" | Sort-Object LastWriteTime -Descending)
  $rows=foreach($n in $names){
   $m=@($f | Where-Object { $_.BaseName -match "^($n)$" })
   if($m.Count){@{file=$m[0].Name;time=([DateTimeOffset]$m[0].LastWriteTime).ToUnixTimeMilliseconds()}}else{@{file="Awaiting first edit";time=0}}
  }
  $a | Add-Member -NotePropertyName edits -NotePropertyValue @($rows)
  $a | Add-Member -NotePropertyName now -NotePropertyValue ([DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds())
  $a | Add-Member -NotePropertyName preview -NotePropertyValue (Test-Path preview.png)
  $a | Add-Member -NotePropertyName captures -NotePropertyValue @(Get-ChildItem -Filter "shaft?.png").Count
  $bytes=[Text.Encoding]::UTF8.GetBytes(($a | ConvertTo-Json -Compress -Depth 5))
 }elseif($req -match "^/shaft[0-7]\.png$"){
  $mime="image/png"
  $bytes=[IO.File]::ReadAllBytes((Join-Path $PWD $req.Substring(1)))
 }elseif($req -eq "/preview.png" -and (Test-Path preview.png)){
  $mime="image/png"
  $bytes=[IO.File]::ReadAllBytes((Join-Path $PWD "preview.png"))
 }elseif($req -eq "/"){$bytes=[IO.File]::ReadAllBytes((Join-Path $PWD "studio.html"))}else{continue}
 $head=[Text.Encoding]::ASCII.GetBytes("HTTP/1.1 200 OK`r`nContent-Type: $mime`r`nContent-Length: $($bytes.Length)`r`nCache-Control: no-store`r`nConnection: close`r`n`r`n")
 $s.Write($head);$s.Write($bytes)
 }catch{ $_.Exception.Message | Add-Content studio.log }finally{$client.Close()}
}
}finally{$l.Stop()}


