# Database Schema

This directory contains database initialization scripts for PostgreSQL (with TimescaleDB extension) and MongoDB collections.

## PostgreSQL Database: `tor_analysis`

### Tables

#### Core Tables
- **users** - User accounts and authentication
- **tor_relays** - TOR network relay information
- **cases** - Investigation cases
- **case_suspect_ips** - Suspect IP addresses per case
- **packet_captures** - PCAP file metadata
- **analysis_results** - Traffic analysis results
- **reports** - Generated investigation reports
- **audit_logs** - System audit trail

#### Time-Series Tables (TimescaleDB)
- **correlation_events** - Entry-exit node correlations over time
- **network_flows** - Network flow statistics over time

#### Relationship Tables
- **circuit_paths** - Reconstructed TOR circuit paths

### Extensions Required
- `timescaledb` - Time-series data support
- `uuid-ossp` - UUID generation

### Initialization

The database is automatically initialized when Docker Compose starts:

```bash
docker-compose up -d postgres
```

Scripts run in order:
1. `01_schema.sql` - Create tables and indexes
2. `02_sample_data.sql` - Insert sample data for testing

### Manual Initialization

```bash
# Connect to PostgreSQL
psql -U tor_admin -d tor_analysis

# Run initialization scripts
\i database/init-scripts/01_schema.sql
\i database/init-scripts/02_sample_data.sql
```

## MongoDB Database: `tor_forensics`

### Collections
- **forensic_artifacts** - Memory dumps, browser artifacts
- **tls_fingerprints** - JA3/JA3S hashes
- **packet_metadata** - Detailed packet information
- **ml_predictions** - ML model predictions per packet sequence

### Document Structure

#### forensic_artifacts
```json
{
  "_id": "ObjectId",
  "case_id": "UUID",
  "artifact_type": "memory_dump|browser_history|cookies",
  "filename": "string",
  "file_path": "string",
  "extracted_data": {
    "onion_sites": ["string"],
    "downloaded_files": [{}],
    "session_data": {}
  },
  "timestamp": "ISODate"
}
```

#### tls_fingerprints
```json
{
  "_id": "ObjectId",
  "capture_id": "UUID",
  "ja3_hash": "string",
  "ja3s_hash": "string",
  "is_tor": boolean,
  "certificate_info": {},
  "timestamp": "ISODate"
}
```

## Data Retention

- **Audit logs**: 90 days (configurable via DATA_RETENTION_DAYS)
- **Network flows**: 30 days (TimescaleDB retention policy)
- **PCAP files**: Based on case status (active cases: unlimited, closed: 1 year)

## Backup Strategy

### PostgreSQL
```bash
# Backup
pg_dump -U tor_admin tor_analysis > backup.sql

# Restore
psql -U tor_admin tor_analysis < backup.sql
```

### MongoDB
```bash
# Backup
mongodump --uri="mongodb://tor_admin:password@localhost:27017/tor_forensics"

# Restore
mongorestore --uri="mongodb://tor_admin:password@localhost:27017/tor_forensics" dump/
```

## Performance Optimization

### Indexes
- B-tree indexes on foreign keys and frequently queried columns
- GIN indexes on JSONB columns
- TimescaleDB automatic chunk indexing

### Partitioning
- `correlation_events` partitioned by time (1-day chunks)
- `network_flows` partitioned by time (1-day chunks)

### Maintenance
```sql
-- Vacuum and analyze
VACUUM ANALYZE;

-- Reindex
REINDEX DATABASE tor_analysis;
```
