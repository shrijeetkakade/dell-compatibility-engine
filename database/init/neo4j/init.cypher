// ═══════════════════════════════════════════════════════════
// Dell Compatibility Engine — Neo4j Schema Initialization
// ═══════════════════════════════════════════════════════════

// ─── Constraints ─────────────────────────────────────────
CREATE CONSTRAINT device_name_unique IF NOT EXISTS FOR (d:Device) REQUIRE d.name IS UNIQUE;
CREATE CONSTRAINT bios_uid_unique IF NOT EXISTS FOR (b:BIOS) REQUIRE b.uid IS UNIQUE;
CREATE CONSTRAINT firmware_uid_unique IF NOT EXISTS FOR (f:Firmware) REQUIRE f.uid IS UNIQUE;
CREATE CONSTRAINT driver_uid_unique IF NOT EXISTS FOR (d:Driver) REQUIRE d.uid IS UNIQUE;
CREATE CONSTRAINT os_uid_unique IF NOT EXISTS FOR (o:OS) REQUIRE o.uid IS UNIQUE;
CREATE CONSTRAINT patch_uid_unique IF NOT EXISTS FOR (p:Patch) REQUIRE p.uid IS UNIQUE;
CREATE CONSTRAINT application_uid_unique IF NOT EXISTS FOR (a:Application) REQUIRE a.uid IS UNIQUE;
CREATE CONSTRAINT document_uid_unique IF NOT EXISTS FOR (d:Document) REQUIRE d.uid IS UNIQUE;

// ─── Indexes ─────────────────────────────────────────────
CREATE INDEX device_model_idx IF NOT EXISTS FOR (d:Device) ON (d.model);
CREATE INDEX device_family_idx IF NOT EXISTS FOR (d:Device) ON (d.family);
CREATE INDEX bios_version_idx IF NOT EXISTS FOR (b:BIOS) ON (b.version);
CREATE INDEX firmware_version_idx IF NOT EXISTS FOR (f:Firmware) ON (f.version);
CREATE INDEX driver_version_idx IF NOT EXISTS FOR (d:Driver) ON (d.version);
CREATE INDEX driver_name_idx IF NOT EXISTS FOR (d:Driver) ON (d.name);
CREATE INDEX os_version_idx IF NOT EXISTS FOR (o:OS) ON (o.version);
CREATE INDEX os_name_idx IF NOT EXISTS FOR (o:OS) ON (o.name);
CREATE INDEX patch_kb_idx IF NOT EXISTS FOR (p:Patch) ON (p.kb_article);
CREATE INDEX application_name_idx IF NOT EXISTS FOR (a:Application) ON (a.name);

// ─── Full Text Search ────────────────────────────────────
CREATE FULLTEXT INDEX device_search IF NOT EXISTS FOR (d:Device) ON EACH [d.name, d.model, d.family, d.description];
CREATE FULLTEXT INDEX component_search IF NOT EXISTS FOR (n:BIOS|Firmware|Driver|OS|Patch|Application) ON EACH [n.name, n.version, n.description];

