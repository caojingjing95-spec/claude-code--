$html = Get-Content "C:\Users\zhouyingchen\Downloads\世界杯赛程 - 搜索.html" -Raw -Encoding utf8

# Find match URLs
$p1 = 'href="[^"]*sportsdetails[^"]*q=World%20Cup[^"]*seasonyear=2026[^"]*"'
$m1 = [regex]::Matches($html, $p1, [Text.RegularExpressions.RegexOptions]::IgnoreCase)
Write-Output "Match URLs: $($m1.Count)"
foreach ($match in $m1[0..5]) {
    Write-Output "  $($match.Value)"
}

# bsp_schedule class
$p2 = 'class="[^"]*bsp_schedule[^"]*"'
$m2 = [regex]::Matches($html, $p2, [Text.RegularExpressions.RegexOptions]::IgnoreCase)
Write-Output "bsp_schedule: $($m2.Count)"

# Any bsp_game class
$p3 = 'bsp_game'
$m3 = [regex]::Matches($html, $p3, [Text.RegularExpressions.RegexOptions]::IgnoreCase)
Write-Output "bsp_game refs: $($m3.Count)"

# bsp_matchday or bsp_round
$p4 = 'bsp_matchday|bsp_round|bsp_group'
$m4 = [regex]::Matches($html, $p4, [Text.RegularExpressions.RegexOptions]::IgnoreCase)
Write-Output "Matchday/Round/Group refs: $($m4.Count)"
