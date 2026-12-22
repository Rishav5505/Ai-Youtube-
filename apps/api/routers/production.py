"""Production deployment and health endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from apps.api.database import get_db
from apps.api.services import (
    SecurityService,
    DeploymentService,
    ProductionService,
)

router = APIRouter(prefix="/api/system", tags=["production"])


@router.get("/status")
def get_system_status(db: Session = Depends(get_db)):
    """Get system status."""
    service = DeploymentService(db)
    return service.get_system_status()


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    """Full health check."""
    service = DeploymentService(db)
    return service.run_health_checks()


@router.get("/security-audit")
def security_audit(db: Session = Depends(get_db)):
    """Run security audit."""
    service = SecurityService(db)
    return service.run_security_audit()


@router.get("/diagnostics")
def get_diagnostics(db: Session = Depends(get_db)):
    """Get system diagnostics."""
    service = DeploymentService(db)
    return service.get_diagnostics()


@router.get("/deployment-status")
def deployment_status(db: Session = Depends(get_db)):
    """Get deployment readiness status."""
    service = DeploymentService(db)
    return service.get_deployment_status()


@router.get("/production-checklist")
def production_checklist(db: Session = Depends(get_db)):
    """Get production deployment checklist."""
    service = ProductionService(db)
    return service.get_production_checklist()


@router.get("/deployment-guide")
def deployment_guide():
    """Get deployment guide."""
    service = ProductionService(None)
    return service.generate_deployment_guide()