// ─── Seed Data — Devices ─────────────────────────────────
CREATE (d1:Device {uid: 'DEV-001', name: 'Latitude 7440', model: 'Latitude 7440', family: 'Latitude', manufacturer: 'Dell', form_factor: 'Laptop', generation: '13th Gen', release_year: 2023, status: 'active'})
CREATE (d2:Device {uid: 'DEV-002', name: 'Latitude 5540', model: 'Latitude 5540', family: 'Latitude', manufacturer: 'Dell', form_factor: 'Laptop', generation: '13th Gen', release_year: 2023, status: 'active'})
CREATE (d3:Device {uid: 'DEV-003', name: 'OptiPlex 7010', model: 'OptiPlex 7010', family: 'OptiPlex', manufacturer: 'Dell', form_factor: 'Desktop', generation: '13th Gen', release_year: 2023, status: 'active'})
CREATE (d4:Device {uid: 'DEV-004', name: 'Precision 5680', model: 'Precision 5680', family: 'Precision', manufacturer: 'Dell', form_factor: 'Workstation', generation: '13th Gen', release_year: 2023, status: 'active'})
CREATE (d5:Device {uid: 'DEV-005', name: 'PowerEdge R760', model: 'PowerEdge R760', family: 'PowerEdge', manufacturer: 'Dell', form_factor: 'Server', generation: '4th Gen Xeon', release_year: 2023, status: 'active'})
CREATE (d6:Device {uid: 'DEV-006', name: 'Latitude 9440', model: 'Latitude 9440', family: 'Latitude', manufacturer: 'Dell', form_factor: 'Laptop', generation: '13th Gen', release_year: 2023, status: 'active'})
CREATE (d7:Device {uid: 'DEV-007', name: 'OptiPlex 5000', model: 'OptiPlex 5000', family: 'OptiPlex', manufacturer: 'Dell', form_factor: 'Desktop', generation: '12th Gen', release_year: 2022, status: 'active'})
CREATE (d8:Device {uid: 'DEV-008', name: 'Precision 3580', model: 'Precision 3580', family: 'Precision', manufacturer: 'Dell', form_factor: 'Workstation', generation: '13th Gen', release_year: 2023, status: 'active'})
CREATE (d9:Device {uid: 'DEV-009', name: 'PowerEdge R660', model: 'PowerEdge R660', family: 'PowerEdge', manufacturer: 'Dell', form_factor: 'Server', generation: '4th Gen Xeon', release_year: 2023, status: 'active'})
CREATE (d10:Device {uid: 'DEV-010', name: 'Latitude 3540', model: 'Latitude 3540', family: 'Latitude', manufacturer: 'Dell', form_factor: 'Laptop', generation: '13th Gen', release_year: 2023, status: 'active'});

// ─── Seed Data — BIOS Versions ───────────────────────────
CREATE (b1:BIOS {uid: 'BIOS-LAT7440-118', name: 'Latitude 7440 BIOS', version: '1.18.0', vendor: 'Dell', release_date: '2024-01-15', critical: false})
CREATE (b2:BIOS {uid: 'BIOS-LAT7440-120', name: 'Latitude 7440 BIOS', version: '1.20.0', vendor: 'Dell', release_date: '2024-06-01', critical: true})
CREATE (b3:BIOS {uid: 'BIOS-LAT5540-112', name: 'Latitude 5540 BIOS', version: '1.12.0', vendor: 'Dell', release_date: '2024-02-20', critical: false})
CREATE (b4:BIOS {uid: 'BIOS-OPT7010-116', name: 'OptiPlex 7010 BIOS', version: '1.16.0', vendor: 'Dell', release_date: '2024-03-10', critical: false})
CREATE (b5:BIOS {uid: 'BIOS-PRE5680-108', name: 'Precision 5680 BIOS', version: '1.8.0', vendor: 'Dell', release_date: '2024-01-25', critical: false})
CREATE (b6:BIOS {uid: 'BIOS-PE-R760-210', name: 'PowerEdge R760 BIOS', version: '2.10.0', vendor: 'Dell', release_date: '2024-04-15', critical: true})
CREATE (b7:BIOS {uid: 'BIOS-LAT9440-106', name: 'Latitude 9440 BIOS', version: '1.6.0', vendor: 'Dell', release_date: '2024-02-28', critical: false})
CREATE (b8:BIOS {uid: 'BIOS-OPT5000-124', name: 'OptiPlex 5000 BIOS', version: '1.24.0', vendor: 'Dell', release_date: '2024-05-10', critical: false})
CREATE (b9:BIOS {uid: 'BIOS-PRE3580-110', name: 'Precision 3580 BIOS', version: '1.10.0', vendor: 'Dell', release_date: '2024-03-20', critical: false})
CREATE (b10:BIOS {uid: 'BIOS-PE-R660-208', name: 'PowerEdge R660 BIOS', version: '2.8.0', vendor: 'Dell', release_date: '2024-04-01', critical: false});

