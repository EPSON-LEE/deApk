#!/bin/bash
# Quick start script for Android Deep Link Scanner v2.0
# Usage: ./scan.sh [vendor] [options]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_SCRIPT="$SCRIPT_DIR/.opencode/skills/android-deeplink-scanner/cli/main.py"

if [ ! -f "$PYTHON_SCRIPT" ]; then
    echo "❌ Scanner script not found at: $PYTHON_SCRIPT"
    exit 1
fi

echo "🔍 Android Deep Link Scanner v2.0"
echo "===================================="

if [ -z "$1" ]; then
    echo "Usage: $0 [vendor] [options]"
    echo ""
    echo "Vendors: huawei, oppo, xiaomi, honor, vivo"
    echo ""
    echo "Options:"
    echo "  --resume          Resume previous scan"
    echo "  --base-dir DIR    Custom base directory"
    echo ""
    echo "Examples:"
    echo "  $0 oppo"
    echo "  $0 xiaomi --resume"
    echo "  $0 huawei --base-dir ./custom"
    echo ""
    echo "Commands:"
    echo "  list-vendors     List available vendors"
    echo "  check-env        Check environment"
    exit 1
fi

python3 "$PYTHON_SCRIPT" "$@"
