# Reading the data

> **Current.** Applies to all the files in `data/`.

## Start from the index

`data/index.json` lists every file, newest first. Read it instead of writing the year in your code, and new years will appear without changes.

```js
const BASE = "https://raw.githubusercontent.com/Cumulo-pro/cumulo-activity-tracker/main/data/";
const get = async (file) => {
  const res = await fetch(BASE + file, { cache: "no-store" });
  if (!res.ok) throw new Error(`${file}: HTTP ${res.status}`);
  return res.json();
};

const index = await get("index.json");
const years = await Promise.all(index.files.map((f) => get(f.file)));
const events = years.flat();
```

Fields of each file in the index:

| Field | Description |
|---|---|
| `file` | Name of the file in `data/` |
| `format` | Format of its entries, 1 or 2 |
| `from`, `to` | First and last month it covers |
| `sha256` | Only in closed years. SHA-256 of the file |
| `celestia` | Only in closed years. Where the file was published: `chain_id`, `height`, `time`, `tx`, `namespace`, `commitment` and `signer` |

A closed year does not change. You can check it on the [Verify page](https://cumulo.pro/services/activity/verify) or with its `sha256`.

Each file is a list of entries, newest first. GitHub can take a few minutes to serve a new version.

## Combine both formats

The main fields have the same name in both formats: `id`, `date`, `incident_type`, `status`, `chain`, `network`, `node_type`, `client`, `note`, `url`, `proposal_number` and `vote`. The differences are in their values:

| Field | Format 1 | Format 2 |
|---|---|---|
| `incident_type` | 21 values, some of them equivalent | 13 values |
| `status` | `completed`, `active`, `in_progress`, `resolved` or missing | `scheduled`, `in_progress`, `completed`, `cancelled` |
| `network` | Can include the testnet name, as in `testnet (mocha-5)` | Only the network. The name is in `network_name` |
| `node_type` | List, or text separated by commas | Always a list |
| `client` | Text, list or missing | Text or list |
| Proposal number | `proposal_number`, `proposal_id` or only in the text | `proposal_number` |

Equivalent types:

| Format 1 | Format 2 |
|---|---|
| `update`, `security_upgrade`, `infrastructure_update` | `upgrade` |
| `governance_vote` | `governance_proposal` |
| `infrastructure_deployment`, `setup` | `deployment` |
| `migration` | `infrastructure_migration` |
| `horcrux_maintenance` | `maintenance` |
| `service_disruption` | `incident` |
| `parameter_change` | `validator_change` |
| `investigation` | `audit` |

## Entries for two networks

An entry with `"network": "mainnet/testnet"` belongs to both networks. To filter by network, look for the name inside the value instead of comparing the whole text:

```js
const inNetwork = (entry, name) => String(entry.network).toLowerCase().includes(name);
```
