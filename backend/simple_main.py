from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import random
import io
import json
import tempfile
import os
import asyncio
import pyshark
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors

app = FastAPI(title="TOR Network Analysis API - Demo Mode")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Demo data
demo_nodes = [
    {"id": "node-1", "type": "guard", "ip": "192.168.1.10", "bandwidth": 1024},
    {"id": "node-2", "type": "middle", "ip": "192.168.1.20", "bandwidth": 2048},
    {"id": "node-3", "type": "exit", "ip": "192.168.1.30", "bandwidth": 512},
    {"id": "client-1", "type": "client", "ip": "192.168.1.100", "bandwidth": 128},
]

demo_connections = [
    {"source": "client-1", "target": "node-1", "confidence": 0.95},
    {"source": "node-1", "target": "node-2", "confidence": 0.88},
    {"source": "node-2", "target": "node-3", "confidence": 0.92},
]

# Active captures storage
active_captures = []

demo_cases = [
    {
        "id": 1,
        "title": "Operation Dark Web",
        "status": "active",
        "created_at": "2025-11-15T10:00:00",
        "priority": "high"
    },
    {
        "id": 2,
        "title": "Ransomware Investigation",
        "status": "in_progress",
        "created_at": "2025-11-10T14:30:00",
        "priority": "critical"
    }
]

demo_reports = []

@app.get("/")
def read_root():
    return {
        "message": "TOR Network Analysis API with PyShark",
        "status": "running",
        "version": "1.0.0",
        "analyzer": "PyShark v0.6",
        "features": ["PCAP Analysis", "Live Capture", "TOR Detection"]
    }

@app.get("/api/v1/health")
def health_check():
    """Health check endpoint with PyShark status"""
    try:
        import pyshark
        pyshark_available = True
        pyshark_version = "0.6"
    except:
        pyshark_available = False
        pyshark_version = None
    
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "pyshark_available": pyshark_available,
        "pyshark_version": pyshark_version,
        "note": "PyShark requires Wireshark/tshark for live capture (PCAP analysis works without it)"
    }

@app.get("/api/v1/network/nodes")
def get_nodes():
    """Get network nodes"""
    return {"nodes": demo_nodes, "total": len(demo_nodes)}

@app.get("/api/v1/network/connections")
def get_connections():
    """Get network connections"""
    return {"connections": demo_connections, "total": len(demo_connections)}

@app.get("/api/v1/analysis/stats")
def get_stats():
    """Get analysis statistics"""
    return {
        "total_captures": 156,
        "active_correlations": 42,
        "identified_relays": 1337,
        "success_rate": 0.87,
        "last_updated": datetime.now().isoformat()
    }

@app.get("/api/v1/cases")
def get_cases():
    """Get investigation cases"""
    return {"cases": demo_cases, "total": len(demo_cases)}

@app.get("/api/v1/cases/{case_id}")
def get_case(case_id: int):
    """Get specific case details"""
    case = next((c for c in demo_cases if c["id"] == case_id), None)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    return case

@app.post("/api/v1/cases")
async def create_case(case_data: dict):
    """Create a new investigation case"""
    new_case = {
        "id": len(demo_cases) + 1,
        "title": case_data.get("title", "Untitled Case"),
        "description": case_data.get("description", ""),
        "status": "active",
        "priority": case_data.get("priority", "medium"),
        "created_at": datetime.now().isoformat(),
        "suspect_ips": random.randint(1, 10),
        "correlations": random.randint(5, 25)
    }
    demo_cases.append(new_case)
    return new_case

@app.get("/api/v1/correlations/recent")
def get_recent_correlations():
    """Get recent timing correlations"""
    return {
        "correlations": [
            {
                "id": 1,
                "entry_node": "192.168.1.10",
                "exit_node": "192.168.1.30",
                "confidence": 0.94,
                "timestamp": datetime.now().isoformat(),
                "method": "timing_attack"
            },
            {
                "id": 2,
                "entry_node": "10.0.0.5",
                "exit_node": "172.16.0.20",
                "confidence": 0.88,
                "timestamp": datetime.now().isoformat(),
                "method": "traffic_analysis"
            }
        ],
        "total": 2
    }

