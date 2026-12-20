#!/usr/bin/env python3
"""Populate frontend/config.js from Terraform outputs after `terraform apply`."""
import json, subprocess
from pathlib import Path

project = Path(__file__).resolve().parent
tf_dir = project / "terraform"
out = json.loads(subprocess.check_output(["terraform", "output", "-json"], cwd=tf_dir))
def val(key): return out[key]["value"]
config = {
    "apiUrl": val("api_url"),
    "region": val("aws_region"),
    "userPoolId": val("cognito_user_pool_id"),
    "clientId": val("cognito_app_client_id"),
}
target = project / "frontend" / "config.js"
target.write_text("window.NOVA_CONFIG = " + json.dumps(config, indent=2) + ";\n", encoding="utf-8")
print("Updated", target)
print("Run `terraform apply` again from terraform/ to upload the configured frontend.")