// ─── Seed Data — Operating Systems ───────────────────────
CREATE (os1:OS {uid: 'OS-WIN11-23H2', name: 'Windows 11', version: '23H2', build: '22631', vendor: 'Microsoft', release_date: '2023-10-31', end_of_support: '2025-11-11'})
CREATE (os2:OS {uid: 'OS-WIN11-24H2', name: 'Windows 11', version: '24H2', build: '26100', vendor: 'Microsoft', release_date: '2024-10-01', end_of_support: '2026-10-13'})
CREATE (os3:OS {uid: 'OS-WIN10-22H2', name: 'Windows 10', version: '22H2', build: '19045', vendor: 'Microsoft', release_date: '2022-10-18', end_of_support: '2025-10-14'})
CREATE (os4:OS {uid: 'OS-RHEL9-3', name: 'Red Hat Enterprise Linux', version: '9.3', build: '', vendor: 'Red Hat', release_date: '2023-11-07', end_of_support: '2032-05-31'})
CREATE (os5:OS {uid: 'OS-UBUNTU-2204', name: 'Ubuntu Server', version: '22.04 LTS', build: '', vendor: 'Canonical', release_date: '2022-04-21', end_of_support: '2027-04-01'})
CREATE (os6:OS {uid: 'OS-VMWARE-8U2', name: 'VMware ESXi', version: '8.0 U2', build: '', vendor: 'Broadcom', release_date: '2023-09-21', end_of_support: '2028-04-02'});

// ─── Seed Data — Firmware ────────────────────────────────
CREATE (fw1:Firmware {uid: 'FW-INTEL-ME-1650', name: 'Intel Management Engine', version: '16.50.0', vendor: 'Intel', component: 'ME', category: 'security'})
CREATE (fw2:Firmware {uid: 'FW-DELL-EC-130', name: 'Dell Embedded Controller', version: '1.30.0', vendor: 'Dell', component: 'EC', category: 'power'})
CREATE (fw3:Firmware {uid: 'FW-TPM-273', name: 'TPM Firmware', version: '2.7.3', vendor: 'Infineon', component: 'TPM', category: 'security'})
CREATE (fw4:Firmware {uid: 'FW-DELL-iDRAC-705', name: 'iDRAC Firmware', version: '7.05.00', vendor: 'Dell', component: 'iDRAC', category: 'management'})
CREATE (fw5:Firmware {uid: 'FW-DELL-PERC-5210', name: 'PERC H755 Firmware', version: '52.10.0', vendor: 'Dell', component: 'RAID', category: 'storage'});

// ─── Seed Data — Drivers ─────────────────────────────────
CREATE (dr1:Driver {uid: 'DRV-INTEL-GPU-3166', name: 'Intel Iris Xe Graphics', version: '31.0.101.6647', vendor: 'Intel', category: 'graphics', os_support: ['Windows 11 23H2', 'Windows 11 24H2']})
CREATE (dr2:Driver {uid: 'DRV-INTEL-WIFI-2316', name: 'Intel Wi-Fi 6E AX211', version: '23.16.0', vendor: 'Intel', category: 'network', os_support: ['Windows 11 23H2', 'Windows 11 24H2']})
CREATE (dr3:Driver {uid: 'DRV-REALTEK-AUDIO-6384', name: 'Realtek Audio', version: '6.0.9638.4', vendor: 'Realtek', category: 'audio', os_support: ['Windows 11 23H2', 'Windows 11 24H2', 'Windows 10 22H2']})
CREATE (dr4:Driver {uid: 'DRV-DELL-TBOLT-160', name: 'Dell Thunderbolt Controller', version: '1.60.0', vendor: 'Dell', category: 'thunderbolt', os_support: ['Windows 11 23H2', 'Windows 11 24H2']})
CREATE (dr5:Driver {uid: 'DRV-NVIDIA-A1000-551', name: 'NVIDIA RTX A1000 Laptop', version: '551.86', vendor: 'NVIDIA', category: 'graphics', os_support: ['Windows 11 23H2', 'Windows 11 24H2']})
CREATE (dr6:Driver {uid: 'DRV-BROADCOM-NIC-2282', name: 'Broadcom NetXtreme E-Series', version: '22.8.2', vendor: 'Broadcom', category: 'network', os_support: ['Windows Server 2022', 'RHEL 9.3', 'VMware ESXi 8.0']});

// ─── Seed Data — Patches ─────────────────────────────────
CREATE (p1:Patch {uid: 'PATCH-KB5034123', name: 'Windows 11 Security Update', kb_article: 'KB5034123', version: '2024-01', severity: 'critical', release_date: '2024-01-09'})
CREATE (p2:Patch {uid: 'PATCH-KB5035853', name: 'Windows 11 Cumulative Update', kb_article: 'KB5035853', version: '2024-03', severity: 'important', release_date: '2024-03-12'})
CREATE (p3:Patch {uid: 'PATCH-KB5037771', name: 'Windows 11 24H2 Update', kb_article: 'KB5037771', version: '2024-05', severity: 'critical', release_date: '2024-05-14'})
CREATE (p4:Patch {uid: 'PATCH-DSA-2024-042', name: 'Dell Security Advisory', kb_article: 'DSA-2024-042', version: '2024-02', severity: 'high', release_date: '2024-02-15'});

