# Ansible - Laboratorio Cloud Security & DevSecOps (AWS Learner Lab)

Configura le 3 EC2 create da Terraform:

| Host | Ruoli |
|---|---|
| `waf` (subnet pubblica, bastion) | common, waf (Nginx + ModSecurity + OWASP CRS), wazuh_agent |
| `juiceshop` (subnet privata) | common, juice_shop (Docker), wazuh_agent |
| `siem` (subnet privata) | common, wazuh_server (manager + indexer + dashboard) |

## Posizione nel repository

```
repo/
├── terraform/
└── ansible/          <- questa cartella
```

## Prerequisiti

- Terraform applicato, con questi output in `terraform/outputs.tf`:
  `waf_public_ip`, `juiceshop_private_ip`, `siem_private_ip`
- La chiave `labsuser.pem` del Learner Lab (AWS Details -> Download PEM), con `chmod 400`
- Ansible (pacchetto `ansible`, non solo `ansible-core`) e le collection:

```bash
ansible-galaxy collection install -r requirements.yml
```

## Uso

```bash
cd ansible
export LAB_KEY=~/.ssh/labsuser.pem
python3 scripts/gen_inventory.py          # crea inventory/hosts.yml dagli output Terraform
ansible all -m ping                       # test connettivita' (le VM private passano dal WAF)
ansible-playbook site.yml                 # deploy completo
```

Wazuh impiega 10-20 minuti. Le password generate si salvano in `ansible/.secrets/wazuh-install-files.tar`
(cartella ignorata da git; per leggerle: `tar -xOf .secrets/wazuh-install-files.tar wazuh-install-files/wazuh-passwords.txt`).

## Cambiare la modalita' del WAF

```bash
ansible-playbook site.yml --tags waf -e waf_mode=off            # baseline, Fase 2 Offensive
ansible-playbook site.yml --tags waf -e waf_mode=DetectionOnly  # solo rilevamento
ansible-playbook site.yml --tags waf -e waf_mode=On             # blocco attivo, Fase 3 Difesa
```

## Accesso alla dashboard Wazuh (tunnel SSH tramite il WAF)

```bash
ssh -i $LAB_KEY -L 8443:<siem_private_ip>:443 ubuntu@<waf_public_ip>
# poi apri https://localhost:8443  (utente admin, password nel file .secrets)
```

## Nota sul Learner Lab

IP e credenziali cambiano a ogni sessione: dopo un nuovo `terraform apply`
rigenera l'inventario con `scripts/gen_inventory.py`.