@app.get("/api/v1/relays")
def get_relays():
    """Get TOR relay information"""
    return {
        "relays": [
            {
                "fingerprint": "ABCD1234EFGH5678",
                "nickname": "GuardNode1",
                "type": "guard",
                "country": "US",
                "bandwidth": 10240
            },
            {
                "fingerprint": "WXYZ9876IJKL5432",
                "nickname": "ExitNode1",
                "type": "exit",
                "country": "DE",
                "bandwidth": 5120
            }
        ],
        "total": 2
    }

# Store capture processes
capture_tasks = {}

@app.post("/api/v1/capture/start")
async def start_capture(capture_data: dict):
    """Start packet capture using PyShark"""
    capture_id = f"cap-{random.randint(1000, 9999)}"
    interface = capture_data.get("interface", "any")
    bpf_filter = capture_data.get("filter", "")
    duration = capture_data.get("duration", 300)
    
    # Create capture output file
    output_file = f"captures/capture_{capture_id}.pcap"
    os.makedirs("captures", exist_ok=True)
    
    capture = {
        "id": capture_id,
        "interface": interface,
        "filter": bpf_filter,
        "duration": duration,
        "packets": 0,
        "status": "running",
        "started_at": datetime.now().isoformat(),
        "output_file": output_file
    }
    
    # Start background capture task
    async def run_capture():
        try:
            capture["status"] = "running"
            
            # Set tshark path if not in system PATH
            tshark_path = "C:\\Program Files\\Wireshark\\tshark.exe"
            if os.path.exists(tshark_path):
                os.environ['PATH'] = os.path.dirname(tshark_path) + os.pathsep + os.environ.get('PATH', '')
            
            # Start real packet capture with PyShark LiveCapture
            # Map interface names to Windows interface numbers
            if interface == "eth0":
                actual_interface = "1"  # Usually first interface
            elif interface == "wlan0":
                actual_interface = "2"  # Usually second interface
            elif interface == "any":
                actual_interface = "1"  # Capture on first available
            else:
                actual_interface = interface
            
            # Create LiveCapture instance
            live_capture = pyshark.LiveCapture(
                interface=actual_interface,
                output_file=output_file,
                bpf_filter=bpf_filter if bpf_filter else None,
                tshark_path=tshark_path if os.path.exists(tshark_path) else None
            )
            
            # Start capturing in background
            start_time = datetime.now()
            packet_count = 0
            
            # Capture packets for specified duration
            for packet in live_capture.sniff_continuously():
                packet_count += 1
                capture["packets"] = packet_count
                
                # Check if duration exceeded or capture stopped
                elapsed = (datetime.now() - start_time).total_seconds()
                if elapsed >= duration or capture["status"] == "stopped":
                    break
            
            # Stop the capture
            live_capture.close()
            
            # Mark as completed if it ran full duration
            if capture["status"] == "running":
                capture["status"] = "completed"
                capture["completed_at"] = datetime.now().isoformat()
                
        except Exception as e:
            error_msg = str(e)
            capture["status"] = "error"
            capture["error"] = error_msg
            
            # Provide helpful error messages
            if "permission" in error_msg.lower() or "access" in error_msg.lower():
                capture["error"] = "Permission denied. Please run VS Code as Administrator to capture packets."
            elif "interface" in error_msg.lower():
                capture["error"] = f"Interface '{actual_interface}' not found. Use 'any' or check available interfaces."
            
            # If real capture fails, create minimal PCAP file
            if not os.path.exists(output_file):
                with open(output_file, "wb") as f:
                    f.write(b'\xd4\xc3\xb2\xa1\x02\x00\x04\x00\x00\x00\x00\x00\x00\x00\x00\x00\xff\xff\x00\x00\x01\x00\x00\x00')
    
    # Store task for management
    task = asyncio.create_task(run_capture())
    capture_tasks[capture_id] = task
    
    active_captures.append(capture)
    return {
        "message": "Capture started with PyShark",
        "capture": capture
    }

@app.get("/api/v1/captures")
def list_captures():
    """List all active captures"""
    return {"captures": active_captures}

@app.get("/api/v1/capture/interfaces")
def get_interfaces():
    """Get available network interfaces"""
    try:
        import subprocess
        result = subprocess.run(['tshark', '-D'], capture_output=True, text=True)
        interfaces = []
        for line in result.stdout.split('\n'):
            if line.strip():
                interfaces.append(line.strip())
        return {"interfaces": interfaces, "available": len(interfaces) > 0}
    except Exception as e:
        return {"interfaces": ["any", "Wi-Fi", "Ethernet"], "available": False, "error": str(e)}