// ─── Seed Data — Applications ────────────────────────────
CREATE (a1:Application {uid: 'APP-DELL-CMD-4120', name: 'Dell Command | Update', version: '4.12.0', vendor: 'Dell', category: 'management'})
CREATE (a2:Application {uid: 'APP-DELL-CMD-MON-1080', name: 'Dell Command | Monitor', version: '10.8.0', vendor: 'Dell', category: 'monitoring'})
CREATE (a3:Application {uid: 'APP-CROWDSTRIKE-720', name: 'CrowdStrike Falcon Sensor', version: '7.20', vendor: 'CrowdStrike', category: 'security'})
CREATE (a4:Application {uid: 'APP-MS-OFFICE-2402', name: 'Microsoft 365 Apps', version: '2402', vendor: 'Microsoft', category: 'productivity'});

// ─── Relationships — Device → BIOS ──────────────────────
MATCH (d:Device {uid: 'DEV-001'}), (b:BIOS {uid: 'BIOS-LAT7440-120'}) CREATE (d)-[:REQUIRES {min_version: '1.18.0', recommended: '1.20.0', for_os: 'Windows 11 24H2'}]->(b);
MATCH (d:Device {uid: 'DEV-001'}), (b:BIOS {uid: 'BIOS-LAT7440-118'}) CREATE (d)-[:COMPATIBLE_WITH {validated: true}]->(b);
MATCH (d:Device {uid: 'DEV-002'}), (b:BIOS {uid: 'BIOS-LAT5540-112'}) CREATE (d)-[:REQUIRES {min_version: '1.10.0'}]->(b);
MATCH (d:Device {uid: 'DEV-003'}), (b:BIOS {uid: 'BIOS-OPT7010-116'}) CREATE (d)-[:REQUIRES {min_version: '1.14.0'}]->(b);
MATCH (d:Device {uid: 'DEV-004'}), (b:BIOS {uid: 'BIOS-PRE5680-108'}) CREATE (d)-[:REQUIRES {min_version: '1.6.0'}]->(b);
MATCH (d:Device {uid: 'DEV-005'}), (b:BIOS {uid: 'BIOS-PE-R760-210'}) CREATE (d)-[:REQUIRES {min_version: '2.8.0'}]->(b);
MATCH (d:Device {uid: 'DEV-006'}), (b:BIOS {uid: 'BIOS-LAT9440-106'}) CREATE (d)-[:REQUIRES {min_version: '1.4.0'}]->(b);
MATCH (d:Device {uid: 'DEV-007'}), (b:BIOS {uid: 'BIOS-OPT5000-124'}) CREATE (d)-[:REQUIRES {min_version: '1.20.0'}]->(b);
MATCH (d:Device {uid: 'DEV-008'}), (b:BIOS {uid: 'BIOS-PRE3580-110'}) CREATE (d)-[:REQUIRES {min_version: '1.8.0'}]->(b);
MATCH (d:Device {uid: 'DEV-009'}), (b:BIOS {uid: 'BIOS-PE-R660-208'}) CREATE (d)-[:REQUIRES {min_version: '2.6.0'}]->(b);

