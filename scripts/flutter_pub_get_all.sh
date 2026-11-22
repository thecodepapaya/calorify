#!/bin/bash

# Resolves dependencies for every Flutter app and shared package. They are
# members of the pub workspace rooted at app/pubspec.yaml, so one
# `flutter pub get` there writes the single app/pubspec.lock.

# Source common utilities
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/common.sh"

# Store original directory
store_original_dir

# Change to git root directory. Calling the helper directly matters: command
# substitution would run its `cd` in a subshell.
change_to_git_root

print_header "Resolving the Flutter pub workspace (app/)"

cd app || { print_error "Cannot access app/"; exit 1; }

OUTPUT=$(run_command_silent flutter pub get)
EXIT_CODE=$?

print_summary_header
if [ $EXIT_CODE -eq 0 ]; then
    print_summary_all_success "Workspace dependencies resolved successfully!"
    exit 0
else
    print_summary_failed 1
    print_compact_error "$OUTPUT"
    exit 1
fi
