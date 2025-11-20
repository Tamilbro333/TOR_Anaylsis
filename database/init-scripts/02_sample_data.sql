-- Sample Data for Testing

-- Insert sample TOR relays
INSERT INTO tor_relays (fingerprint, nickname, ip_address, or_port, relay_type, country, bandwidth_kb)
VALUES 
    ('A1B2C3D4E5F6G7H8I9J0K1L2M3N4O5P6Q7R8S9T0', 'GuardNode1', '10.0.1.1', 9001, 'guard', 'US', 10000),
    ('B2C3D4E5F6G7H8I9J0K1L2M3N4O5P6Q7R8S9T0U1', 'MiddleNode1', '10.0.2.1', 9001, 'middle', 'DE', 5000),
    ('C3D4E5F6G7H8I9J0K1L2M3N4O5P6Q7R8S9T0U1V2', 'ExitNode1', '10.0.3.1', 9001, 'exit', 'NL', 8000),
    ('D4E5F6G7H8I9J0K1L2M3N4O5P6Q7R8S9T0U1V2W3', 'GuardNode2', '10.0.1.2', 9001, 'guard', 'UK', 12000),
    ('E5F6G7H8I9J0K1L2M3N4O5P6Q7R8S9T0U1V2W3X4', 'MiddleNode2', '10.0.2.2', 9001, 'middle', 'FR', 6000),
    ('F6G7H8I9J0K1L2M3N4O5P6Q7R8S9T0U1V2W3X4Y5', 'ExitNode2', '10.0.3.2', 9001, 'exit', 'SE', 9000);

-- Insert sample investigation case
INSERT INTO cases (case_number, title, description, status, priority, created_by)
VALUES (
    'CASE-2024-001',
    'Suspicious TOR Activity Investigation',
    'Investigation of darknet marketplace access from compromised network',
    'in_progress',
    'high',
    (SELECT user_id FROM users WHERE username = 'admin')
);

-- Insert sample suspect IPs
INSERT INTO case_suspect_ips (case_id, ip_address, notes)
SELECT 
    case_id,
    '192.168.1.100'::inet,
    'Primary suspect - multiple TOR connections'
FROM cases WHERE case_number = 'CASE-2024-001';
