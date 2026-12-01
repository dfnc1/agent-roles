# Safe Static Artifact Triage Checklist

| Artifact Type | Safe Read-Only Method | Forbidden Action |
|---|---|---|
| Suspicious Binary (ELF/PE/Mach-O) | Compute SHA-256, inspect magic bytes/headers/sections, extract printable strings, compute entropy | Executing the binary or loading it dynamically |
| Shell / Python / PowerShell Script | Read as plain text, inspect encoded blocks statically (decode base64/hex into text only without eval/exec) | Running `sh`, `python`, `eval`, or sourcing the script |
| SQLite Database | Open via URI `file:<path>?mode=ro&immutable=1` on a working copy | Opening read-write (replays WAL and changes hashes!) |
| ZIP / TAR Archive | Inspect member table (`zipfile.ZipFile.infolist()` / `tarfile.getmembers()`), validate paths & uncompressed sizes | Blind extraction (`extractall`) without path/size guards |
| Logs & Configs | Stream-read UTF-8 with `errors="replace"`, cite exact line numbers and UTC timestamps | Modifying files in place or uploading raw logs externally |