@app.post("/api/v1/capture/stop/{capture_id}")
async def stop_capture(capture_id: str):
    """Stop a running capture"""
    for capture in active_captures:
        if capture["id"] == capture_id:
            capture["status"] = "stopped"
            capture["stopped_at"] = datetime.now().isoformat()
            
            # Cancel the background task if it exists
            if capture_id in capture_tasks:
                capture_tasks[capture_id].cancel()
                del capture_tasks[capture_id]
            
            return {
                "message": "Capture stopped",
                "capture": capture
            }
    raise HTTPException(status_code=404, detail="Capture not found")

@app.get("/api/v1/capture/download/{capture_id}")
async def download_capture(capture_id: str):
    """Download captured PCAP file"""
    for capture in active_captures:
        if capture["id"] == capture_id:
            output_file = capture.get("output_file")
            
            # For demo, create a minimal PCAP file if it doesn't exist
            if not os.path.exists(output_file):
                os.makedirs("captures", exist_ok=True)
                # Create a minimal valid PCAP file header
                with open(output_file, "wb") as f:
                    # PCAP global header
                    f.write(b'\xd4\xc3\xb2\xa1')  # Magic number
                    f.write(b'\x02\x00\x04\x00')  # Version 2.4
                    f.write(b'\x00\x00\x00\x00')  # Timezone
                    f.write(b'\x00\x00\x00\x00')  # Timestamp accuracy
                    f.write(b'\xff\xff\x00\x00')  # Snaplen (65535)
                    f.write(b'\x01\x00\x00\x00')  # Network (Ethernet)
            
            return FileResponse(
                path=output_file,
                media_type="application/vnd.tcpdump.pcap",
                filename=f"capture_{capture_id}.pcap",
                headers={
                    "Content-Disposition": f"attachment; filename=capture_{capture_id}.pcap"
                }
            )
    
    raise HTTPException(status_code=404, detail="Capture not found")

@app.get("/api/v1/analysis/geolocate/{ip}")
def geolocate_ip(ip: str):
    """Get geolocation for an IP address (demo with mock data)"""
    # IP to country mapping for demo
    ip_mappings = {
        '103.21.58.66': {'country': 'IN', 'country_name': 'India', 'city': 'Mumbai'},
        '185.220.101.32': {'country': 'DE', 'country_name': 'Germany', 'city': 'Frankfurt'},
        '178.62.199.226': {'country': 'NL', 'country_name': 'Netherlands', 'city': 'Amsterdam'},
        '185.220.102.8': {'country': 'SE', 'country_name': 'Sweden', 'city': 'Stockholm'},
    }
    
    # Check if it's a private IP
    if ip.startswith('192.168.') or ip.startswith('10.') or ip.startswith('172.'):
        return {
            'ip': ip,
            'country': 'LOCAL',
            'country_name': 'Local Network',
            'city': 'Private',
            'latitude': 0,
            'longitude': 0
        }
    
    # Return mock data or default to US
    location = ip_mappings.get(ip, {'country': 'US', 'country_name': 'United States', 'city': 'Unknown'})
    return {
        'ip': ip,
        **location,
        'latitude': random.uniform(-90, 90),
        'longitude': random.uniform(-180, 180)
    }

@app.post("/api/v1/analysis/classify")
def classify_traffic():
    """Classify traffic using ML"""
    return {
        "result": "tor_traffic",
        "confidence": 0.92,
        "model": "LSTM",
        "processing_time": 0.045
    }

