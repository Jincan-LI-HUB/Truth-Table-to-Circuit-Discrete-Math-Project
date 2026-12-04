# WO-03 publication manifest

The [SHA-256 file inventory](WO03_SHA256.json) lists each submitted payload, byte count, hash and change status. The inventory file itself is an additional changed path. The isolated clone stages only an explicit allowlist under Report Reconstruct and compares the exact staged paths and Git object identities before committing.

The published commit is a direct child of the accepted Gate 2R checkpoint bf7fc13381358e135a3b0bee1258fde7cb8a6137 on report/course-submission-reconstruction. Publication validation checks the immutable raw bytes of all selected payloads, including both final candidates, source edits, audit files, individual page previews and contact sheets. It checks that the remote main anchor remains 4e3fd485081f7a3dd4a23a54cbd5aa52db7d9587. A local post-push receipt records the full SHA, changed paths and remote byte comparisons.

New files were screened for credentials, unrelated personal information, transient build material and raw course distributions. The instructor workbook and template/handouts remain local. The public manuscript includes the team's derived benchmark comparisons and verified tables. Their reproduction from the original workbook requires locally authorized workbook access.
