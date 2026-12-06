-- Subs & Play · drop a video on this app. It gets subtitles, syncs them, opens IINA.
property toolPath : "__TOOL__"

on runOne(posixFile)
	if (do shell script "test -x " & quoted form of toolPath & " && echo yes || echo no") is "no" then
		display dialog "subplay · missing" & return & toolPath buttons {"OK"} default button 1 with icon stop
		return
	end if
	do shell script "nohup " & quoted form of toolPath & " --notify " & quoted form of posixFile & " > /dev/null 2>&1 &"
end runOne

on open theFiles
	repeat with f in theFiles
		runOne(POSIX path of f)
	end repeat
end open

on run
	set picked to choose file with prompt "Pick a video file" of type {"public.movie"}
	runOne(POSIX path of picked)
end run