// ─── Relationships — Device → OS ────────────────────────
MATCH (d:Device {uid: 'DEV-001'}), (o:OS {uid: 'OS-WIN11-24H2'}) CREATE (d)-[:COMPATIBLE_WITH {validated: true, certification: 'Dell Certified'}]->(o);
MATCH (d:Device {uid: 'DEV-001'}), (o:OS {uid: 'OS-WIN11-23H2'}) CREATE (d)-[:COMPATIBLE_WITH {validated: true, certification: 'Dell Certified'}]->(o);
MATCH (d:Device {uid: 'DEV-002'}), (o:OS {uid: 'OS-WIN11-24H2'}) CREATE (d)-[:COMPATIBLE_WITH {validated: true}]->(o);
MATCH (d:Device {uid: 'DEV-003'}), (o:OS {uid: 'OS-WIN11-24H2'}) CREATE (d)-[:COMPATIBLE_WITH {validated: true}]->(o);
MATCH (d:Device {uid: 'DEV-003'}), (o:OS {uid: 'OS-WIN10-22H2'}) CREATE (d)-[:COMPATIBLE_WITH {validated: true}]->(o);
MATCH (d:Device {uid: 'DEV-005'}), (o:OS {uid: 'OS-RHEL9-3'}) CREATE (d)-[:COMPATIBLE_WITH {validated: true}]->(o);
MATCH (d:Device {uid: 'DEV-005'}), (o:OS {uid: 'OS-VMWARE-8U2'}) CREATE (d)-[:COMPATIBLE_WITH {validated: true}]->(o);
MATCH (d:Device {uid: 'DEV-009'}), (o:OS {uid: 'OS-RHEL9-3'}) CREATE (d)-[:COMPATIBLE_WITH {validated: true}]->(o);
MATCH (d:Device {uid: 'DEV-009'}), (o:OS {uid: 'OS-UBUNTU-2204'}) CREATE (d)-[:COMPATIBLE_WITH {validated: true}]->(o);

// ─── Relationships — BIOS → Firmware Dependencies ───────
MATCH (b:BIOS {uid: 'BIOS-LAT7440-120'}), (f:Firmware {uid: 'FW-INTEL-ME-1650'}) CREATE (b)-[:DEPENDS_ON {reason: 'Intel ME must be updated before BIOS flash'}]->(f);
MATCH (b:BIOS {uid: 'BIOS-LAT7440-120'}), (f:Firmware {uid: 'FW-TPM-273'}) CREATE (b)-[:DEPENDS_ON {reason: 'TPM firmware compatibility required'}]->(f);
MATCH (b:BIOS {uid: 'BIOS-PE-R760-210'}), (f:Firmware {uid: 'FW-DELL-iDRAC-705'}) CREATE (b)-[:DEPENDS_ON {reason: 'iDRAC must be at 7.00+ for BIOS 2.10'}]->(f);
MATCH (b:BIOS {uid: 'BIOS-PE-R760-210'}), (f:Firmware {uid: 'FW-DELL-PERC-5210'}) CREATE (b)-[:DEPENDS_ON {reason: 'PERC firmware update needed for storage subsystem'}]->(f);

// ─── Relationships — OS → Driver ────────────────────────
MATCH (o:OS {uid: 'OS-WIN11-24H2'}), (d:Driver {uid: 'DRV-INTEL-GPU-3166'}) CREATE (o)-[:REQUIRES {min_version: '31.0.101.6000'}]->(d);
MATCH (o:OS {uid: 'OS-WIN11-24H2'}), (d:Driver {uid: 'DRV-INTEL-WIFI-2316'}) CREATE (o)-[:REQUIRES {min_version: '23.10.0'}]->(d);
MATCH (o:OS {uid: 'OS-WIN11-24H2'}), (d:Driver {uid: 'DRV-DELL-TBOLT-160'}) CREATE (o)-[:REQUIRES {min_version: '1.50.0'}]->(d);
MATCH (o:OS {uid: 'OS-WIN11-23H2'}), (d:Driver {uid: 'DRV-INTEL-GPU-3166'}) CREATE (o)-[:COMPATIBLE_WITH]->(d);

// ─── Relationships — OS → Patch ─────────────────────────
MATCH (o:OS {uid: 'OS-WIN11-24H2'}), (p:Patch {uid: 'PATCH-KB5037771'}) CREATE (o)-[:REQUIRES {mandatory: true}]->(p);
MATCH (o:OS {uid: 'OS-WIN11-23H2'}), (p:Patch {uid: 'PATCH-KB5034123'}) CREATE (o)-[:REQUIRES {mandatory: true}]->(p);
MATCH (o:OS {uid: 'OS-WIN11-23H2'}), (p:Patch {uid: 'PATCH-KB5035853'}) CREATE (o)-[:SUPPORTED_BY]->(p);

