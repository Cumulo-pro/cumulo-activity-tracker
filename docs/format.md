# Format reference

> **Current.** Format 2, used from 1 January 2027. For older entries see [reading the data](reading-the-data.md).

Each data file is a JSON list, newest entry first. The exact rules are in the [schema](../schema/activity.schema.json), and there are real [examples](../examples/examples.json).

## Common fields

| Field | Required | Values | Description |
|---|---|---|---|
| `id` | Always | Text | Unique slug: {chain}-{network}-{type}-{keyword}-{YYYY-MM-DD} |
| `date` | Always | `YYYY-MM-DDTHH:MM:SSZ` | When the event happened, in UTC. Not the date it was recorded |
| `date_precision` | Always | `minute`, `day` | day when the time is unknown, so 00:00:00Z is not ambiguous |
| `recorded_at` | Always | `YYYY-MM-DDTHH:MM:SSZ` | When the entry was published |
| `updated_at` | If the entry changed | `YYYY-MM-DDTHH:MM:SSZ` | Last change to a published entry, for example when a vote closes |
| `incident_type` | Always | See below | Type of event. See the next table |
| `status` | Always | `scheduled`, `in_progress`, `completed`, `cancelled` | State of Cumulo's own action, never the state of the proposal |
| `chain` | Always | `Arcium`, `Avail`, `Axone`, `Celestia`, `Concordium`, `Cosmos Hub`, `Dymension`, `Empower`, `Espresso`, `FLOP`, `Fuel`, `GenLayer`, `Gnoland`, `IBC Relayer`, `Imua`, `Infrastructure`, `Limonata`, `Massa`, `Monad`, `Quicksilver`, `SEDA`, `Starknet`, `Story`, `Warden Protocol`, `XRPL EVM` | Canonical name |
| `network` | Always | `mainnet`, `testnet`, `devnet`, `mainnet/testnet` | mainnet/testnet: same change, same version and same day on both networks |
| `network_name` | Recommended for testnets | Text | Testnet name: mocha-5, provider, decaf, bradbury |
| `chain_id` | Recommended | Text or list | On-chain chain ID. A list when the entry covers two networks |
| `affected` | If `chain` is `Infrastructure` | List | Chains affected by a change that covers several of them. Required when chain is Infrastructure |
| `node_type` | Always | List of: `validator`, `sentry`, `signer`, `rpc`, `full_node`, `archive`, `backup`, `snapshot`, `bridge`, `consensus`, `fibre`, `relayer`, `indexer`, `sidecar`, `sequencer`, `attestation`, `da`, `websocket` | Role of the nodes involved |
| `client` | `upgrade` | Text or list | Client and version running after the event |
| `note` | Always | Text | Summary in English, 2 to 5 sentences. No IPs, host names, providers or locations |
| `url` | `upgrade`, `governance_proposal` | URL | Main source |
| `evidence` | `slashing_event` | List | Extra proof. Each item has a `type` and a `url` or a `hash` |
| `related` | No | List | Related ids |
| `amends` | `correction` | Text | id of the entry it corrects, which may be in the file of another year |

## Fields by type of event

| `incident_type` | Also required |
|---|---|
| `upgrade` | `client`, `url`, `upgrade` |
| `governance_proposal` | `url`, `governance`. On-chain also `proposal_number`, and `vote` if a vote was cast |
| `incident` | `incident`, `impact`, `window` |
| `maintenance` | `impact`, `window` |
| `slashing_event` | `slashing`, `incident`, `impact`, `window`, `evidence` |
| `security_mitigation` | `security` |
| `validator_change` | `change` |
| `correction` | `amends` |
| `deployment`, `infrastructure_migration`, `configuration`, `decommission`, `audit` | Nothing else |

`window`, `impact`, `evidence` and `related` can be added to any type.

## `window`

Actual window of the operation or of the impact.

| Field | Required | Values | Description |
|---|---|---|---|
| `start` | Yes | `YYYY-MM-DDTHH:MM:SSZ` | Start |
| `end` | No | `YYYY-MM-DDTHH:MM:SSZ` | End. Left out while still open |

## `impact`

What the network or users noticed.