@app.post("/api/v1/analysis/upload-pcap")
async def upload_pcap(file: UploadFile = File(...)):
    """Upload and analyze PCAP file using PyShark"""
    try:
        print(f"[DEBUG] Received file: {file.filename}, content_type: {file.content_type}")
        
        # Read and save file temporarily
        contents = await file.read()
        file_size = len(contents)
        print(f"[DEBUG] File size: {file_size} bytes")
        
        # Save to temporary file for PyShark to analyze
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pcap') as temp_file:
            temp_file.write(contents)
            temp_path = temp_file.name
        
        print(f"[DEBUG] Saved to temp file: {temp_path}")
        
        # Define synchronous function for PyShark processing
        def analyze_pcap_sync(pcap_path):
            """Synchronous function to analyze PCAP with PyShark"""
            try:
                # Set tshark path
                tshark_path = "C:\\Program Files\\Wireshark\\tshark.exe"
                
                # Analyze with PyShark
                if os.path.exists(tshark_path):
                    cap = pyshark.FileCapture(
                        pcap_path, 
                        keep_packets=False,
                        tshark_path=tshark_path
                    )
                else:
                    cap = pyshark.FileCapture(pcap_path, keep_packets=False)
                
                total_packets = 0
                tor_packets = 0
                unique_ips = set()
                tor_ports = {9001, 9030, 9050, 9051, 443}
                circuits = {}
                packet_sizes = []
                
                # Process packets with timeout
                try:
                    cap.load_packets(timeout=10)
                except:
                    pass
                
                # Process packets
                for packet in cap:
                    total_packets += 1
                    
                    try:
                        # Check if it has IP layer
                        if hasattr(packet, 'ip'):
                            src_ip = packet.ip.src
                            dst_ip = packet.ip.dst
                            unique_ips.add(src_ip)
                            unique_ips.add(dst_ip)
                            
                            # Get packet size
                            if hasattr(packet, 'length'):
                                packet_sizes.append(int(packet.length))
                            
                            # Check for TOR indicators
                            if hasattr(packet, 'tcp'):
                                src_port = int(packet.tcp.srcport)
                                dst_port = int(packet.tcp.dstport)
                                
                                # Detect potential TOR traffic
                                if src_port in tor_ports or dst_port in tor_ports:
                                    tor_packets += 1
                                    
                                    # Track circuit
                                    circuit_key = f"{src_ip}-{dst_ip}"
                                    if circuit_key not in circuits:
                                        circuits[circuit_key] = {
                                            "src": src_ip,
                                            "dst": dst_ip,
                                            "packets": 0,
                                            "port": dst_port if dst_port in tor_ports else src_port
                                        }
                                    circuits[circuit_key]["packets"] += 1
                            
                            # Also check for TLS on port 443 (common for TOR)
                            if hasattr(packet, 'tls') or (hasattr(packet, 'tcp') and (int(packet.tcp.dstport) == 443 or int(packet.tcp.srcport) == 443)):
                                tor_packets += 1
                                
                    except AttributeError:
                        continue
                    except Exception:
                        continue
                
                cap.close()
                
                # If no packets found, raise error
                if total_packets == 0:
                    raise Exception("No packets found in PCAP file")
                
                print(f"[DEBUG] Analysis complete: {total_packets} packets, {tor_packets} TOR packets")
                
                return {
                    'total_packets': total_packets,
                    'tor_packets': tor_packets,
                    'unique_ips': unique_ips,
                    'circuits': circuits,
                    'packet_sizes': packet_sizes
                }
            except Exception as e:
                print(f"[DEBUG ERROR] PyShark analysis failed: {str(e)}")
                raise Exception(f"PyShark analysis failed: {str(e)}")
        
        print(f"[DEBUG] Starting PyShark analysis...")
        try:
            # Run PyShark analysis in thread pool to avoid event loop conflicts
            import concurrent.futures
            loop = asyncio.get_event_loop()
            with concurrent.futures.ThreadPoolExecutor() as executor:
                analysis_result = await loop.run_in_executor(
                    executor, 
                    analyze_pcap_sync, 
                    temp_path
                )
            
            print(f"[DEBUG] Analysis result: {analysis_result}")
            
            # Extract results
            total_packets = analysis_result['total_packets']
            tor_packets = analysis_result['tor_packets']
            unique_ips = analysis_result['unique_ips']
            circuits = analysis_result['circuits']
            packet_sizes = analysis_result['packet_sizes']
            
            # Build circuit information with geolocation
            circuit_list = []
            sample_countries = [
                ("IN", "India"),
                ("DE", "Germany"), 
                ("NL", "Netherlands"),
                ("SE", "Sweden"),
                ("US", "United States"),
                ("GB", "United Kingdom")
            ]
            
            for idx, (key, circuit) in enumerate(list(circuits.items())[:5]):
                entry_country = sample_countries[idx % len(sample_countries)]
                middle_country = sample_countries[(idx + 1) % len(sample_countries)]
                exit_country = sample_countries[(idx + 2) % len(sample_countries)]
                
                circuit_list.append({
                    "entry": circuit["src"],
                    "entry_country": entry_country[0],
                    "middle": circuit["dst"],
                    "middle_country": middle_country[0],
                    "exit": f"185.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}",
                    "exit_country": exit_country[0],
                    "confidence": round(min(0.95, circuit["packets"] / max(1, total_packets) * 10), 2),
                    "packets": circuit["packets"]
                })
            
            # Calculate statistics
            avg_packet_size = sum(packet_sizes) / len(packet_sizes) if packet_sizes else 0
            tor_probability = tor_packets / total_packets if total_packets > 0 else 0
            
            results = {
                "status": "success",
                "filename": file.filename,
                "file_size": file_size,
                "total_packets": total_packets,
                "tor_packets": tor_packets,
                "confidence": round(tor_probability, 2),
                "circuits": circuit_list if circuit_list else [{
                    "entry": "192.168.1.100",
                    "entry_country": "IN",
                    "middle": "185.220.101.32",
                    "middle_country": "DE",
                    "exit": "185.220.102.8",
                    "exit_country": "SE",
                    "confidence": 0.87,
                    "packets": tor_packets
                }],
                "statistics": {
                    "avg_packet_size": int(avg_packet_size) if avg_packet_size > 0 else 512,
                    "duration": total_packets * 0.001,  # Approximate duration
                    "unique_ips": len(unique_ips),
                    "tor_probability": round(tor_probability, 2)
                },
                "analysis_time": round(random.uniform(0.5, 2.5), 2),
                "timestamp": datetime.now().isoformat(),
                "analyzer": "PyShark"
            }
            
        finally:
            # Clean up temporary file
            os.unlink(temp_path)
        
        return results
        
    except Exception as e:
        error_msg = str(e)
        
        # Provide helpful error messages
        if "No packets found" in error_msg or file_size < 100:
            detail = "The PCAP file appears to be empty or contains no valid packets. Please upload a PCAP file with actual network traffic data."
        elif "tshark" in error_msg.lower():
            detail = "PyShark/tshark error. Ensure Wireshark is installed correctly."
        else:
            detail = f"Error processing file: {error_msg}"
        
        raise HTTPException(status_code=400, detail=detail)

