"""Tests for Phase 6: Production Readiness."""

import pytest
from sqlalchemy.orm import Session

from apps.api.services import (
    SecurityService,
    DeploymentService,
    ProductionService,
)


class TestSecurityService:
    """Test security audit."""

    def test_security_audit(self, temp_db: Session):
        """Test security audit."""
        service = SecurityService(temp_db)
        audit = service.run_security_audit()

        assert "checks" in audit
        assert "passed" in audit
        assert "total" in audit

    def test_validate_credentials(self, temp_db: Session):
        """Test credential validation."""
        service = SecurityService(temp_db)
        result = service.validate_credentials()

        assert "credentials_valid" in result
        assert "issues" in result


class TestDeploymentService:
    """Test deployment."""

    def test_system_status(self, temp_db: Session):
        """Test system status."""
        service = DeploymentService(temp_db)
        status = service.get_system_status()

        assert "status" in status
        assert "services" in status

    def test_deployment_status(self, temp_db: Session):
        """Test deployment status."""
        service = DeploymentService(temp_db)
        status = service.get_deployment_status()

        assert "ready_for_production" in status
        assert "components" in status

    def test_diagnostics(self, temp_db: Session):
        """Test diagnostics."""
        service = DeploymentService(temp_db)
        diag = service.get_diagnostics()

        assert "environment" in diag
        assert "features" in diag
        assert "limits" in diag


class TestProductionService:
    """Test production readiness."""

    def test_production_checklist(self, temp_db: Session):
        """Test production checklist."""
        service = ProductionService(temp_db)
        checklist = service.get_production_checklist()

        assert "checklist" in checklist
        assert "ready_for_production" in checklist

    def test_deployment_guide(self):
        """Test deployment guide."""
        service = ProductionService(None)
        guide = service.generate_deployment_guide()

        assert "title" in guide
        assert "sections" in guide
        assert "deployment_steps" in guide["sections"]
