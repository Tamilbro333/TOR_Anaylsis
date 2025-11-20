# API Documentation

## TOR Network Analysis Dashboard API v1.0

Base URL: `http://localhost:8000/api/v1`

### Authentication

All endpoints (except `/auth/login`) require JWT authentication.

**Headers:**
```
Authorization: Bearer <access_token>
```

### Endpoints

#### Authentication

##### POST /auth/login
Login and obtain access token.

**Request:**
```json
{
  "username": "admin",
  "password": "admin"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

##### GET /auth/me
Get current user information.

**Response:**
```json
{
  "username": "admin",
  "email": "admin@example.com",
  "role": "admin",
  "is_active": true
}
```

#### Packet Capture

##### POST /capture/start
Start live packet capture.

**Request:**
```json
{
  "interface": "eth0",
  "filter_expression": "tcp port 9001 or tcp port 9030",
  "duration": 300
}
```

**Response:**
```json
{
  "capture_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "started",
  "message": "Packet capture started successfully"
}
```

##### POST /capture/stop/{capture_id}
Stop active packet capture.

**Response:**
```json
{
  "capture_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "stopped",
  "packets_captured": 15432,
  "file_path": "/data/pcaps/capture_2024.pcap"
}
```

##### POST /capture/upload
Upload PCAP file for analysis.

**Request:** (multipart/form-data)
- `file`: PCAP file (.pcap or .pcapng)

**Response:**
```json
{
  "filename": "traffic.pcap",
  "file_path": "/data/pcaps/traffic.pcap",
  "size_bytes": 5242880,
  "message": "File uploaded successfully"
}
```

#### Traffic Analysis

##### POST /analysis/analyze
Analyze PCAP file for TOR traffic.

**Request:**
```json
{
  "file_path": "/data/pcaps/traffic.pcap",
  "use_ml_classification": true
}
```

**Response:**
```json
{
  "analysis_id": "660e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "results": {
    "tor_packets": 8742,
    "non_tor_packets": 6690,
    "classification_accuracy": 0.923
  },
  "statistics": {
    "total_packets": 15432,
    "unique_ips": 47,
    "duration_seconds": 300.5
  }
}
```

##### GET /analysis/results/{analysis_id}
Get analysis results.

#### Correlation Engine

##### POST /correlations/detect
Run correlation detection.

**Request:**
```json
{
  "analysis_id": "660e8400-e29b-41d4-a716-446655440000",
  "confidence_threshold": 0.8,
  "time_window_ms": 100
}
```

**Response:**
```json
{
  "correlation_id": "770e8400-e29b-41d4-a716-446655440000",
  "analysis_id": "660e8400-e29b-41d4-a716-446655440000",
  "correlations": [
    {
      "entry_node": "10.0.1.1",
      "exit_node": "10.0.3.1",
      "confidence": 0.95,
      "timestamp": "2024-11-20T10:30:00Z",
      "packet_correlation_count": 87
    }
  ],
  "total_matches": 12,
  "high_confidence_count": 8
}
```

##### GET /correlations/circuits/{correlation_id}
Get reconstructed circuit paths.

#### TOR Relays

##### GET /relays/list
List TOR relays.

**Query Parameters:**
- `relay_type`: filter by type (guard, middle, exit)
- `country`: filter by country code
- `limit`: max results (default: 100)

**Response:**
```json
{
  "relays": [
    {
      "fingerprint": "A1B2C3D4...",
      "nickname": "GuardNode1",
      "ip_address": "10.0.1.1",
      "relay_type": "guard",
      "country": "US",
      "bandwidth_kb": 10000
    }
  ],
  "total": 50
}
```

##### POST /relays/update
Update relay directory from TOR metrics API.

#### Investigation Cases

##### POST /cases
Create new investigation case.

**Request:**
```json
{
  "title": "Darknet Investigation",
  "description": "Investigation of suspicious activity",
  "suspect_ips": ["192.168.1.100", "192.168.1.101"],
  "priority": "high"
}
```

##### GET /cases
List all cases.

##### GET /cases/{case_id}
Get case details.

#### Reports

##### POST /reports/generate
Generate investigation report.

**Request:**
```json
{
  "case_id": "880e8400-e29b-41d4-a716-446655440000",
  "format": "pdf",
  "include_pcaps": false,
  "include_ml_predictions": true
}
```

**Response:**
```json
{
  "report_id": "990e8400-e29b-41d4-a716-446655440000",
  "case_id": "880e8400-e29b-41d4-a716-446655440000",
  "format": "pdf",
  "status": "generated",
  "file_path": "/reports/case_880e8400.pdf"
}
```

### Error Responses

All endpoints return consistent error responses:

```json
{
  "detail": "Error message description"
}
```

**Status Codes:**
- 200: Success
- 201: Created
- 400: Bad Request
- 401: Unauthorized
- 403: Forbidden
- 404: Not Found
- 500: Internal Server Error

### Rate Limiting

- API endpoints: 10 requests/second
- Upload endpoints: 2 requests/second

### WebSocket

Connect to `ws://localhost:8000/ws` for real-time updates.

**Events:**
- `correlation_detected` - New high-confidence correlation
- `capture_update` - Packet capture status change
- `analysis_complete` - Analysis finished
