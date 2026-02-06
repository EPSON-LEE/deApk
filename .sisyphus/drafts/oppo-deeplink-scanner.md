# Draft: Enhanced OPPO Deep Link Scanner

## User's Request
Implement an enhanced Android Deep Link Scanner specifically for OPPO devices with:
1. Batch processing (5 apps at a time with interactive continue/stop)
2. Enhanced taint analysis (Intent data → loadUrl with domain whitelist validation)
3. PoC HTML generation for confirmed vulnerabilities
4. Use oppo/ directory structure
5. Better output formatting with batch summaries
6. Track total progress and vulnerability count

## Current Context
- Device: OPPO (4DZXGIZPCUEQ49YT) connected via ADB
- Project structure: oppo/{apks,reports,temp}
- Tools available: jadx, adb, aapt, python3, grep, awk, sed
- Existing script: .opencode/skills/android-deeplink-scanner/scripts/scan_system_apps.sh
- PoC template: .opencode/skills/android-deeplink-scanner/resources/poc_template.html

## Requirements Confirmed
✓ Batch size: 5 apps
✓ Interactive flow with "continue" or "stop" prompts
✓ Enhanced taint analysis: Intent data → loadUrl
✓ Domain whitelist validation check
✓ PoC generation: Yes
✓ Directory: oppo/ (not ./reports, ./temp)
✓ Expected output format: Provided in request

## Final Decisions

**1. Domain whitelist validation patterns (DETECTED)**:
- Constants: ALLOWED_DOMAINS, TRUSTED_DOMAINS, WHITELIST
- String checks: .equals("domain.com"), .startsWith("https://")
- Regex patterns: Pattern.compile("^https://(domain1|domain2)\\.com")
- Host validation: host.endsWith(".oppo.com"), Uri.parse().getHost().equals()
- Methods: validateUrl(), checkDomain(), isTrustedDomain()

**2. PoC generation scope:**
- ONLY for confirmed vulnerabilities (Intent data + loadUrl + NO whitelist validation)

**3. Report output format:**
- Primary: Console text with batch summaries
- Secondary: PoC HTML files in ./oppo/reports/[PACKAGE]_poc.html
- Optional: ./oppo/reports/summary.json

**4. Package filtering:**
- Skip: android.*, com.google.android.*, com.android.*
- Scan: All other OPPO system packages from adb shell pm list packages -s

**5. Portability:**
- Generic script: scan_oppo.sh [vendor_dir]
- No hardcoded device ID - accepts any ADB connected device

**6. Taint analysis depth:**
- Advanced: Full data flow tracing from Intent parameter to loadUrl
- Cross-method analysis within Activity class
- Track getIntent().getData().getQueryParameter() → variable → webView.loadUrl()
- Check for ANY sanitization between source and sink

**7. Testing approach:**
- Manual verification with actual OPPO device via ADB
- User controls pace with batch processing
- No automated tests