// ─── Relationships — Conflicts ──────────────────────────
MATCH (d:Driver {uid: 'DRV-INTEL-GPU-3166'}), (a:Application {uid: 'APP-CROWDSTRIKE-720'}) CREATE (d)-[:CONFLICTS_WITH {severity: 'high', description: 'Known BSOD issue with CrowdStrike 7.18-7.19 and Intel Iris Xe 31.x drivers', workaround: 'Update CrowdStrike to 7.20+', resolved_in: '7.20'}]->(a);
MATCH (b:BIOS {uid: 'BIOS-LAT7440-118'}), (o:OS {uid: 'OS-WIN11-24H2'}) CREATE (b)-[:CONFLICTS_WITH {severity: 'critical', description: 'BIOS 1.18 causes TPM attestation failure on Windows 11 24H2', resolution: 'Update BIOS to 1.20.0'}]->(o);

// ─── Relationships — Supersedes ─────────────────────────
MATCH (b2:BIOS {uid: 'BIOS-LAT7440-120'}), (b1:BIOS {uid: 'BIOS-LAT7440-118'}) CREATE (b2)-[:SUPERSEDES {changelog: 'Security fixes, TPM 2.0 attestation fix, Windows 11 24H2 support'}]->(b1);
MATCH (p3:Patch {uid: 'PATCH-KB5037771'}), (p1:Patch {uid: 'PATCH-KB5034123'}) CREATE (p3)-[:SUPERSEDES]->(p1);

// ─── Relationships — Device → Firmware ──────────────────
MATCH (d:Device {uid: 'DEV-001'}), (f:Firmware {uid: 'FW-INTEL-ME-1650'}) CREATE (d)-[:REQUIRES {component: 'Intel ME'}]->(f);
MATCH (d:Device {uid: 'DEV-001'}), (f:Firmware {uid: 'FW-DELL-EC-130'}) CREATE (d)-[:REQUIRES {component: 'EC'}]->(f);
MATCH (d:Device {uid: 'DEV-001'}), (f:Firmware {uid: 'FW-TPM-273'}) CREATE (d)-[:REQUIRES {component: 'TPM'}]->(f);
MATCH (d:Device {uid: 'DEV-005'}), (f:Firmware {uid: 'FW-DELL-iDRAC-705'}) CREATE (d)-[:REQUIRES {component: 'iDRAC'}]->(f);
MATCH (d:Device {uid: 'DEV-005'}), (f:Firmware {uid: 'FW-DELL-PERC-5210'}) CREATE (d)-[:REQUIRES {component: 'RAID'}]->(f);

// ─── Relationships — Device → Driver ────────────────────
MATCH (d:Device {uid: 'DEV-001'}), (dr:Driver {uid: 'DRV-INTEL-GPU-3166'}) CREATE (d)-[:REQUIRES]->(dr);
MATCH (d:Device {uid: 'DEV-001'}), (dr:Driver {uid: 'DRV-INTEL-WIFI-2316'}) CREATE (d)-[:REQUIRES]->(dr);
MATCH (d:Device {uid: 'DEV-001'}), (dr:Driver {uid: 'DRV-REALTEK-AUDIO-6384'}) CREATE (d)-[:REQUIRES]->(dr);
MATCH (d:Device {uid: 'DEV-001'}), (dr:Driver {uid: 'DRV-DELL-TBOLT-160'}) CREATE (d)-[:REQUIRES]->(dr);
MATCH (d:Device {uid: 'DEV-004'}), (dr:Driver {uid: 'DRV-NVIDIA-A1000-551'}) CREATE (d)-[:REQUIRES]->(dr);
MATCH (d:Device {uid: 'DEV-005'}), (dr:Driver {uid: 'DRV-BROADCOM-NIC-2282'}) CREATE (d)-[:REQUIRES]->(dr);

// ─── Relationships — Device → Application ───────────────
MATCH (d:Device {uid: 'DEV-001'}), (a:Application {uid: 'APP-DELL-CMD-4120'}) CREATE (d)-[:SUPPORTED_BY]->(a);
MATCH (d:Device {uid: 'DEV-001'}), (a:Application {uid: 'APP-DELL-CMD-MON-1080'}) CREATE (d)-[:SUPPORTED_BY]->(a);
MATCH (d:Device {uid: 'DEV-001'}), (a:Application {uid: 'APP-CROWDSTRIKE-720'}) CREATE (d)-[:COMPATIBLE_WITH {validated: true}]->(a);
MATCH (d:Device {uid: 'DEV-001'}), (a:Application {uid: 'APP-MS-OFFICE-2402'}) CREATE (d)-[:COMPATIBLE_WITH {validated: true}]->(a);