| Field | Required | Values | Description |
|---|---|---|---|
| `signing` | Yes | `none`, `degraded`, `outage` | Signing, attesting or proposing blocks |
| `public_services` | Yes | `none`, `degraded`, `outage` | RPC, API, snapshots |
| `measurement_only` | No | `true` or `false` | true when only monitoring was affected, not the service |
| `missed` | No | `count` and `unit`: `blocks`, `attestations`, `proposals`, `slots`, `epochs` |  |

## `upgrade`

| Field | Required | Values | Description |
|---|---|---|---|
| `from` | No | Text | Previous version |
| `to` | Yes | Text | New version |
| `urgency` | Yes | `routine`, `coordinated`, `security`, `emergency` |  |
| `mandatory` | Yes | `true` or `false` | The network required this upgrade |
| `scheduled_height` | No | Integer | Announced height |
| `scheduled_at` | No | `YYYY-MM-DDTHH:MM:SSZ` | Announced deadline or time |
| `applied_at` | No | `YYYY-MM-DDTHH:MM:SSZ` | Actual time of application |
| `on_schedule` | No | `true` or `false` | Applied within the announced window |
| `proposal_number` | No | Integer | Proposal that approved it |

A mandatory upgrade that is completed also needs `applied_at`, `on_schedule` and either `scheduled_height` or `scheduled_at`.

## `governance`

| Field | Required | Values | Description |
|---|---|---|---|
| `channel` | Yes | `onchain`, `offchain` | offchain for polls without a proposal number or a vote transaction |
| `vote_option` | Yes | `YES`, `NO`, `NO_WITH_VETO`, `ABSTAIN`, `DID_NOT_VOTE` |  |
| `proposal_type` | No | `software_upgrade`, `parameter_change`, `community_spend`, `validator_set`, `ibc_client`, `text`, `other` |  |
| `voting_end` | No | `YYYY-MM-DDTHH:MM:SSZ` | End of voting |
| `outcome` | Yes | `open`, `passed`, `rejected`, `failed`, `withdrawn` | Result of the proposal |
| `reason` | No | Text | Reason for the vote. Required unless the vote was YES |

Next to this block, `proposal_number` holds the on-chain number and `vote` the URL of the transaction. In polls with other options, `YES` means in favour and `NO` against.

## `incident`

| Field | Required | Values | Description |
|---|---|---|---|
| `origin` | Yes | `cumulo`, `provider`, `upstream_software`, `network`, `third_party` | Where the problem came from, so Cumulo's own failures are separate from those of the network |
| `severity` | Yes | `critical`, `major`, `minor` |  |
| `detected_by` | No | `monitoring`, `manual`, `community`, `provider`, `team` |  |
| `detected_at` | No | `YYYY-MM-DDTHH:MM:SSZ` | Detection time |
| `root_cause` | No | Text | Root cause in one sentence |
| `corrective_actions` | No | List |  |
| `postmortem` | No | URL | Required for critical and major incidents of origin cumulo |

Completed incidents of origin `cumulo` with severity `critical` or `major` also need `root_cause`, `corrective_actions` and `postmortem`.

## `slashing`

| Field | Required | Values | Description |
|---|---|---|---|
| `kind` | Yes | `jailed`, `downtime_slash`, `double_sign`, `tombstoned` |  |
| `funds_slashed` | Yes | `true` or `false` | Delegated funds were lost |
| `jailed_at` | No | `YYYY-MM-DDTHH:MM:SSZ` | Jailed at |
| `unjailed_at` | No | `YYYY-MM-DDTHH:MM:SSZ` | Unjailed at |

## `security`

| Field | Required | Values | Description |
|---|---|---|---|
| `advisories` | Yes | List |  |

## `change`

| Field | Required | Values | Description |
|---|---|---|---|
| `field` | Yes | `commission`, `consensus_key`, `operator_key`, `signing_setup`, `moniker`, `self_stake`, `active_set`, `payout_address` |  |
| `from` | No | Text | Previous value |
| `to` | Yes | Text | New value |

Leave `from` out if the previous value is not public.

## Writing rules

- One entry with `mainnet/testnet` when the change, the version and the day are the same on both networks. Two entries otherwise.
- `status` is about what Cumulo did. A vote already cast is `completed`, even if voting is still open.
- Signals for an upgrade are not votes. They go in the `upgrade` entry, `in_progress` until the network reaches the quorum, with the transaction in `evidence`.
- Facts that are not known are left out. They are never estimated.
- No IP addresses, host names, internal names, providers, locations, open ports, P2P identifiers or pending vulnerabilities.
