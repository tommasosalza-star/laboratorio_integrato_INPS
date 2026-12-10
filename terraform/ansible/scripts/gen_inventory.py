#!/usr/bin/env python3
"""Genera inventory/hosts.yml a partire dagli output di Terraform.

Output Terraform richiesti: waf_public_ip, juiceshop_private_ip, siem_private_ip.
Uso:  python3 scripts/gen_inventory.py [--tf-dir ../terraform] [--key ~/.ssh/labsuser.pem]
"""
import argparse
import json
import os
import subprocess
import sys

REQUIRED = ("waf_public_ip", "juiceshop_private_ip", "siem_private_ip")


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    ansible_dir = os.path.dirname(here)

    p = argparse.ArgumentParser()
    p.add_argument("--tf-dir", default=os.path.join(ansible_dir, "..", "terraform"))
    p.add_argument("--tf-bin", default=os.environ.get("TF_BIN", "tofu"),
                   help="eseguibile IaC: tofu (default) oppure terraform")
    p.add_argument("--key",default=os.environ.get("LAB_KEY", "~/.ssh/labsuser.pem"))
    p.add_argument("--out", default=os.path.join(ansible_dir, "inventory", "hosts.yml"))
    args = p.parse_args()

    key = os.path.expanduser(args.key)
    try:
        raw = subprocess.run(
            [args.tf_bin, "output", "-json"],
            cwd=args.tf_dir, check=True, capture_output=True, text=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"Errore eseguendo 'terraform output': {exc}", file=sys.stderr)
        return 1

    outputs = {k: v["value"] for k, v in json.loads(raw).items()}
    missing = [k for k in REQUIRED if not outputs.get(k)]
    if missing:
        print(f"Output Terraform mancanti: {', '.join(missing)}", file=sys.stderr)
        return 1

    waf_ip = outputs["waf_public_ip"]
    proxy = (
        f'-o ProxyCommand="ssh -i {key} -o StrictHostKeyChecking=no '
        f'-o UserKnownHostsFile=/dev/null -W %h:%p -q ubuntu@{waf_ip}"'
    )

    content = f"""---
# Generato da scripts/gen_inventory.py - non committare
all:
  vars:
    ansible_user: ubuntu
    ansible_ssh_private_key_file: {key}
  children:
    waf:
      hosts:
        waf:
          ansible_host: {waf_ip}
    private:
      vars:
        ansible_ssh_common_args: '{proxy}'
      children:
        juiceshop:
          hosts:
            juiceshop:
              ansible_host: {outputs["juiceshop_private_ip"]}
        siem:
          hosts:
            siem:
              ansible_host: {outputs["siem_private_ip"]}
"""
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(content)
    print(f"Inventario scritto in {os.path.normpath(args.out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