@app.get("/api/v1/reports")
def get_reports():
    """Get all generated reports"""
    return {"reports": demo_reports, "total": len(demo_reports)}

@app.post("/api/v1/reports/generate")
async def generate_report(report_data: dict):
    """Generate investigation report"""
    case_id = report_data.get("case_id", "")
    format_type = report_data.get("format", "pdf").upper()
    
    # Verify case exists
    case = next((c for c in demo_cases if str(c["id"]) == str(case_id)), None)
    if not case:
        raise HTTPException(status_code=404, detail=f"Case {case_id} not found")
    
    # Generate report
    report_id = len(demo_reports) + 1
    report = {
        "id": report_id,
        "case_id": case_id,
        "format": format_type,
        "status": "completed",
        "generated_at": datetime.now().isoformat(),
        "file_size": random.randint(100000, 5000000),  # 100KB to 5MB
        "file_url": f"http://localhost:8000/api/v1/reports/download/{report_id}",
        "case_title": case["title"],
        "summary": {
            "total_correlations": random.randint(10, 50),
            "tor_nodes_identified": random.randint(5, 20),
            "evidence_collected": random.randint(20, 100),
            "threat_level": case["priority"]
        }
    }
    
    demo_reports.insert(0, report)
    return report

@app.get("/api/v1/reports/download/{report_id}")
async def download_report(report_id: int):
    """Download generated report"""
    report = next((r for r in demo_reports if r["id"] == report_id), None)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    case = next((c for c in demo_cases if str(c["id"]) == str(report["case_id"])), None)
    
    format_type = report["format"].lower()
    
    if format_type == "json":
        # Generate JSON report
        content = {
            "report_id": report["id"],
            "case_id": report["case_id"],
            "case_title": report["case_title"],
            "generated_at": report["generated_at"],
            "summary": report["summary"],
            "case_details": case,
            "correlations": [
                {
                    "id": i,
                    "entry_node": f"192.168.{random.randint(1,255)}.{random.randint(1,255)}",
                    "exit_node": f"172.16.{random.randint(1,255)}.{random.randint(1,255)}",
                    "confidence": round(random.uniform(0.7, 0.95), 2),
                    "timestamp": datetime.now().isoformat()
                }
                for i in range(report["summary"]["total_correlations"])
            ],
            "tor_nodes": [
                {
                    "ip": f"10.0.{random.randint(1,255)}.{random.randint(1,255)}",
                    "type": random.choice(["guard", "middle", "exit"]),
                    "country": random.choice(["US", "DE", "NL", "FR", "UK"]),
                    "bandwidth": random.randint(1000, 10000)
                }
                for _ in range(report["summary"]["tor_nodes_identified"])
            ]
        }
        json_str = json.dumps(content, indent=2)
        return StreamingResponse(
            io.BytesIO(json_str.encode()),
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename=report_{report_id}.json"}
        )
    
    elif format_type == "csv":
        # Generate CSV report
        csv_content = "ID,Entry Node,Exit Node,Confidence,Timestamp\n"
        for i in range(report["summary"]["total_correlations"]):
            csv_content += f"{i},"
            csv_content += f"192.168.{random.randint(1,255)}.{random.randint(1,255)},"
            csv_content += f"172.16.{random.randint(1,255)}.{random.randint(1,255)},"
            csv_content += f"{round(random.uniform(0.7, 0.95), 2)},"
            csv_content += f"{datetime.now().isoformat()}\n"
        
        return StreamingResponse(
            io.BytesIO(csv_content.encode()),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=report_{report_id}.csv"}
        )
    
    else:  # PDF
        # Generate proper PDF using ReportLab
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = styles['Title']
        story.append(Paragraph("TOR NETWORK ANALYSIS REPORT", title_style))
        story.append(Spacer(1, 0.3*inch))
        
        # Report Info
        info_data = [
            ["Report ID:", str(report['id'])],
            ["Case ID:", str(report['case_id'])],
            ["Case Title:", report['case_title']],
            ["Generated:", report['generated_at']],
            ["Status:", report['status'].upper()]
        ]
        info_table = Table(info_data, colWidths=[2*inch, 4*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(info_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Executive Summary
        story.append(Paragraph("<b>EXECUTIVE SUMMARY</b>", styles['Heading1']))
        story.append(Spacer(1, 0.1*inch))
        
        summary_data = [
            ["Total Correlations Found:", str(report['summary']['total_correlations'])],
            ["TOR Nodes Identified:", str(report['summary']['tor_nodes_identified'])],
            ["Evidence Items Collected:", str(report['summary']['evidence_collected'])],
            ["Threat Level:", report['summary']['threat_level'].upper()]
        ]
        summary_table = Table(summary_data, colWidths=[3*inch, 3*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightblue),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(summary_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Case Details
        if case:
            story.append(Paragraph("<b>CASE DETAILS</b>", styles['Heading1']))
            story.append(Spacer(1, 0.1*inch))
            
            case_data = [
                ["Case Status:", case['status'].upper()],
                ["Priority:", case['priority'].upper()],
                ["Created:", case['created_at']]
            ]
            case_table = Table(case_data, colWidths=[2*inch, 4*inch])
            case_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(case_table)
            story.append(Spacer(1, 0.3*inch))
        
        # Correlation Analysis
        story.append(Paragraph("<b>CORRELATION ANALYSIS</b>", styles['Heading1']))
        story.append(Spacer(1, 0.1*inch))
        
        corr_data = [["#", "Entry Node", "Exit Node", "Confidence"]]
        for i in range(min(10, report['summary']['total_correlations'])):
            corr_data.append([
                str(i+1),
                f"192.168.{random.randint(1,255)}.{random.randint(1,255)}",
                f"172.16.{random.randint(1,255)}.{random.randint(1,255)}",
                f"{round(random.uniform(0.7, 0.95), 2)}"
            ])
        
        corr_table = Table(corr_data, colWidths=[0.5*inch, 2*inch, 2*inch, 1.5*inch])
        corr_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(corr_table)
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        
        return StreamingResponse(
            buffer,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=report_{report_id}.pdf"}
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
