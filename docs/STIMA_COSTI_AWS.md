# Stima dei costi e dimensionamento AWS

**Consegna:** Stima dei costi licenze AWS  
**Gruppo:** 5 — Laboratorio Integrato  
**Data della stima:** 18 dicembre 2026  
**Stato:** stima preliminare per laboratorio, da confermare con un `terraform plan`

## 1. Oggetto e perimetro

La consegna richiede il dimensionamento delle istanze previste per il laboratorio e la stima dei costi AWS necessari al loro utilizzo. Questo documento usa AWS come riferimento: eventuali riferimenti ad Azure presenti nei materiali iniziali sono trattati come refusi.

La voce “licenze AWS” è interpretata come costo dei servizi consumati. Il codice non introduce licenze commerciali per Ubuntu, Docker, Nginx, ModSecurity/OWASP CRS, Wazuh o OWASP Juice Shop. Eventuali contratti di supporto o licenze enterprise sono fuori perimetro e devono essere quotati separatamente.

La stima è riferita a **12 ore di esecuzione** in `us-east-1`, con prezzi On-Demand Linux/Unix, prima di tasse, crediti o sconti del Learner Lab.

## 2. Architettura di riferimento

Il Terraform corrente costituisce una base coerente per un laboratorio a bassa intensità:

```text
VPC 10.20.0.0/16 — singola Availability Zone
├── Subnet pubblica 10.20.1.0/24
│   └── WAF/reverse proxy — EC2 t3.small — IP pubblico
└── Subnet privata 10.20.2.0/24
    ├── OWASP Juice Shop — EC2 t3.small — Docker
    └── SIEM Wazuh — EC2 t3.large — 60 GB gp3

Internet Gateway + NAT Gateway + route table separate + Security Group dedicati
```

Il WAF è l'unico punto esposto; Juice Shop e SIEM restano privati e il SIEM è amministrabile tramite SSM. Il modello è adatto a validare il flusso Red Team/Blue Team, ma non rappresenta un'architettura ad alta disponibilità.

## 3. Dimensionamento delle istanze

| Ruolo | Workload | Tipo Terraform | vCPU / RAM | Storage assunto | Valutazione |
| --- | --- | --- | --- | ---: | --- |
| WAF | Nginx, reverse proxy, ModSecurity/OWASP CRS | `t3.small` | 2 / 2 GiB | 8 GiB gp3 | Adeguato per traffico didattico e test sequenziali. Passare a `t3.medium` se CRS e test paralleli producono pressione CPU/RAM. |
| Juice Shop | Docker e applicazione vulnerabile | `t3.small` | 2 / 2 GiB | 8 GiB gp3 | Adeguato per pochi client e dataset di laboratorio. |
| SIEM | Wazuh manager, indexer e dashboard all-in-one | `t3.large` | 2 / 8 GiB | 60 GiB gp3 | Baseline ragionevole per pochi endpoint e una finestra di test; monitorare memoria, indice e spazio disco. |

Il dimensionamento non va interpretato come sizing produttivo. Il SIEM concentra tre componenti sulla stessa macchina; per produzione andrebbero valutati separazione dei ruoli, più AZ e storage dimensionato sui volumi di log.

## 4. Assunzioni di prezzo

- Regione: `us-east-1`.
- Sistema: Linux/Unix, acquisto On-Demand.
- Finestra: 12 ore, tre istanze sempre accese.
- Due IPv4 pubblici: WAF e NAT Gateway.
- Un NAT Gateway per la subnet privata, senza traffico conteggiato nella stima base.
- Volumi root WAF e Juice Shop assunti pari a 8 GiB ciascuno; il SIEM usa 60 GiB gp3. Se il modulo EC2 definisce dimensioni diverse, prevale il valore effettivo del plan.
- Il monitoraggio dettagliato EC2 è trattato come opzionale; il monitoraggio di base è incluso.
- Prezzi indicativi verificati sui listini AWS ufficiali il 18/12/2026; il preventivo finale deve essere ricalcolato con AWS Pricing Calculator o con il listino dell'account assegnato.

