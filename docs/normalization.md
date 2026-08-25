# SentinelX Normalization Strategy
## "Different Vendors. One Security Language."

## 1. The Normalization Problem
Every network hardware vendor articulates security controls in a bespoke dialect:
- **Cisco IOS**: `ip ssh version 2`
- **Juniper Junos**: `set system services ssh protocol-version v2`
- **Palo Alto**: `set deviceconfig system ssh protocol-version 2`
- **Arista EOS**: `management ssh \n protocol version 2`

Without normalization, writing multi-vendor compliance rules requires $O(N \times M)$ rules ($N$ vendors $\times$ $M$ compliance controls).
With SentinelX's vendor-neutral normalization schema, compliance rules are written **once** ($O(M)$), and apply universally across all network equipment.

## 2. Normalized Security Schema Hierarchy (`NormalizedSecurityConfig`)
```
NormalizedSecurityConfig
├── device
│   ├── hostname: str
│   ├── vendor: str
│   ├── os_family: str
│   └── os_version: str
├── management
│   ├── ssh: { enabled: bool, version: int, timeout_seconds: int, max_auth_retries: int }
│   ├── telnet: { enabled: bool }
│   ├── session_timeout_seconds: int
│   ├── http_server_enabled: bool
│   └── https_server_enabled: bool
├── authentication
│   ├── aaa_enabled: bool
│   ├── radius_servers: List[str]
│   ├── tacacs_servers: List[str]
│   └── password_encryption_enabled: bool
├── logging
│   ├── syslog_enabled: bool
│   ├── syslog_servers: List[str]
│   └── timestamp_log_enabled: bool
└── time_sync
    ├── ntp_enabled: bool
    ├── ntp_servers: List[str]
    └── ntp_authenticated: bool
```

## 3. Preservation of Evidence
Every normalized field retains an entry in `evidence_map` containing:
- `source_file`: Filename on disk
- `line_start` & `line_end`: Exact lines from original unedited configuration
- `raw_lines`: Verbatim directive text
- `confidence`: Extraction confidence score (0.0 to 1.0)
