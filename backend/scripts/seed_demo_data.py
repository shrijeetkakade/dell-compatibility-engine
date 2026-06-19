import asyncio
import os
import sys
import uuid
import random
from datetime import datetime, timezone

# Add the backend dir to sys.path to import app modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.core.database import get_db, init_db
from app.models.sql_models import (
    Device, 
    DeviceState, 
    Violation, 
    CompatibilityRule,
    DeviceStatus, 
    ComplianceStatus, 
    SeverityLevel,
    RuleType
)

async def seed_data():
    print("Initializing Database...")
    from app.core.database import engine, Base
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await init_db()
    
    # We use a session manually since get_db yields an async session
    db_gen = get_db()
    db = await anext(db_gen)
    try:
        print("Seeding dummy Compatibility Rule...")
        dummy_rule = CompatibilityRule(
            rule_id="RULE-DUMMY",
            source_component="BIOS",
            source_type="Firmware",
            relationship_type=RuleType.requires,
            target_component="OS",
            target_type="Software"
        )
        db.add(dummy_rule)
        await db.commit()
        await db.refresh(dummy_rule)

        print("Seeding 50 enterprise devices...")
        models = [
            ("Latitude 7440", "Latitude"),
            ("Latitude 5540", "Latitude"),
            ("OptiPlex 7010", "OptiPlex"),
            ("Precision 5680", "Precision"),
            ("PowerEdge R760", "PowerEdge")
        ]
        
        oses = ["Windows 11 23H2", "Windows 11 24H2", "Windows 10 22H2", "RHEL 9.3"]
        bios_versions = ["1.18.0", "1.20.0", "1.12.0", "1.14.0", "2.8.0", "2.10.0"]
        firmwares = ["16.20.0", "16.50.0", "6.50.00", "7.05.00"]
        
        devices = []
        for i in range(50):
            model, family = random.choice(models)
            is_compliant = random.random() > 0.4
            
            device = Device(
                hostname=f"{family.upper()}-{model.split()[-1]}-{str(i).zfill(4)}",
                device_family=family,
                device_model=model,
                serial_number=f"ST{random.randint(100000, 999999)}",
                status=DeviceStatus.active,
                compliance_status=ComplianceStatus.compliant if is_compliant else ComplianceStatus.non_compliant,
                last_scanned=datetime.now(timezone.utc)
            )
            db.add(device)
            devices.append(device)
            
        await db.commit()

        # Generate states
        for d in devices:
            state = DeviceState(
                device_id=d.id,
                os_name=random.choice(oses),
                bios_version=random.choice(bios_versions),
                firmware_version=random.choice(firmwares),
                is_current=True
            )
            db.add(state)
        await db.commit()
        
        # Add violations to non-compliant devices
        print("Generating 20 violations...")
        non_compliant = [d for d in devices if d.compliance_status == ComplianceStatus.non_compliant]
        
        violation_types = [
            ("BIOS 1.18 incompatible with Windows 11 24H2", "BIOS", "1.18.0", ">= 1.20.0", SeverityLevel.critical),
            ("Intel ME firmware requires update before BIOS flash", "Firmware", "16.20.0", ">= 16.50.0", SeverityLevel.high),
            ("iDRAC 6.x firmware incompatible with BIOS 2.10", "Firmware", "6.50.00", ">= 7.00.00", SeverityLevel.critical),
            ("NVIDIA RTX A1000 driver conflicts with CrowdStrike Falcon", "Driver", "546.33", ">= 551.86", SeverityLevel.high),
            ("Thunderbolt controller driver below recommended version", "Driver", "1.42.0", ">= 1.50.0", SeverityLevel.medium)
        ]
        
        for d in non_compliant[:20]:
            v_title, v_comp, v_curr, v_exp, v_sev = random.choice(violation_types)
            v = Violation(
                device_id=d.id,
                rule_id=dummy_rule.id,
                severity=v_sev,
                status="open",
                title=v_title,
                current_value=v_curr,
                expected_value=v_exp,
                risk_score=random.uniform(0.5, 0.99)
            )
            db.add(v)
            
        await db.commit()
        print("Data seeded successfully!")
    finally:
        await db.close()

if __name__ == "__main__":
    asyncio.run(seed_data())