Riferimenti: [EC2 T3 On-Demand](https://aws.amazon.com/ec2/instance-types/t3/), [VPC — NAT Gateway e IPv4 pubblico](https://aws.amazon.com/vpc/pricing/), [EBS gp3](https://aws.amazon.com/ebs/pricing/), [CloudWatch detailed monitoring](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/manage-detailed-monitoring.html).

## 5. Stima per 12 ore

| Voce | Quantità / formula | Prezzo unitario | Costo 12 h |
| --- | ---: | ---: | ---: |
| WAF `t3.small` | 1 × 12 h | $0.0209/h | $0.2508 |
| Juice Shop `t3.small` | 1 × 12 h | $0.0209/h | $0.2508 |
| SIEM `t3.large` | 1 × 12 h | $0.0835/h | $1.0020 |
| NAT Gateway | 1 × 12 h | $0.045/h | $0.5400 |
| IPv4 pubblico | 2 × 12 h | $0.005/h | $0.1200 |
| EBS gp3 | 76 GiB × 12/730 mesi | $0.08/GiB-mese | $0.1000 |
| **Totale base** |  |  | **$2.2636 ≈ $2.27** |

Il NAT Gateway aggiunge **$0.045 per ogni GiB elaborato**. Il traffico effettivo non è noto prima dei test e va quindi mantenuto come voce variabile.

Se si abilita il detailed monitoring per 7 metriche su 3 istanze, usando come ordine di grandezza $0.30 per metrica-mese e una proporzione di 12/730 ore, l'incremento stimato è circa **$0.105**. Il totale diventa quindi **$2.37**; il valore preciso dipende dalle metriche e dalla configurazione CloudWatch.

### Scenario WAF `t3.medium`

Se il WAF deve sostenere ModSecurity/CRS e test concorrenti, il passaggio a `t3.medium` aggiunge circa **$0.2508** per la finestra di 12 ore:

- totale base: circa **$2.52**;
- con l'ipotesi di detailed monitoring: circa **$2.62**.

## 6. Preventivo da comunicare al team Cloud

Per la configurazione attuale si propone di comunicare:

| Scenario | Importo indicativo per 12 h |
| --- | ---: |
| Configurazione base, senza traffico NAT e monitoring dettagliato | **$2.27** |
| Configurazione base con monitoring dettagliato stimato | **$2.37** |
| Budget prudenziale da autorizzare | **$3.00** |

Il budget prudenziale copre piccole variazioni di storage, metriche e traffico, ma **non** include grandi volumi di dati, snapshot, log CloudWatch, trasferimenti Internet, tasse o costi di supporto. Per un preventivo formale occorre indicare anche il numero di finestre da 12 ore previste nel mese.

## 7. Verifiche necessarie prima del preventivo definitivo

1. Eseguire `terraform plan` e confermare tipo istanza, dimensione dei root volume, numero di EIP e presenza del NAT Gateway.
2. Decidere se `monitoring = true` è realmente necessario per il laboratorio; abilitarlo solo se il team userà le metriche dettagliate.
3. Stimare i GiB elaborati dal NAT durante bootstrap, aggiornamenti e test; aggiungerli al preventivo con la tariffa per GiB.
4. Fissare versioni AMI, immagine Juice Shop e Wazuh: i riferimenti `most_recent`/`latest` cambiano il contenuto e possono alterare tempi e consumi.
5. Sostituire `admin_cidr = 0.0.0.0/0` con il CIDR amministrativo effettivo o usare SSM come canale primario.
6. Prima di ogni nuovo apply, usare un backend Terraform protetto: lo state non deve essere versionato nella repository.

## 8. Rischi e limiti della baseline

- Il bootstrap del WAF installa i pacchetti, ma la configurazione effettiva di ModSecurity e OWASP CRS deve essere verificata prima di considerare il WAF operativo.
- Il SIEM non risulta utile come monitoraggio endpoint finché WAF e Juice Shop non installano e non registrano gli agent Wazuh.
- La topologia è single-AZ e non offre alta disponibilità; è una scelta deliberata per contenere il costo del laboratorio.
- Il codice è AWS-specifico. L'eventuale passaggio a OpenStack richiede un provider e moduli Terraform dedicati; Ansible può restare il livello di configurazione più portabile.

