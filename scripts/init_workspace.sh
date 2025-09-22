#!/bin/bash
# Initialize workspace for POS-Sim-UI
# This script creates necessary directories and default configuration files

# Create required directories
dirs=(
    "data/outbox"
    "data/outgoing"
    "mediamtx"
    "app/bin"
    "videos"
)

for dir in "${dirs[@]}"; do
    mkdir -p "$dir"
    echo "Created directory: $dir"
done

# Create default config.json if it doesn't exist
config_path="data/config.json"
if [ ! -f "$config_path" ]; then
    cat > "$config_path" << 'EOF'
{
    "target_host": "127.0.0.1",
    "target_port": 1003,
    "protocol": "TCP",
    "message_format": "TEXT",
    "rate_tps": 5,
    "line_timestamp": "EPOCH",
    "history_retention": 5000,
    "site_id": "1",
    "terminal_id": "POS1",
    "operator": "101",
    "operator_name": "Operator",
    "profile_name": "",
    "target_proto": "TCP",
    "translator_compat": false,
    "terminals": [
        {
            "terminal_id": "Terminal1",
            "site_id": "1",
            "operator": "101",
            "operator_name": "Operator1"
        }
    ]
}
EOF
    echo "Created default config.json"
fi

# Create empty automation schedules/tasks if they don't exist
automation_dir="data/automation"
mkdir -p "$automation_dir"

schedules_path="$automation_dir/schedules.json"
if [ ! -f "$schedules_path" ]; then
    echo "[]" > "$schedules_path"
    echo "Created empty schedules.json"
fi

tasks_path="$automation_dir/tasks.json"
if [ ! -f "$tasks_path" ]; then
    echo "[]" > "$tasks_path"
    echo "Created empty tasks.json"
fi

echo -e "\nWorkspace initialized successfully!"
echo "Next steps:"
echo "1. Create virtual environment: python -m venv .venv"
echo "2. Activate virtual environment:"
echo "   - Windows: .venv\\Scripts\\activate"
echo "   - Linux/Mac: source .venv/bin/activate"
echo "3. Install dependencies: pip install -r requirements.txt"
echo "4. Copy any video files to the videos/ directory"
echo "5. Start the app: python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"